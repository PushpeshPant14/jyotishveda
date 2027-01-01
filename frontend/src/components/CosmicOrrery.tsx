import React, { useEffect, useMemo, useRef, useState } from "react";
import { Pause, Play, RotateCcw } from "lucide-react";
import { API_BASE, type BirthInput, PLANET_ABBR, PLANET_COLOR, SIGN_ABBR, SIGN_NAMES } from "../types";
import { getActiveDasha, getTodayIso } from "../utils/dasha";
import { ExplainTerm } from "./ExplainTerm";

interface Props {
  chart: any;
  birth: BirthInput;
  selectedDate: string;
  onDateChange: (iso: string) => void;
  highlightedPlanet?: string | null;
  onHighlightPlanet?: (p: string | null) => void;
  onInspectPlanet?: (p: string) => void;
  compact?: boolean;
}

const ORBIT_ORDER = ["Moon", "Mercury", "Venus", "Sun", "Mars", "Jupiter", "Saturn", "Rahu", "Ketu"];
const NAK_SHORT = [
  "Ash", "Bha", "Kri", "Roh", "Mri", "Ard", "Pun", "Pus", "Asl",
  "Mag", "PPh", "UPh", "Has", "Chi", "Swa", "Vis", "Anu", "Jye",
  "Mul", "PAs", "UAs", "Shr", "Dha", "Sha", "PBh", "UBh", "Rev",
];

const ASPECT_OFFSETS: Record<string, number[]> = {
  Sun: [6], Moon: [6], Mercury: [6], Venus: [6],
  Mars: [3, 6, 7], Jupiter: [4, 6, 8], Saturn: [2, 6, 9],
  Rahu: [4, 6, 8], Ketu: [4, 6, 8],
};

function degToRad(d: number): number {
  return ((d - 90) * Math.PI) / 180;
}

function polar(cx: number, cy: number, r: number, lonDeg: number): [number, number] {
  const rad = degToRad(lonDeg);
  return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
}

function addDays(iso: string, days: number): string {
  const dt = new Date(iso + "T12:00:00Z");
  dt.setUTCDate(dt.getUTCDate() + Math.round(days));
  return dt.toISOString().slice(0, 10);
}

function daysBetween(a: string, b: string): number {
  return Math.round((new Date(b + "T12:00:00Z").getTime() - new Date(a + "T12:00:00Z").getTime()) / 86400000);
}

function formatShortDate(iso: string): string {
  const parts = iso.split("-").map(Number);
  if (parts.length !== 3 || parts.some(isNaN)) return iso;
  return new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" }).format(
    new Date(parts[0], parts[1] - 1, parts[2]),
  );
}

