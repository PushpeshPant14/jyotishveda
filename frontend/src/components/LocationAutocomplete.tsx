import React, { useEffect, useRef, useState } from "react";
import { Globe, Loader2, MapPin, WifiOff } from "lucide-react";
import { API_BASE } from "../types";
import { PortalMenu } from "./PortalMenu";

export interface GeoLocationResult {
  name: string;
  display_name: string;
  district?: string;
  state?: string;
  country: string;
  lat: number;
  lon: number;
  tz: string;
  utc_offset: string;
  elevation_m?: number;
  place_type?: string;
  source: "offline" | "osm" | "hybrid" | "hybrid_cached";
}

interface Props {
  id?: string;
  label?: string;
  value: string;
  placeholder?: string;
  dateIso?: string;
  tzBadge?: string;
  onSelect: (loc: GeoLocationResult) => void;
  disabled?: boolean;
}

export const LocationAutocomplete: React.FC<Props> = ({
  id,
  label = "Place of Birth",
  value,
  placeholder = "Search any city, village, district, state or country…",
  dateIso,
  tzBadge,
  onSelect,
  disabled = false,
}) => {
  const [queryOverride, setQueryOverride] = useState<string | null>(null);
  const query = queryOverride ?? value;
  const [results, setResults] = useState<GeoLocationResult[]>([]);
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [warning, setWarning] = useState<string | null>(null);
  const [source, setSource] = useState<string>("offline");
  const [activeIdx, setActiveIdx] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const abortRef = useRef<AbortController | null>(null);
  const timerRef = useRef<number | null>(null);

  const runSearch = (q: string, online = true) => {
    if (abortRef.current) abortRef.current.abort();
    const ctrl = new AbortController();
    abortRef.current = ctrl;
    setLoading(true);
    setWarning(null);
    const params = new URLSearchParams({ q: q.trim(), limit: "10", online: String(online) });
    if (dateIso) params.set("date_iso", dateIso);

    fetch(`${API_BASE}/api/geocode?${params.toString()}`, { signal: ctrl.signal })
      .then(async (r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((d) => {
        setResults(d.locations || []);
        setSource(d.source || "offline");
        setWarning(d.warning || null);
        setActiveIdx(0);
      })
      .catch((e: any) => {
        if (e?.name === "AbortError") return;
        setResults([]);
        setWarning("Location service unreachable — check connection or enter coordinates under Advanced.");
      })
      .finally(() => {
        if (abortRef.current === ctrl) setLoading(false);
      });
  };

  useEffect(() => {
    return () => {
      if (abortRef.current) abortRef.current.abort();
      if (timerRef.current) window.clearTimeout(timerRef.current);
    };
  }, []);

  const handleInput = (next: string) => {
    setQueryOverride(next);
    setOpen(true);
    if (timerRef.current) window.clearTimeout(timerRef.current);
    // Instant offline hits on short input; debounced hybrid OpenStreetMap search for 3+ chars
    if (next.trim().length < 3) {
      runSearch(next, false);
    } else {
      timerRef.current = window.setTimeout(() => runSearch(next, true), 280);
    }
  };

  const choose = (loc: GeoLocationResult) => {
    setQueryOverride(null);
    setOpen(false);
    setWarning(null);
    onSelect(loc);
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (!open || results.length === 0) return;
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setActiveIdx((i) => Math.min(results.length - 1, i + 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActiveIdx((i) => Math.max(0, i - 1));
    } else if (e.key === "Enter") {
      e.preventDefault();
      const pick = results[activeIdx] || results[0];
      if (pick) choose(pick);
    } else if (e.key === "Escape") {
      e.stopPropagation();
      setOpen(false);
    }
  };

  return (
    <div className="field city-suggest" style={{ position: "relative" }}>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 6 }}>
        <label htmlFor={id}>{label}</label>
        {tzBadge && (
          <span className="num" style={{ fontSize: "0.75rem", color: "var(--text-faint)", whiteSpace: "nowrap" }}>
            {tzBadge}
          </span>
        )}
      </div>
      <div style={{ position: "relative" }}>
        <input
          id={id}
          ref={inputRef}
          className="input"
          value={query}
          disabled={disabled}
          autoComplete="off"
          role="combobox"
          aria-expanded={open}
          aria-autocomplete="list"
          style={{ paddingRight: 32, width: "100%" }}
          onFocus={() => {
            setOpen(true);
            if (results.length === 0) runSearch(query, query.trim().length >= 3);
          }}
          onChange={(e) => handleInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
        />
        <span
          aria-hidden="true"
          style={{
            position: "absolute",
            right: 10,
            top: "50%",
            transform: "translateY(-50%)",
            display: "flex",
            color: "var(--text-faint)",
            pointerEvents: "none",
          }}
        >
          {loading ? (
            <Loader2 size={14} style={{ animation: "spin 0.8s linear infinite" }} />
          ) : (
            <MapPin size={14} />
          )}
        </span>
      </div>

      <PortalMenu
        open={open && (loading || results.length > 0 || Boolean(warning))}
        anchorRef={inputRef}
        onClose={() => { setOpen(false); setQueryOverride(null); }}
        matchAnchorWidth
        minWidth={310}
        className="city-dropdown-portal"
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "4px 10px 6px",
            borderBottom: "1px solid var(--glass-border-outer)",
            fontSize: "0.75rem",
            color: "var(--text-faint)",
          }}
        >
          <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
            {source.includes("hybrid") ? <Globe size={12} /> : <WifiOff size={12} />}
            {source.includes("hybrid")
              ? "Worldwide Search (OpenStreetMap + Offline)"
              : "Instant Offline Gazetteer (type 3+ chars for villages worldwide)"}
          </span>
          {loading && <span>Searching…</span>}
        </div>

        {warning && (
          <div style={{ padding: "7px 10px", fontSize: "0.75rem", color: "var(--gold)" }}>
            {warning}
          </div>
        )}

        {results.length === 0 && !loading && !warning && (
          <div style={{ padding: "10px 12px", fontSize: "0.8rem", color: "var(--text-muted)" }}>
            No matching place found. Try adding the state or country (e.g., “Nainital, Uttarakhand”).
          </div>
        )}

        {results.map((loc, idx) => (
          <button
            key={`${loc.display_name}-${loc.lat}-${loc.lon}-${idx}`}
            type="button"
            className="city-option"
            style={{
              width: "100%",
              border: "none",
              background: idx === activeIdx ? "var(--gold-soft)" : "transparent",
              textAlign: "left",
              fontFamily: "inherit",
              color: "inherit",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              gap: 10,
              padding: "8px 10px",
              borderRadius: 9,
              cursor: "pointer",
            }}
            onMouseEnter={() => setActiveIdx(idx)}
            onClick={() => choose(loc)}
          >
            <span style={{ minWidth: 0 }}>
              <div style={{ fontWeight: 600, fontSize: "0.84rem", color: "var(--text-primary)" }}>
                {loc.name}
                {loc.place_type && loc.place_type !== "city" && (
                  <span style={{ marginLeft: 6, fontSize: "0.75rem", fontWeight: 400, color: "var(--text-faint)", textTransform: "capitalize" }}>
                    {loc.place_type.replace(/_/g, " ")}
                  </span>
                )}
              </div>
              <div style={{ fontSize: "0.75rem", color: "var(--text-muted)", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                {[loc.district, loc.state, loc.country].filter(Boolean).join(", ")}
              </div>
            </span>
            <span style={{ textAlign: "right", flexShrink: 0 }}>
              <div className="num" style={{ fontSize: "0.75rem", color: "var(--primary)", whiteSpace: "nowrap" }}>
                {loc.utc_offset}
              </div>
              <div className="num" style={{ fontSize: "0.75rem", color: "var(--text-faint)", whiteSpace: "nowrap" }}>
                {loc.tz}
              </div>
            </span>
          </button>
        ))}
      </PortalMenu>
    </div>
  );
};
