"""Dynamic Location Autocomplete & Historical Timezone Resolution.

Combines:
1. Instant offline gazetteer (140+ curated Indian & global cities with elevations)
2. Cached, rate-limited OpenStreetMap Nominatim lookup for cities, villages,
   districts, states, and countries worldwide (follows OSM 1 req/s & User-Agent policy)
3. Automatic IANA timezone & historical UTC offset resolution via timezonefinder + ZoneInfo
"""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

import httpx

from .cities import CITIES, get_city_elevation, search_cities
from .ephemeris import resolve_timezone

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
NOMINATIM_USER_AGENT = "JyotishVeda/2.0 (https://github.com/PushpeshPant14/jyotishveda; educational-astrology-app)"

_CACHE_TTL_SEC = 24 * 3600
_CACHE_MAX = 512
_cache: "OrderedDict[str, Tuple[float, List[Dict[str, Any]]]]" = OrderedDict()
_cache_lock = threading.Lock()
_rate_lock = threading.Lock()
_last_remote_call = 0.0


def utc_offset_label(tz_name: str, date_iso: Optional[str] = None) -> str:
    """Return historical UTC offset label (e.g. 'UTC+05:30', 'UTC-04:00') for a timezone on a given date."""
    try:
        tz = ZoneInfo(tz_name)
        if date_iso and len(date_iso) >= 10:
            y, m, d = [int(x) for x in date_iso[:10].split("-")]
            dt = datetime(y, m, d, 12, 0, tzinfo=tz)
        else:
            dt = datetime.now(tz)
        off = dt.utcoffset()
        if off is None:
            return "UTC"
        total_min = int(off.total_seconds() // 60)
        sign = "+" if total_min >= 0 else "-"
        hh, mm = divmod(abs(total_min), 60)
        return f"UTC{sign}{hh:02d}:{mm:02d}"
    except Exception:
        return "UTC"


def _format_offline_item(c: Dict[str, Any], date_iso: Optional[str]) -> Dict[str, Any]:
    parts = [c["name"]]
    if c.get("state") and c["state"].lower() != c["name"].lower():
        parts.append(c["state"])
    parts.append(c["country"])
    return {
        "name": c["name"],
        "display_name": ", ".join(parts),
        "district": "",
        "state": c.get("state", ""),
        "country": c["country"],
        "lat": round(float(c["lat"]), 4),
        "lon": round(float(c["lon"]), 4),
        "tz": c["tz"],
        "utc_offset": utc_offset_label(c["tz"], date_iso),
        "elevation_m": get_city_elevation(float(c["lat"]), float(c["lon"])),
        "place_type": "city",
        "source": "offline",
    }


def _parse_nominatim_item(item: Dict[str, Any], date_iso: Optional[str]) -> Dict[str, Any]:
    addr = item.get("address") or {}
    name = (
        addr.get("city")
        or addr.get("town")
        or addr.get("village")
        or addr.get("hamlet")
        or addr.get("suburb")
        or addr.get("municipality")
        or addr.get("county")
        or addr.get("state_district")
        or item.get("name")
        or (item.get("display_name") or "").split(",")[0].strip()
    )
    district = addr.get("state_district") or addr.get("county") or ""
    state = addr.get("state") or addr.get("region") or ""
    country = addr.get("country") or ""
    lat = round(float(item["lat"]), 4)
    lon = round(float(item["lon"]), 4)
    tz = resolve_timezone(lat, lon)

    parts = [name]
    if district and district.lower() not in name.lower() and district.lower() != state.lower():
        parts.append(district)
    if state and state.lower() != name.lower():
        parts.append(state)
    if country and country.lower() != name.lower():
        parts.append(country)

    return {
        "name": name,
        "display_name": ", ".join(parts) if parts else item.get("display_name", name),
        "district": district,
        "state": state,
        "country": country,
        "lat": lat,
        "lon": lon,
        "tz": tz,
        "utc_offset": utc_offset_label(tz, date_iso),
        "elevation_m": get_city_elevation(lat, lon),
        "place_type": item.get("type") or item.get("addresstype") or "place",
        "source": "osm",
    }


def _dedupe(items: List[Dict[str, Any]], limit: int) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    seen = set()
    for it in items:
        key = (round(it["lat"], 1), round(it["lon"], 1), it["name"].lower())
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
        if len(out) >= limit:
            break
    return out


def _fetch_nominatim(query: str, limit: int = 8) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    """Query OpenStreetMap Nominatim with polite 1 req/s rate limiting and short timeout."""
    global _last_remote_call
    with _rate_lock:
        wait = 1.05 - (time.monotonic() - _last_remote_call)
        if wait > 0:
            time.sleep(min(wait, 1.05))
        _last_remote_call = time.monotonic()

    try:
        with httpx.Client(
            timeout=4.0,
            headers={"User-Agent": NOMINATIM_USER_AGENT, "Accept-Language": "en"},
        ) as client:
            r = client.get(
                NOMINATIM_URL,
                params={
                    "q": query,
                    "format": "jsonv2",
                    "addressdetails": 1,
                    "limit": min(max(limit, 1), 10),
                },
            )
            r.raise_for_status()
            data = r.json()
            if not isinstance(data, list):
                return [], "Unexpected geocoding response"
            return data, None
    except httpx.HTTPError:
        return [], "Live location search temporarily unavailable — showing offline matches."
    except Exception:
        return [], "Live location search unavailable — showing offline matches."


def search_locations(
    query: str,
    limit: int = 10,
    online: bool = True,
    date_iso: Optional[str] = None,
) -> Dict[str, Any]:
    """Search offline gazetteer + optional cached OpenStreetMap Nominatim results."""
    q = (query or "").strip()
    limit = max(1, min(limit, 20))

    offline_raw = search_cities(q, limit=limit)
    offline_items = [_format_offline_item(c, date_iso) for c in offline_raw]

    if not q or len(q) < 3 or not online:
        return {
            "query": q,
            "locations": offline_items[:limit],
            "source": "offline",
            "warning": None,
        }

    # Skip network call if offline gazetteer already gave an exact top hit and query is short single token
    cache_key = f"{q.lower()}|{limit}"
    now = time.monotonic()
    with _cache_lock:
        hit = _cache.get(cache_key)
        if hit and (now - hit[0]) < _CACHE_TTL_SEC:
            _cache.move_to_end(cache_key)
            cached_remote = hit[1]
            # Refresh utc_offset for requested date_iso
            refreshed = [{**it, "utc_offset": utc_offset_label(it["tz"], date_iso)} for it in cached_remote]
            merged = _dedupe(offline_items + refreshed, limit)
            return {
                "query": q,
                "locations": merged,
                "source": "hybrid_cached" if refreshed else "offline",
                "warning": None,
            }

    remote_raw, warn = _fetch_nominatim(q, limit=min(limit, 10))
    parsed_remote: List[Dict[str, Any]] = []
    for row in remote_raw:
        try:
            parsed_remote.append(_parse_nominatim_item(row, date_iso))
        except Exception:
            continue

    if parsed_remote:
        with _cache_lock:
            _cache[cache_key] = (now, parsed_remote)
            while len(_cache) > _CACHE_MAX:
                _cache.popitem(last=False)

    # Put exact name matches first; keep OSM village/district specificity alongside curated offline cities
    exact_offline = [it for it in offline_items if it["name"].lower() == q.lower()]
    rest_offline = [it for it in offline_items if it["name"].lower() != q.lower()]
    merged = _dedupe(exact_offline + parsed_remote + rest_offline, limit) if parsed_remote else offline_items[:limit]

    return {
        "query": q,
        "locations": merged,
        "source": "hybrid" if parsed_remote else "offline",
        "warning": warn if (warn and not offline_items) else warn,
    }


def clear_geocoding_cache() -> None:
    with _cache_lock:
        _cache.clear()