const CosmicOrreryInner: React.FC<Props> = ({
  chart,
  birth,
  selectedDate,
  onDateChange,
  highlightedPlanet,
  onHighlightPlanet,
  onInspectPlanet,
  compact = false,
}) => {
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState<1 | 5 | 20>(5);
  const [hoveredInfo, setHoveredInfo] = useState<string | null>(null);
  const [transitPos, setTransitPos] = useState<Record<string, { lon: number; is_rx: boolean; sign_id: number }> | null>(null);
  const cacheRef = useRef<Map<string, any>>(new Map());
  const dateRef = useRef(selectedDate);
  useEffect(() => {
    dateRef.current = selectedDate;
  }, [selectedDate]);

  const birthIso = `${String(birth.year).padStart(4, "0")}-${String(birth.month).padStart(2, "0")}-${String(birth.day).padStart(2, "0")}`;
  const maxDate = addDays(birthIso, 90 * 365);
  const totalDays = Math.max(1, daysBetween(birthIso, maxDate));
  const curOffset = Math.max(0, Math.min(totalDays, daysBetween(birthIso, selectedDate)));

  useEffect(() => {
    const key = `${selectedDate.slice(0, 7)}-${selectedDate.slice(8, 10)}-${birth.ayanamsa}-${birth.node_mode}`;
    const cached = cacheRef.current.get(key);
    if (cached) {
      setTransitPos(cached);
      return;
    }
    const ctrl = new AbortController();
    fetch(
      `${API_BASE}/api/ephemeris_positions?date_iso=${encodeURIComponent(selectedDate)}&ayanamsa=${encodeURIComponent(birth.ayanamsa)}&node_mode=${encodeURIComponent(birth.node_mode)}`,
      { method: "POST", signal: ctrl.signal },
    )
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d?.planets) {
          cacheRef.current.set(key, d.planets);
          if (cacheRef.current.size > 400) {
            const first = cacheRef.current.keys().next().value;
            if (first) cacheRef.current.delete(first);
          }
          setTransitPos(d.planets);
        }
      })
      .catch(() => {});
    return () => ctrl.abort();
  }, [selectedDate, birth.ayanamsa, birth.node_mode]);

  useEffect(() => {
    if (!playing) return;
    const stepDays = speed === 1 ? 10 : speed === 5 ? 45 : 150;
    const id = window.setInterval(() => {
      const next = addDays(dateRef.current, stepDays);
      if (next > maxDate) {
        setPlaying(false);
        return;
      }
      onDateChange(next);
    }, 180);
    return () => window.clearInterval(id);
  }, [playing, speed, maxDate, onDateChange]);

  const activeDasha = useMemo(() => {
    const ad = getActiveDasha(chart, selectedDate);
    return (
      ad || {
        md: "Sun",
        ad: "Moon",
        pd: "Mars",
        mdStart: "",
        mdEnd: "",
        adStart: "",
        adEnd: "",
        pdStart: "",
        pdEnd: "",
        dateIso: selectedDate,
        label: "Sun–Moon",
      }
    );
  }, [chart, selectedDate]);

  const doubleTransitSigns = useMemo(() => {
    if (!transitPos?.Jupiter || !transitPos?.Saturn) return new Set<number>();
    const jS = transitPos.Jupiter.sign_id;
    const sS = transitPos.Saturn.sign_id;
    const jHits = new Set([jS, (jS + 4) % 12, (jS + 6) % 12, (jS + 8) % 12]);
    const sHits = new Set([sS, (sS + 2) % 12, (sS + 6) % 12, (sS + 9) % 12]);
    const both = new Set<number>();
    jHits.forEach((s) => {
      if (sHits.has(s)) both.add(s);
    });
    return both;
  }, [transitPos]);

  const ascSignId = chart.houses?.ascendant?.sign_id ?? 0;
  const cx = 260;
  const cy = 260;
  const outerR = 248;
  const signInnerR = 206;
  const nakOuterR = 206;
  const nakInnerR = 184;
  const transitR = 195;
  const trackStart = 66;
  const trackStep = 13.5;

  const arcPath = (rIn: number, rOut: number, startDeg: number, endDeg: number): string => {
    const [x1, y1] = polar(cx, cy, rOut, startDeg);
    const [x2, y2] = polar(cx, cy, rOut, endDeg);
    const [x3, y3] = polar(cx, cy, rIn, endDeg);
    const [x4, y4] = polar(cx, cy, rIn, startDeg);
    return `M ${x1} ${y1} A ${rOut} ${rOut} 0 0 1 ${x2} ${y2} L ${x3} ${y3} A ${rIn} ${rIn} 0 0 0 ${x4} ${y4} Z`;
  };

  const wheelOffset = chart.houses?.ascendant ? -ascSignId * 30 : 0;

  const aspectVectors = useMemo(() => {
    const out: { fromP: string; fromX: number; fromY: number; toX: number; toY: number; color: string; isMd: boolean }[] = [];
    const targets = [
      { p: activeDasha.md, isMd: true },
      ...(activeDasha.ad !== activeDasha.md ? [{ p: activeDasha.ad, isMd: false }] : []),
    ];
    for (const { p, isMd } of targets) {
      const pd = chart.planets[p];
      if (!pd) continue;
      const idx = ORBIT_ORDER.indexOf(p);
      const r = trackStart + idx * trackStep;
      const [fx, fy] = polar(cx, cy, r, pd.longitude + wheelOffset);
      const offsets = ASPECT_OFFSETS[p] || [6];
      for (const off of offsets) {
        const targetSign = (pd.sign_id + off) % 12;
        const targetLon = targetSign * 30 + 15 + wheelOffset;
        const [tx, ty] = polar(cx, cy, signInnerR - 4, targetLon);
        out.push({ fromP: p, fromX: fx, fromY: fy, toX: tx, toY: ty, color: isMd ? "#e8c46e" : PLANET_COLOR[p] || "#9bc8ff", isMd });
      }
    }
    return out;
  }, [activeDasha, chart.planets, wheelOffset]);

  return (
    <div className="orrery-dial-card">
      {/* Calm Observatory Header — Typographic readouts, zero passive pill clutter */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 10, flexWrap: "wrap" }}>
        <div>
          <div style={{ fontSize: "0.8125rem", fontWeight: 600, color: "#e6c473", letterSpacing: "0.01em" }}>
            Dasha Planetary Orrery
          </div>
          <div className="num" style={{ fontSize: "0.875rem", color: "#d5ddee", marginTop: 2, display: "flex", flexWrap: "wrap", alignItems: "center", gap: 6 }}>
            <span style={{ whiteSpace: "nowrap" }}>
              <strong style={{ color: "#f8e7bc" }}>{activeDasha.md}</strong> MD
            </span>
            <span style={{ opacity: 0.45 }}>·</span>
            <span style={{ whiteSpace: "nowrap" }}>
              <strong style={{ color: "#f2f5fb" }}>{activeDasha.ad}</strong> AD
            </span>
            <span style={{ opacity: 0.45 }}>·</span>
            <span style={{ whiteSpace: "nowrap" }}>
              <strong style={{ color: "#8bd7ee" }}>{activeDasha.pd}</strong> PD
            </span>
            {doubleTransitSigns.size > 0 && (
              <span
                className="badge"
                style={{
                  marginLeft: 4,
                  background: "rgba(74, 222, 128, 0.14)",
                  color: "#7eeea8",
                  borderColor: "rgba(110, 231, 160, 0.30)",
                }}
              >
                <ExplainTerm
                  term="Double Transit"
                  label={`Double Transit: ${Array.from(doubleTransitSigns).map((s) => SIGN_ABBR[s]).join(", ")}`}
                  context={`Both transiting Jupiter & Saturn aspect ${Array.from(doubleTransitSigns).map((s) => SIGN_NAMES[s]).join(", ")} on ${selectedDate}.`}
                />
              </span>
            )}
          </div>
        </div>

        <div className="toolbar-group">
          <button type="button" className="btn btn-sm btn-primary" onClick={() => setPlaying((v) => !v)}>
            {playing ? <Pause size={13} aria-hidden="true" /> : <Play size={13} aria-hidden="true" />}
            {playing ? "Pause" : "Time-Lapse"}
          </button>
          <div className="seg">
            {([1, 5, 20] as const).map((sp) => (
              <button key={sp} type="button" className={speed === sp ? "active" : ""} onClick={() => setSpeed(sp)}>
                {sp}×
              </button>
            ))}
          </div>
          <button type="button" className="btn btn-sm" onClick={() => { setPlaying(false); onDateChange(getTodayIso()); }} title="Jump to today">
            Today
          </button>
          <button type="button" className="btn btn-sm btn-icon" style={{ width: 29, height: 29 }} onClick={() => { setPlaying(false); onDateChange(getTodayIso()); }} aria-label="Reset Orrery to today" title="Reset to today">
            <RotateCcw size={13} />
          </button>
        </div>
      </div>

      {/* Live Hover Readout Line (stable height, zero jitter) */}
      <div className="num" style={{ minHeight: 20, fontSize: "0.78rem", color: "#9eb0d6", textAlign: "center" }} aria-live="polite">
        {hoveredInfo || "Hover a planet node for coordinates · Click any node to open the Inspector"}
      </div>

      {/* Jewel-Like Midnight-Indigo Astrolabe Wheel */}
      <div style={{ aspectRatio: "1 / 1", maxWidth: compact ? 420 : 480, width: "100%", margin: "0 auto", padding: 6 }}>
        <svg viewBox="-16 -16 552 552" width="100%" height="100%" style={{ display: "block" }}>
          <defs>
            <radialGradient id="astrolabeCore" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="rgba(232, 196, 110, 0.14)" />
              <stop offset="55%" stopColor="rgba(28, 42, 78, 0.18)" />
              <stop offset="100%" stopColor="rgba(7, 11, 22, 0)" />
            </radialGradient>
            <filter id="brassGlow" x="-40%" y="-40%" width="180%" height="180%">
              <feGaussianBlur stdDeviation="3.2" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>

          {/* Outer Delicate Brass Bezel */}
          <circle cx={cx} cy={cy} r={outerR + 4} fill="none" stroke="rgba(214, 178, 108, 0.28)" strokeWidth="1" />
          <circle cx={cx} cy={cy} r={outerR} fill="url(#astrolabeCore)" />

          {/* 12 Zodiac Sign Rim — Crisp Star-White 13px Labels */}
          {SIGN_ABBR.map((abbr, sId) => {
            const start = sId * 30 + wheelOffset;
            const end = start + 30;
            const isDouble = doubleTransitSigns.has(sId);
            const isAsc = chart.houses?.ascendant?.sign_id === sId;
            const [lx, ly] = polar(cx, cy, (outerR + signInnerR) / 2, start + 15);
            const hNum = ((sId - ascSignId + 12) % 12) + 1;
            return (
              <g key={sId}>
                <path
                  d={arcPath(signInnerR, outerR, start, end)}
                  fill={isDouble ? "rgba(74, 222, 128, 0.14)" : isAsc ? "rgba(232, 196, 110, 0.18)" : "rgba(255, 255, 255, 0.03)"}
                  stroke={isDouble ? "rgba(110, 231, 160, 0.55)" : isAsc ? "rgba(232, 196, 110, 0.58)" : "rgba(214, 178, 108, 0.22)"}
                  strokeWidth={isDouble || isAsc ? 1.3 : 0.8}
                />
                <text
                  x={lx}
                  y={ly - 5.5}
                  textAnchor="middle"
                  dominantBaseline="middle"
                  fontSize="13"
                  fontWeight="700"
                  fill={isDouble ? "#92f2b8" : isAsc ? "#fae6b2" : "#edf2fb"}
                >
                  {abbr}
                </text>
                <text
                  x={lx}
                  y={ly + 9}
                  textAnchor="middle"
                  dominantBaseline="middle"
                  fontSize="11.5"
                  fontWeight="500"
                  fill={isAsc ? "#e6c473" : "#96a6c9"}
                >
                  H{hNum}
                </text>
              </g>
            );
          })}

          {/* 27 Nakshatra Tick Ring */}
          {NAK_SHORT.map((lbl, idx) => {
            const span = 360 / 27;
            const a = idx * span + wheelOffset;
            const [x1, y1] = polar(cx, cy, nakInnerR, a);
            const [x2, y2] = polar(cx, cy, nakOuterR, a);
            const [tx, ty] = polar(cx, cy, nakOuterR - 11, a + span / 2);
            return (
              <g key={idx}>
                <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="rgba(214, 178, 108, 0.22)" strokeWidth="0.7" />
                {!compact && (
                  <text x={tx} y={ty} textAnchor="middle" dominantBaseline="middle" fontSize="6.5" fill="#8192b8">
                    {lbl}
                  </text>
                )}
              </g>
            );
          })}

          {/* Outer Transit Orbit Ring */}
          <circle cx={cx} cy={cy} r={transitR} fill="none" stroke="rgba(232, 196, 110, 0.34)" strokeDasharray="3 5" strokeWidth="1" />

          {/* Glowing Aspect (Drishti) Vectors from Active MD & AD Lords */}
          {aspectVectors.map((v, idx) => (
            <line
              key={idx}
              x1={v.fromX}
              y1={v.fromY}
              x2={v.toX}
              y2={v.toY}
              stroke={v.color}
              strokeWidth={v.isMd ? 1.8 : 1.15}
              strokeOpacity={v.isMd ? 0.56 : 0.34}
              strokeDasharray={v.isMd ? "none" : "4 4"}
              style={{ transition: "stroke-opacity 0.4s cubic-bezier(0.22,1,0.36,1), stroke-width 0.4s cubic-bezier(0.22,1,0.36,1)" }}
            />
          ))}

          {/* Concentric Orbital Tracks & Luminous Natal Grahas */}
          {ORBIT_ORDER.map((pName, i) => {
            const r = trackStart + i * trackStep;
            const pd = chart.planets[pName];
            if (!pd) return null;
            const isMd = activeDasha.md === pName;
            const isAd = activeDasha.ad === pName;
            const isPd = activeDasha.pd === pName;
            const isHit = highlightedPlanet === pName || highlightedPlanet === PLANET_ABBR[pName];
            const [px, py] = polar(cx, cy, r, pd.longitude + wheelOffset);
            const col = PLANET_COLOR[pName] || "#e8c46e";
            const trackStroke = isMd
              ? "#e8c46e"
              : isAd
                ? "#f5dda0"
                : isPd
                  ? "#7dd3fc"
                  : isHit
                    ? col
                    : "rgba(182, 198, 232, 0.16)";

            return (
              <g
                key={pName}
                style={{ cursor: "pointer" }}
                onMouseEnter={() => {
                  onHighlightPlanet?.(pName);
                  setHoveredInfo(`Natal ${pName} · ${pd.sign} ${pd.dms} · ${pd.nakshatra} P${pd.pada}${pd.house ? ` · H${pd.house}` : ""}`);
                }}
                onMouseLeave={() => {
                  onHighlightPlanet?.(null);
                  setHoveredInfo(null);
                }}
                onClick={() => (onInspectPlanet ? onInspectPlanet(pName) : onHighlightPlanet?.(isHit ? null : pName))}
              >
                <circle
                  cx={cx}
                  cy={cy}
                  r={r}
                  fill="none"
                  stroke={trackStroke}
                  strokeWidth={isMd || isHit ? 2 : isAd ? 1.4 : isPd ? 1.2 : 0.75}
                  strokeOpacity={isMd || isHit ? 0.92 : isAd ? 0.74 : isPd ? 0.65 : 0.55}
                />
                {(isMd || isAd || isPd || isHit) && (
                  <circle cx={px} cy={py} r={isMd || isHit ? 16 : 12.5} fill={isMd ? "#e8c46e" : col} opacity="0.26" filter="url(#brassGlow)" />
                )}
                <circle
                  cx={px}
                  cy={py}
                  r={isMd || isHit ? 10.5 : isAd || isPd ? 9 : 7.8}
                  fill={isMd ? "#d9a93f" : col}
                  stroke={isMd || isAd ? "#fff4d4" : "rgba(255,255,255,0.72)"}
                  strokeWidth={isMd ? 1.8 : 1.15}
                >
                  <title>{`Natal ${pName}: ${pd.sign} ${pd.dms} (${pd.nakshatra})`}</title>
                </circle>
                <text x={px} y={py + 0.5} textAnchor="middle" dominantBaseline="middle" fontSize="7.4" fontWeight="800" fill={isMd ? "#0b1020" : "#ffffff"}>
                  {PLANET_ABBR[pName]}
                </text>
              </g>
            );
          })}

          {/* Rotating Gochara (Transit) Markers on Outer Ring */}
          {transitPos &&
            ["Jupiter", "Saturn", "Rahu", "Ketu", "Sun", "Mars", "Venus", "Mercury"].map((pName) => {
              const tp = transitPos[pName];
              if (!tp) return null;
              const isMajor = pName === "Jupiter" || pName === "Saturn" || pName === "Rahu" || pName === "Ketu";
              const [tx, ty] = polar(cx, cy, isMajor ? transitR : transitR - 10, tp.lon + wheelOffset);
              return (
                <g
                  key={`tr-${pName}`}
                  style={{ cursor: "pointer" }}
                  onMouseEnter={() =>
                    setHoveredInfo(`Transit ${pName} (${formatShortDate(selectedDate)}) · ${SIGN_NAMES[tp.sign_id]} ${(tp.lon % 30).toFixed(1)}°${tp.is_rx ? " · Retrograde" : ""}`)
                  }
                  onMouseLeave={() => setHoveredInfo(null)}
                >
                  <circle
                    cx={tx}
                    cy={ty}
                    r={isMajor ? 7.2 : 4.8}
                    fill="#0d1324"
                    stroke={PLANET_COLOR[pName]}
                    strokeWidth="1.8"
                  >
                    <title>{`Transit ${pName} (${selectedDate}): ${SIGN_NAMES[tp.sign_id]} ${(tp.lon % 30).toFixed(1)}°${tp.is_rx ? " [Rx]" : ""}`}</title>
                  </circle>
                  {isMajor && (
                    <text x={tx} y={ty + 0.5} textAnchor="middle" dominantBaseline="middle" fontSize="6.4" fontWeight="800" fill="#f3eee3">
                      {PLANET_ABBR[pName][0]}
                    </text>
                  )}
                </g>
              );
            })}

          {/* Bold, Readable Center Hub */}
          <circle cx={cx} cy={cy} r={52} fill="#0c1224" stroke="rgba(232, 196, 110, 0.72)" strokeWidth="1.5" filter="url(#brassGlow)" />
          <circle cx={cx} cy={cy} r={47} fill="none" stroke="rgba(232, 196, 110, 0.25)" strokeWidth="0.8" />
          <text
            x={cx}
            y={cy - 4}
            textAnchor="middle"
            dominantBaseline="middle"
            fontSize="20"
            fontWeight="700"
            fill="#f8e6b8"
            style={{ fontFamily: "'Fraunces', Georgia, serif", letterSpacing: "0.06em" }}
          >
            {activeDasha.md.toUpperCase()}
          </text>
          <text
            x={cx}
            y={cy + 16}
            textAnchor="middle"
            dominantBaseline="middle"
            fontSize="13"
            fontWeight="500"
            fill="#cfd9ee"
          >
            {activeDasha.ad} · {activeDasha.pd}
          </text>
        </svg>
      </div>

      {/* Bottom Timeline Scrubber with Glowing Brass Thumb & Crisp 13px Labels */}
      <div style={{ display: "flex", flexDirection: "column", gap: 8, paddingTop: 2 }}>
        <input
          className="glass-range"
          type="range"
          aria-label="Scrub Dasha timeline date"
          min={0}
          max={totalDays}
          value={curOffset}
          onChange={(e) => {
            setPlaying(false);
            onDateChange(addDays(birthIso, Number(e.target.value)));
          }}
        />
        <div
          className="num"
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 8,
            flexWrap: "wrap",
            fontSize: "0.8125rem",
            color: "#b4c1de",
          }}
        >
          <span style={{ whiteSpace: "nowrap" }}>Birth {formatShortDate(birthIso)}</span>
          <span style={{ whiteSpace: "nowrap", color: "#f6e3b0", fontWeight: 600 }}>
            Age {Math.floor(curOffset / 365.2425)} · {formatShortDate(selectedDate)}
          </span>
          <span style={{ whiteSpace: "nowrap" }}>{formatShortDate(maxDate)}</span>
        </div>
      </div>

      {/* Quick Mahadasha Jump Pills */}
      {!compact && chart.dashas?.vimshottari?.mahadashas && (
        <div style={{ display: "flex", flexWrap: "wrap", gap: 6, paddingTop: 4 }}>
          {chart.dashas.vimshottari.mahadashas.map((m: any) => {
            const act = m.lord === activeDasha.md;
            return (
              <button
                key={m.lord}
                type="button"
                className={`btn btn-sm ${act ? "btn-primary" : ""}`}
                onClick={() => { setPlaying(false); onDateChange(m.start); }}
              >
                {m.lord} <span className="num" style={{ opacity: 0.78 }}>{m.start.slice(0, 4)}</span>
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
};

export const CosmicOrrery = React.memo(CosmicOrreryInner);
