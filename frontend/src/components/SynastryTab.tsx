import React, { useRef, useState } from "react";
import {
  AlertTriangle,
  ArrowLeftRight,
  Briefcase,
  Check,
  ChevronDown,
  ChevronUp,
  Clock,
  Compass,
  FileText,
  Heart,
  Layers,
  MessageCircle,
  ShieldCheck,
  SlidersHorizontal,
  Sparkles,
  Users,
  X,
} from "lucide-react";
import {
  API_BASE,
  type BirthInput,
  PLANET_ABBR,
  PLANET_COLOR,
  type ReadingDepth,
  SIGN_ABBR,
  type SavedProfile,
} from "../types";
import { ExplainTerm } from "./ExplainTerm";
import { GlassDatePicker, GlassTimePicker } from "./GlassPickers";
import { type GeoLocationResult, LocationAutocomplete } from "./LocationAutocomplete";
import { PortalMenu } from "./PortalMenu";

interface Props {
  birth: BirthInput;
  savedProfiles: SavedProfile[];
  readingDepth?: ReadingDepth;
  initialView?: "milan" | "synastry";
  onSwitchView?: (view: "milan" | "synastry") => void;
  partnerB: BirthInput;
  brideIs?: "auto" | "a" | "b";
  onPartnerBChange: (b: BirthInput, mode: "romance" | "business" | "friendship", brideIs?: "auto" | "a" | "b") => void;
  onSwapPartners?: () => void;
  result: any;
  onResultChange: (data: any) => void;
  onExportPdf?: (moduleId: string) => void;
}

const PERSONAL_SET = new Set(["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]);

function polar(cx: number, cy: number, r: number, lonDeg: number): [number, number] {
  const rad = ((lonDeg - 90) * Math.PI) / 180;
  return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
}

function lensTitle(mode: string): string {
  if (mode === "business") return "Co-Founder";
  if (mode === "friendship") return "Friendship";
  return "Romance";
}

function syncBadgeClass(tag: string): string {
  if (tag === "Aligned Expansion") return "badge-emerald";
  if (tag === "Aligned Building") return "badge-primary";
  if (tag === "Joint Transition" || tag === "Asymmetric Transition") return "badge-gold";
  return "badge-muted";
}

const ScoreRing: React.FC<{ score: number; max: number; label: string }> = ({ score, max, label }) => {
  const r = 38;
  const c = 2 * Math.PI * r;
  const pct = Math.max(0, Math.min(1, score / max));
  const col = pct >= 0.72 ? "var(--emerald)" : pct >= 0.5 ? "var(--gold-bright)" : "var(--amber)";
  return (
    <svg width="96" height="96" viewBox="0 0 96 96" style={{ flexShrink: 0 }} role="img" aria-label={`${label}: ${score} out of ${max}`}>
      <circle cx="48" cy="48" r={r} fill="none" stroke="var(--glass-border-outer)" strokeWidth="7" />
      <circle
        cx="48" cy="48" r={r} fill="none" stroke={col} strokeWidth="7"
        strokeLinecap="round" strokeDasharray={c} strokeDashoffset={c * (1 - pct)}
        transform="rotate(-90 48 48)"
        style={{ transition: "stroke-dashoffset 0.55s cubic-bezier(0.22,1,0.36,1)" }}
      />
      <text x="48" y="45" textAnchor="middle" dominantBaseline="middle" fontSize="19" fontWeight="800" fill="var(--primary)" className="num">
        {score}
      </text>
      <text x="48" y="61" textAnchor="middle" fontSize="11" fontWeight="600" fill="var(--text-faint)" className="num">
        of {max}
      </text>
    </svg>
  );
};

interface SelectedOrrery {
  kind: "planet" | "aspect";
  label: string;
  detail: string;
  planetA?: string;
  planetB?: string;
  nature?: string;
}

const SynastryOrrery: React.FC<{ data: any }> = ({ data }) => {
  const [planetScope, setPlanetScope] = useState<"personal" | "all">("all");
  const [hoverInfo, setHoverInfo] = useState<SelectedOrrery | null>(null);
  const [lockedInfo, setLockedInfo] = useState<SelectedOrrery | null>(null);

  const activeInfo = hoverInfo || lockedInfo;
  const ov = data.overlay_planets;
  const cx = 230;
  const cy = 230;
  const rOuter = 206;
  const rSign = 180;
  const rB = 152;
  const rA = 108;
  const off = -(ov.asc_a || 0) * 30;

  const visibleA = Object.entries(ov.a).filter(([p]) => planetScope === "all" || PERSONAL_SET.has(p));
  const visibleB = Object.entries(ov.b).filter(([p]) => planetScope === "all" || PERSONAL_SET.has(p));
  const visibleAspects: any[] = (data.synastry_aspects || []).slice(0, 20);

  const isLineActive = (asp: any) => {
    if (!activeInfo) return true;
    if (activeInfo.kind === "aspect") {
      return activeInfo.planetA === asp.planet_a && activeInfo.planetB === asp.planet_b;
    }
    if (activeInfo.planetA) return asp.planet_a === activeInfo.planetA;
    if (activeInfo.planetB) return asp.planet_b === activeInfo.planetB;
    return false;
  };

  const isNodeHighlighted = (side: "a" | "b", planet: string) => {
    if (!activeInfo) return true;
    if (side === "a" && activeInfo.planetA === planet) return true;
    if (side === "b" && activeInfo.planetB === planet) return true;
    if (activeInfo.kind === "planet") {
      return visibleAspects.some(
        (asp) => (activeInfo.planetA && asp.planet_a === activeInfo.planetA && side === "b" && asp.planet_b === planet)
          || (activeInfo.planetB && asp.planet_b === activeInfo.planetB && side === "a" && asp.planet_a === planet),
      );
    }
    return false;
  };

  const toggleLock = (info: SelectedOrrery) => {
    setLockedInfo((prev) => (prev && prev.label === info.label ? null : info));
  };

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, marginBottom: 8, flexWrap: "wrap" }}>
        <div className="seg" role="group" aria-label="Orrery planet filter">
          <button type="button" className={planetScope === "personal" ? "active" : ""} onClick={() => setPlanetScope("personal")}>
            Personal (7)
          </button>
          <button type="button" className={planetScope === "all" ? "active" : ""} onClick={() => setPlanetScope("all")}>
            All Planets (9)
          </button>
        </div>
        {lockedInfo && (
          <button type="button" className="btn btn-sm" onClick={() => setLockedInfo(null)}>
            <X size={12} aria-hidden="true" /> Clear Selection
          </button>
        )}
      </div>

      <div
        style={{
          aspectRatio: "1/1",
          maxWidth: 440,
          width: "100%",
          margin: "0 auto",
          padding: 10,
          borderRadius: 20,
          background: "radial-gradient(circle at 50% 44%, #11182d 0%, #090d1a 78%)",
          border: "1px solid rgba(214, 178, 108, 0.28)",
          boxShadow: "inset 0 1px 0 rgba(255,255,255,0.08)",
        }}
      >
        <svg viewBox="0 0 460 460" width="100%" height="100%" role="img" aria-label={`Dual-ring synastry orrery for ${data.labels.a} and ${data.labels.b}`}>
          {SIGN_ABBR.map((s, idx) => {
            const st = idx * 30 + off;
            const [x1, y1] = polar(cx, cy, rOuter, st);
            const [x2, y2] = polar(cx, cy, rOuter, st + 30);
            const [x3, y3] = polar(cx, cy, rSign, st + 30);
            const [x4, y4] = polar(cx, cy, rSign, st);
            const [lx, ly] = polar(cx, cy, (rOuter + rSign) / 2, st + 15);
            return (
              <g key={s}>
                <path
                  d={`M ${x1} ${y1} A ${rOuter} ${rOuter} 0 0 1 ${x2} ${y2} L ${x3} ${y3} A ${rSign} ${rSign} 0 0 0 ${x4} ${y4} Z`}
                  fill="rgba(255,255,255,0.03)"
                  stroke="rgba(214,178,108,0.22)"
                  strokeWidth="0.9"
                />
                <text x={lx} y={ly} textAnchor="middle" dominantBaseline="middle" fontSize="11.5" fontWeight="700" fill="#e6c67a">{s}</text>
              </g>
            );
          })}

          <circle cx={cx} cy={cy} r={rB} fill="none" stroke="rgba(230,194,110,0.48)" strokeDasharray="3 3" />
          <circle cx={cx} cy={cy} r={rA} fill="none" stroke="rgba(164,190,238,0.45)" />

          {/* Lagna markers for both charts */}
          {ov.asc_a_known && ov.asc_a_lon !== null && (() => {
            const [lx, ly] = polar(cx, cy, rA + 20, ov.asc_a_lon + off);
            return (
              <g>
                <circle cx={lx} cy={ly} r={6} fill="#e6c26e" stroke="#090d1a" strokeWidth="1.2" />
                <text x={lx} y={ly - 10} textAnchor="middle" fontSize="10" fontWeight="700" fill="#f3d893">AsA</text>
              </g>
            );
          })()}
          {ov.asc_b_known && ov.asc_b_lon !== null && (() => {
            const [lx, ly] = polar(cx, cy, rB + 17, ov.asc_b_lon + off);
            return (
              <g>
                <circle cx={lx} cy={ly} r={6} fill="#7cbbf2" stroke="#090d1a" strokeWidth="1.2" />
                <text x={lx} y={ly - 10} textAnchor="middle" fontSize="10" fontWeight="700" fill="#a8d5fb">AsB</text>
              </g>
            );
          })()}

          {/* Aspect chords */}
          {visibleAspects.map((asp: any, i: number) => {
            const [ax, ay] = polar(cx, cy, rA, asp.lon_a + off);
            const [bx, by] = polar(cx, cy, rB, asp.lon_b + off);
            const active = isLineActive(asp);
            const info: SelectedOrrery = {
              kind: "aspect",
              label: `${data.labels.a} ${asp.planet_a} ${asp.aspect} ${data.labels.b} ${asp.planet_b}`,
              detail: `Orb ${asp.orb_str || `${Number(asp.orb).toFixed(2)}°`} — ${asp.meaning || ""}`,
              planetA: asp.planet_a,
              planetB: asp.planet_b,
              nature: asp.nature,
            };
            return (
              <line
                key={i}
                x1={ax} y1={ay} x2={bx} y2={by}
                stroke={asp.nature === "harmony" ? "#34c283" : "#e39a40"}
                strokeWidth={active && activeInfo ? 2.6 : asp.orb <= 2 ? 1.85 : 1.05}
                strokeOpacity={active ? (asp.orb <= 2 || activeInfo ? 0.92 : 0.48) : 0.1}
                style={{ cursor: "pointer", transition: "stroke-opacity 0.2s ease, stroke-width 0.2s ease" }}
                onMouseEnter={() => setHoverInfo(info)}
                onMouseLeave={() => setHoverInfo(null)}
                onClick={() => toggleLock(info)}
              />
            );
          })}

          {/* Person A solid nodes */}
          {visibleA.map(([p, d]: [string, any]) => {
            const [x, y] = polar(cx, cy, rA, d.lon + off);
            const lit = isNodeHighlighted("a", p);
            const info: SelectedOrrery = {
              kind: "planet",
              label: `${data.labels.a} · ${p} in ${d.sign} (${d.dms || `${d.lon.toFixed(1)}°`})`,
              detail: "Showing all cross-chart links from this planet. Click again to clear.",
              planetA: p,
            };
            return (
              <g
                key={`a-${p}`}
                opacity={lit ? 1 : 0.28}
                style={{ cursor: "pointer", transition: "opacity 0.2s ease" }}
                onMouseEnter={() => setHoverInfo(info)}
                onMouseLeave={() => setHoverInfo(null)}
                onClick={() => toggleLock(info)}
              >
                <circle cx={x} cy={y} r={11.5} fill={PLANET_COLOR[p]} stroke="#f8f4ec" strokeWidth="1.5" />
                <text x={x} y={y + 0.6} textAnchor="middle" dominantBaseline="middle" fontSize="9.5" fontWeight="800" fill="#fff">
                  {PLANET_ABBR[p]}
                </text>
              </g>
            );
          })}

          {/* Person B ringed nodes */}
          {visibleB.map(([p, d]: [string, any]) => {
            const [x, y] = polar(cx, cy, rB, d.lon + off);
            const lit = isNodeHighlighted("b", p);
            const info: SelectedOrrery = {
              kind: "planet",
              label: `${data.labels.b} · ${p} in ${d.sign} (${d.dms || `${d.lon.toFixed(1)}°`})`,
              detail: "Showing all cross-chart links to this planet. Click again to clear.",
              planetB: p,
            };
            return (
              <g
                key={`b-${p}`}
                opacity={lit ? 1 : 0.28}
                style={{ cursor: "pointer", transition: "opacity 0.2s ease" }}
                onMouseEnter={() => setHoverInfo(info)}
                onMouseLeave={() => setHoverInfo(null)}
                onClick={() => toggleLock(info)}
              >
                <circle cx={x} cy={y} r={11.5} fill="#0e1426" stroke={PLANET_COLOR[p]} strokeWidth="2.4" />
                <text x={x} y={y + 0.6} textAnchor="middle" dominantBaseline="middle" fontSize="9.3" fontWeight="800" fill="#f3e6c7">
                  {PLANET_ABBR[p]}
                </text>
              </g>
            );
          })}

          <circle cx={cx} cy={cy} r={46} fill="#0a0f1c" stroke="rgba(214,178,108,0.58)" strokeWidth="1.3" />
          <text x={cx} y={cy - 6} textAnchor="middle" fontSize="17" fontWeight="800" fill="#f5e6c2" className="num">
            {data.aspect_counts.harmony}:{data.aspect_counts.tension}
          </text>
          <text x={cx} y={cy + 13} textAnchor="middle" fontSize="9.5" fontWeight="700" fill="#b7c2d8">
            FLOW : EDGE
          </text>
        </svg>
      </div>

      {/* Interactive Tooltip / Selection Strip */}
      <div
        style={{
          marginTop: 10,
          padding: "10px 12px",
          borderRadius: 12,
          background: "var(--glass-bg-soft)",
          border: "1px solid var(--glass-border-outer)",
          fontSize: "0.82rem",
          minHeight: 54,
        }}
        aria-live="polite"
      >
        {activeInfo ? (
          <>
            <strong style={{ color: activeInfo.nature === "tension" ? "var(--amber)" : activeInfo.nature === "harmony" ? "var(--emerald)" : "var(--primary)" }}>
              {activeInfo.label}
            </strong>
            <div style={{ color: "var(--text-muted)", marginTop: 2 }}>{activeInfo.detail}</div>
          </>
        ) : (
          <div style={{ color: "var(--text-muted)" }}>
            Hover or click any planet node or aspect chord to highlight its links, exact orb, and relational impact.
          </div>
        )}
      </div>

      <div style={{ display: "flex", justifyContent: "center", gap: 12, flexWrap: "wrap", marginTop: 8, fontSize: "0.78rem", color: "var(--text-muted)" }}>
        <span>● Solid = {data.labels.a}</span>
        <span>○ Ring = {data.labels.b}</span>
        <span>AsA/AsB = Ascendants</span>
        <span style={{ color: "var(--emerald)" }}>— Supportive ({data.aspect_counts.harmony})</span>
        <span style={{ color: "var(--amber)" }}>— Friction ({data.aspect_counts.tension})</span>
      </div>
    </div>
  );
};

export const SynastryTab: React.FC<Props> = ({
  birth,
  savedProfiles,
  readingDepth = "balanced",
  initialView = "milan",
  onSwitchView,
  partnerB,
  brideIs = "auto",
  onPartnerBChange,
  onSwapPartners,
  result: res,
  onResultChange,
  onExportPdf,
}) => {
  const [mode, setMode] = useState<"romance" | "business" | "friendship">("romance");
  const [tzHintB, setTzHintB] = useState("");
  const [showManualCoords, setShowManualCoords] = useState(false);
  const [openKoota, setOpenKoota] = useState<string | null>("Nadi");
  const [showPapaDetail, setShowPapaDetail] = useState(false);
  const [openPorutham, setOpenPorutham] = useState<string | null>(null);
  const [openDim, setOpenDim] = useState<string | null>(null);
  const [overlayDir, setOverlayDir] = useState<"b_in_a" | "a_in_b">("b_in_a");
  const [aspectSystem, setAspectSystem] = useState<"degree" | "vedic_drishti">("degree");
  const [aspectFilter, setAspectFilter] = useState<"all" | "harmony" | "tension">("all");
  const [pdfMenuOpen, setPdfMenuOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const pdfBtnRef = useRef<HTMLButtonElement>(null);

  const isMilan = initialView === "milan";
  const pbDate = `${String(partnerB.year).padStart(4, "0")}-${String(partnerB.month).padStart(2, "0")}-${String(partnerB.day).padStart(2, "0")}`;
  const anyTimeUnknown = !birth.birth_time_known || !partnerB.birth_time_known;

  const updatePartnerB = (next: BirthInput, nextMode = mode, nextBride = brideIs) => {
    onPartnerBChange(next, nextMode, nextBride);
  };

  const selectLocB = (loc: GeoLocationResult) => {
    setTzHintB(`${loc.tz} · ${loc.utc_offset}`);
    updatePartnerB({
      ...partnerB,
      lat: loc.lat,
      lon: loc.lon,
      tz_name: loc.tz,
      location_label: loc.display_name,
    });
  };

  const compare = async (opts?: {
    a?: BirthInput;
    b?: BirthInput;
    mode?: "romance" | "business" | "friendship";
    brideIs?: "auto" | "a" | "b";
  }) => {
    const pA = opts?.a || birth;
    const pB = opts?.b || partnerB;
    const activeMode = opts?.mode || mode;
    const activeBride = opts?.brideIs || brideIs;
    setLoading(true);
    setErr(null);
    onPartnerBChange(pB, activeMode, activeBride);
    try {
      const r = await fetch(`${API_BASE}/api/synastry`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          partner_a: pA,
          partner_b: pB,
          mode: activeMode,
          bride_is: activeBride,
          reading_depth: readingDepth,
        }),
      });
      if (!r.ok) {
        const d = await r.json().catch(() => ({}));
        throw new Error(d.detail || `Match failed (${r.status})`);
      }
      onResultChange(await r.json());
    } catch (e: any) {
      setErr(e.message || "Could not run compatibility check.");
    } finally {
      setLoading(false);
    }
  };

  const handleSwap = () => {
    const oldA = birth;
    const oldB = partnerB;
    const flippedBride: "auto" | "a" | "b" =
      brideIs === "auto" ? "auto" : brideIs === "a" ? "b" : "a";
    onSwapPartners?.();
    if (res) {
      compare({ a: oldB, b: oldA, brideIs: flippedBride });
    }
  };

  const kootaBadge = (status: string) => {
    if (status === "Strong" || status === "Cancelled") return "badge-emerald";
    if (status === "Moderate") return "badge-gold";
    return "badge-primary";
  };

  const yogaBadge = (pol: string) => {
    if (pol === "Positive") return "badge-emerald";
    if (pol === "Mixed") return "badge-gold";
    return "badge-primary";
  };

  const displayedAspects: any[] = res
    ? (aspectSystem === "vedic_drishti" ? (res.vedic_drishti || []) : (res.synastry_aspects || []))
    : [];
  const filteredAspects = displayedAspects.filter((a) => aspectFilter === "all" || a.nature === aspectFilter);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Shared Partner B Input Header + View Switcher + Split PDF */}
      <div className="card">
        <div className="card-header" style={{ flexWrap: "wrap", gap: 10 }}>
          <div>
            <h1 className="card-title" style={{ fontSize: "1.34rem" }}>
              {isMilan ? (
                <><Heart size={18} style={{ color: "var(--gold)" }} aria-hidden="true" /> Kundali Milan — Traditional Compatibility</>
              ) : (
                <><Users size={18} style={{ color: "var(--accent-sky)" }} aria-hidden="true" /> Synastry Overlay — Relationship Dynamics</>
              )}
            </h1>
            <p className="card-subtitle">
              {isMilan
                ? `Traditional Vedic matching for ${birth.name} & ${partnerB.name}: 36-point Ashtakoota, Manglik/Bhanga, Papa Samyam, 10 Poruthams, 5-year Dasha sync & Jaimini mirror.`
                : `Inter-chart analysis for ${birth.name} & ${partnerB.name} (${lensTitle(mode)} Lens): Dual-Ring Orrery, cross-chart yogas, mutual domain impact, house overlays & aspects.`}
            </p>
          </div>

          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
            {onSwitchView && (
              <div className="seg" role="tablist" aria-label="Relationship view">
                <button type="button" role="tab" aria-selected={isMilan} className={isMilan ? "active" : ""} onClick={() => onSwitchView("milan")}>
                  Kundali Milan
                </button>
                <button type="button" role="tab" aria-selected={!isMilan} className={!isMilan ? "active" : ""} onClick={() => onSwitchView("synastry")}>
                  Synastry Overlay
                </button>
              </div>
            )}

            {onSwapPartners && (
              <button type="button" className="btn btn-sm" onClick={handleSwap} title="Swap Person A and Person B charts">
                <ArrowLeftRight size={13} aria-hidden="true" /> Swap A ↔ B
              </button>
            )}

            {savedProfiles.length > 0 && (
              <select
                className="select"
                aria-label="Load saved profile for Person B"
                defaultValue=""
                onChange={(e) => {
                  const found = savedProfiles.find((p) => p.id === e.target.value);
                  if (found) updatePartnerB(found.birth);
                }}
              >
                <option value="">Load saved chart…</option>
                {savedProfiles.map((p) => <option key={p.id} value={p.id}>{p.birth.name}</option>)}
              </select>
            )}

            {onExportPdf && (
              <>
                <button
                  ref={pdfBtnRef}
                  type="button"
                  className="btn btn-sm"
                  aria-expanded={pdfMenuOpen}
                  aria-haspopup="menu"
                  onClick={() => setPdfMenuOpen((v) => !v)}
                >
                  <FileText size={13} aria-hidden="true" /> Export PDF <ChevronDown size={12} aria-hidden="true" />
                </button>
                <PortalMenu open={pdfMenuOpen} anchorRef={pdfBtnRef} onClose={() => setPdfMenuOpen(false)} align="right" minWidth={270}>
                  <button
                    type="button"
                    className="dropdown-item"
                    onClick={() => {
                      setPdfMenuOpen(false);
                      onPartnerBChange(partnerB, mode, brideIs);
                      onExportPdf(isMilan ? "milan" : "synastry");
                    }}
                  >
                    <div>
                      <div style={{ fontWeight: 700, fontSize: "0.85rem" }}>Export Current Section PDF</div>
                      <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>
                        {isMilan ? "Kundali Milan (uncollapsed + D1/D9)" : `Synastry Overlay (${lensTitle(mode)} Lens)`}
                      </div>
                    </div>
                  </button>
                  <button
                    type="button"
                    className="dropdown-item"
                    onClick={() => {
                      setPdfMenuOpen(false);
                      onPartnerBChange(partnerB, mode, brideIs);
                      onExportPdf("relationship_dossier");
                    }}
                  >
                    <div>
                      <div style={{ fontWeight: 700, fontSize: "0.85rem" }}>Export Combined Relationship Dossier</div>
                      <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>
                        Milan + Synastry + Yogas + Mutual Impact
                      </div>
                    </div>
                  </button>
                </PortalMenu>
              </>
            )}
          </div>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: 12, alignItems: "end" }}>
          <div className="field">
            <label htmlFor="pb-name">Person B Name</label>
            <input id="pb-name" className="input" value={partnerB.name} onChange={(e) => updatePartnerB({ ...partnerB, name: e.target.value })} />
          </div>
          <div className="field">
            <label>Date of Birth</label>
            <GlassDatePicker
              value={pbDate}
              ariaLabel="Person B date of birth"
              onChange={(iso) => {
                const [y, m, d] = iso.split("-").map(Number);
                if (y) updatePartnerB({ ...partnerB, year: y, month: m, day: d });
              }}
            />
          </div>
          <div className="field">
            <label>Birth Time</label>
            <GlassTimePicker
              hour={partnerB.hour}
              minute={partnerB.minute}
              disabled={!partnerB.birth_time_known}
              ariaLabel="Person B birth time"
              onChange={(h, m) => updatePartnerB({ ...partnerB, hour: h, minute: m })}
            />
          </div>
          <LocationAutocomplete
            id="pb-place"
            label="Person B Birthplace"
            value={partnerB.location_label || ""}
            dateIso={pbDate}
            tzBadge={tzHintB || partnerB.tz_name || undefined}
            onSelect={selectLocB}
          />
          <div className="field">
            <label htmlFor="pb-gender">Person B Gender (Optional)</label>
            <select
              id="pb-gender"
              className="select"
              value={partnerB.gender || "unspecified"}
              onChange={(e) => {
                const nextG = e.target.value as "unspecified" | "male" | "female";
                const nextB = { ...partnerB, gender: nextG };
                updatePartnerB(nextB, mode, "auto");
                if (res) compare({ b: nextB, brideIs: "auto" });
              }}
            >
              <option value="unspecified">Prefer not to specify</option>
              <option value="male">Male (Groom / Purusha)</option>
              <option value="female">Female (Bride / Stri)</option>
            </select>
          </div>
        </div>

        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10, marginTop: 12, flexWrap: "wrap" }}>
          <div style={{ display: "flex", gap: 12, flexWrap: "wrap", alignItems: "center" }}>
            <label style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: "0.82rem", color: "var(--text-muted)", cursor: "pointer" }}>
              <input
                type="checkbox"
                checked={!partnerB.birth_time_known}
                onChange={(e) => updatePartnerB({ ...partnerB, birth_time_known: !e.target.checked })}
              />
              Time unknown (Moon-only matching)
            </label>
            <button type="button" className="btn btn-sm" onClick={() => setShowManualCoords((v) => !v)}>
              <SlidersHorizontal size={12} aria-hidden="true" /> Advanced coordinates
            </button>

            {isMilan ? (
              <div className="seg" role="group" aria-label="Traditional directional role">
                <button
                  type="button"
                  className={brideIs === "auto" ? "active" : ""}
                  onClick={() => { updatePartnerB(partnerB, mode, "auto"); if (res) compare({ brideIs: "auto" }); }}
                  title="Automatically selects Bride → Groom from Gender fields in Birth Details"
                >
                  Auto
                </button>
                <button
                  type="button"
                  className={brideIs === "b" ? "active" : ""}
                  onClick={() => { updatePartnerB(partnerB, mode, "b"); if (res) compare({ brideIs: "b" }); }}
                  title="Counts directional Kootas from Person B → Person A"
                >
                  {partnerB.name.split(" ")[0] || "B"} = Bride
                </button>
                <button
                  type="button"
                  className={brideIs === "a" ? "active" : ""}
                  onClick={() => { updatePartnerB(partnerB, mode, "a"); if (res) compare({ brideIs: "a" }); }}
                  title="Counts directional Kootas from Person A → Person B"
                >
                  {birth.name.split(" ")[0] || "A"} = Bride
                </button>
              </div>
            ) : (
              <div className="seg" role="group" aria-label="Synastry lens">
                <button type="button" className={mode === "romance" ? "active" : ""} onClick={() => { setMode("romance"); if (res) compare({ mode: "romance" }); }}>
                  <Heart size={12} style={{ verticalAlign: "-2px", marginRight: 4 }} aria-hidden="true" />Romance
                </button>
                <button type="button" className={mode === "business" ? "active" : ""} onClick={() => { setMode("business"); if (res) compare({ mode: "business" }); }}>
                  <Briefcase size={12} style={{ verticalAlign: "-2px", marginRight: 4 }} aria-hidden="true" />Co-Founder
                </button>
                <button type="button" className={mode === "friendship" ? "active" : ""} onClick={() => { setMode("friendship"); if (res) compare({ mode: "friendship" }); }}>
                  <Users size={12} style={{ verticalAlign: "-2px", marginRight: 4 }} aria-hidden="true" />Friendship
                </button>
              </div>
            )}
          </div>

          <button type="button" className="btn btn-primary" onClick={() => compare()} disabled={loading}>
            {loading ? "Calculating…" : isMilan ? "Run Kundali Milan" : "Run Synastry Overlay"}
          </button>
        </div>

        {anyTimeUnknown && (
          <div className="banner banner-info" style={{ marginTop: 12, marginBottom: 0, fontSize: "0.82rem" }}>
            <AlertTriangle size={14} style={{ verticalAlign: "-2px", marginRight: 6 }} aria-hidden="true" />
            <strong>Moon-only matching active:</strong> Because birth time is unknown for one or both charts, Lagna Manglik, D9 Navamsa Lagna, House Overlays, Jaimini Darakaraka/UL, and house-based cross-chart yogas are cleanly withheld rather than guessed.
          </div>
        )}

        {showManualCoords && (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: 10, marginTop: 12, padding: 12, borderRadius: 12, background: "var(--glass-bg-soft)", border: "1px solid var(--glass-border-outer)" }}>
            <div className="field"><label>Latitude (°N)</label><input className="input num" type="number" step="0.0001" value={partnerB.lat} onChange={(e) => updatePartnerB({ ...partnerB, lat: Number(e.target.value), tz_name: undefined })} /></div>
            <div className="field"><label>Longitude (°E)</label><input className="input num" type="number" step="0.0001" value={partnerB.lon} onChange={(e) => updatePartnerB({ ...partnerB, lon: Number(e.target.value), tz_name: undefined })} /></div>
            <div className="field"><label>Timezone Override</label><input className="input num" value={partnerB.tz_name || ""} placeholder="Auto-detect" onChange={(e) => updatePartnerB({ ...partnerB, tz_name: e.target.value || undefined })} /></div>
          </div>
        )}

        {err && <div className="banner banner-warn" role="alert" style={{ marginTop: 12, marginBottom: 0 }}>{err}</div>}
      </div>

      {/* Empty State */}
      {!res && (
        <div className="grid-2">
          <div className="card insight-accent-sage">
            <h2 className="card-title">What’s in Kundali Milan</h2>
            <p className="insight-prose" style={{ fontSize: "0.9rem" }}>
              Traditional marriage &amp; family matching: directional <strong>8 Ashtakoota Kootas</strong>, reconciled <strong>Manglik + explicit Bhanga pass/fail audit</strong>, expandable planet-by-planet <strong>Papa Samyam</strong>, South Indian <strong>10 Poruthams</strong> (5 Essential marked), <strong>Jaimini UL 2nd &amp; D9 dignity</strong>, and a <strong>5-year Dasha &amp; Sade Sati timeline</strong>.
            </p>
          </div>
          <div className="card" style={{ borderLeft: "3px solid var(--accent-sky)" }}>
            <h2 className="card-title">What’s in Synastry Overlay</h2>
            <p className="insight-prose" style={{ fontSize: "0.9rem" }}>
              Composed inter-chart analysis for <strong>Romance, Co-Founders, or Friendship</strong>: interactive <strong>Dual-Ring Orrery</strong>, <strong>Inter-Chart Planetary Yogas</strong> (positive &amp; challenging), <strong>Mutual Life-Domain Impact Matrix (A→B &amp; B→A)</strong>, bespoke planet × house overlays, Degree vs. Vedic Graha Drishti aspects, Tara-Bala, Composite Midpoints, and chart-driven conversation prompts.
            </p>
          </div>
        </div>
      )}

      {/* ==================== VIEW A: KUNDALI MILAN ==================== */}
      {res && isMilan && (
        <>
          <div className="card" style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 18 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 18, flexWrap: "wrap" }}>
              <ScoreRing score={res.total_score} max={36} label="Ashtakoota score" />
              <div>
                <div style={{ fontSize: "0.78rem", fontWeight: 700, color: "var(--gold)" }}>Traditional 36-Point Ashtakoota Guna Milan</div>
                <h2 style={{ fontSize: "1.45rem", color: "var(--primary)", margin: "2px 0 4px" }}>{res.verdict}</h2>
                <div className="meta-row">
                  <span>{res.labels.a} × {res.labels.b}</span>
                  <span className="meta-sep">·</span>
                  <span className="num">Dashakoota: {res.poruthams_matched}/10 ({res.essential_poruthams_matched ?? "—"}/5 Essential)</span>
                  <span className="meta-sep">·</span>
                  <span className="num">Papa Samyam diff: {res.dosha_summary?.papa_samyam_diff ?? "—"}</span>
                </div>
                {res.directional_roles?.note && (
                  <div style={{ fontSize: "0.78rem", color: "var(--text-muted)", marginTop: 4 }}>{res.directional_roles.note}</div>
                )}
              </div>
            </div>
            {onSwitchView && (
              <button type="button" className="btn btn-sm" onClick={() => onSwitchView("synastry")}>
                Open Synastry Overlay &amp; Mutual Impact →
              </button>
            )}
          </div>

          {/* 8 Ashtakoota Kootas Expanded */}
          <section className="card">
            <div className="card-header">
              <div>
                <h2 className="card-title"><Sparkles size={17} style={{ color: "var(--gold)" }} aria-hidden="true" /> Ashtakoota Factors (8 Kootas)</h2>
                <p className="card-subtitle">Select any factor to inspect its meaning, classical Bhanga exceptions, North vs. South rule differences, and practical guidance</p>
              </div>
            </div>
            <div className="grid-2" style={{ gap: 10 }}>
              {res.ashtakoota.map((k: any) => {
                const isOpen = openKoota === k.koota;
                const status = k.status || (k.score / k.max >= 0.7 ? "Strong" : "Moderate");
                return (
                  <article key={k.koota} className="stat-tile" style={{ padding: 14 }}>
                    <button
                      type="button"
                      aria-expanded={isOpen}
                      onClick={() => setOpenKoota(isOpen ? null : k.koota)}
                      style={{ width: "100%", border: "none", background: "transparent", padding: 0, textAlign: "left", color: "inherit", fontFamily: "inherit", cursor: "pointer" }}
                    >
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                        <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                          <strong style={{ fontSize: "0.96rem", color: "var(--primary)" }}>{k.koota}</strong>
                          <span className={`badge ${kootaBadge(status)}`}>{status}</span>
                        </div>
                        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                          <span className="num" style={{ fontWeight: 700, fontSize: "0.92rem", color: "var(--primary)" }}>{k.score} / {k.max}</span>
                          {isOpen ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
                        </div>
                      </div>
                      <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", marginTop: 4 }}>
                        {res.labels.a}: <strong>{k.a}</strong> · {res.labels.b}: <strong>{k.b}</strong> · <span style={{ color: "var(--text-faint)" }}>{k.pillar || k.note}</span>
                      </div>
                    </button>
                    {isOpen && (
                      <div style={{ marginTop: 10, paddingTop: 9, borderTop: "1px solid var(--glass-border-outer)", fontSize: "0.84rem", lineHeight: 1.56, display: "flex", flexDirection: "column", gap: 6 }}>
                        <div>
                          <strong>What it measures:</strong> {k.plain_meaning || k.note}
                          {k.koota === "Yoni" && (
                            <span style={{ color: "var(--text-faint)", marginLeft: 4 }} title="Ancient star symbolism — never human gender or identity.">
                              (Symbolic animal polarity only, not human gender.)
                            </span>
                          )}
                        </div>
                        <div><strong>Pair evaluation:</strong> {k.interpretation || k.note}</div>
                        {k.yoni_gender_note && (
                          <div style={{ fontSize: "0.79rem", color: "var(--text-muted)" }}><strong>Classical polarity note:</strong> {k.yoni_gender_note}</div>
                        )}
                        {k.rule_diff_note && (
                          <div style={{ fontSize: "0.79rem", color: "var(--gold)" }}><strong>Rule difference:</strong> {k.rule_diff_note}</div>
                        )}
                        {k.action_tip && (
                          <div style={{ color: "var(--emerald)" }}><strong>Practical guidance:</strong> {k.action_tip}</div>
                        )}
                      </div>
                    )}
                  </article>
                );
              })}
            </div>
          </section>

          {/* Complete Dosha, Manglik + Bhanga Pass/Fail + Expandable Papa Samyam */}
          {res.dosha_summary && (
            <section className="card">
              <div className="card-header">
                <div>
                  <h2 className="card-title"><ShieldCheck size={17} style={{ color: "var(--emerald)" }} aria-hidden="true" /> Manglik, Bhanga &amp; Papa Samyam Audit</h2>
                  <p className="card-subtitle">Reconciled uniformly across Lagna, Moon &amp; Venus with deterministic pass/fail cancellation rules</p>
                </div>
              </div>
              <div className="grid-2" style={{ gap: 12 }}>
                <div className="stat-tile">
                  <div style={{ fontWeight: 700, fontSize: "0.9rem", color: "var(--primary)", marginBottom: 6 }}>
                    <ExplainTerm term="Manglik Dosha" label="Manglik (Kuja) Dosha Check" />
                  </div>
                  <div style={{ fontSize: "0.84rem", marginBottom: 8 }}>{res.dosha_summary.kuja_balance}</div>
                  {res.dosha_summary.manglik_refs_a && res.dosha_summary.manglik_refs_b && (
                    <div className="table-wrap">
                      <table className="data" style={{ fontSize: "0.8rem" }}>
                        <thead><tr><th>Reference</th><th>{res.labels.a}</th><th>{res.labels.b}</th></tr></thead>
                        <tbody>
                          <tr>
                            <td>Overall Status</td>
                            <td><span className={`badge ${res.dosha_summary.manglik_refs_a.effective_active ? "badge-gold" : "badge-emerald"}`}>{res.dosha_summary.kuja_a}</span></td>
                            <td><span className={`badge ${res.dosha_summary.manglik_refs_b.effective_active ? "badge-gold" : "badge-emerald"}`}>{res.dosha_summary.kuja_b}</span></td>
                          </tr>
                          <tr>
                            <td>From Lagna</td>
                            <td className="num">{res.dosha_summary.manglik_refs_a.from_lagna_house ? `H${res.dosha_summary.manglik_refs_a.from_lagna_house} (${res.dosha_summary.manglik_refs_a.from_lagna_active ? "Active" : "Clear"})` : "Time unknown"}</td>
                            <td className="num">{res.dosha_summary.manglik_refs_b.from_lagna_house ? `H${res.dosha_summary.manglik_refs_b.from_lagna_house} (${res.dosha_summary.manglik_refs_b.from_lagna_active ? "Active" : "Clear"})` : "Time unknown"}</td>
                          </tr>
                          <tr>
                            <td>From Moon</td>
                            <td className="num">H{res.dosha_summary.manglik_refs_a.from_moon_house} ({res.dosha_summary.manglik_refs_a.from_moon_active ? "Active" : "Clear"})</td>
                            <td className="num">H{res.dosha_summary.manglik_refs_b.from_moon_house} ({res.dosha_summary.manglik_refs_b.from_moon_active ? "Active" : "Clear"})</td>
                          </tr>
                          <tr>
                            <td>From Venus</td>
                            <td className="num">H{res.dosha_summary.manglik_refs_a.from_venus_house} ({res.dosha_summary.manglik_refs_a.from_venus_active ? "Active" : "Clear"})</td>
                            <td className="num">H{res.dosha_summary.manglik_refs_b.from_venus_house} ({res.dosha_summary.manglik_refs_b.from_venus_active ? "Active" : "Clear"})</td>
                          </tr>
                          <tr>
                            <td>
                              <button
                                type="button"
                                aria-expanded={showPapaDetail}
                                onClick={() => setShowPapaDetail((v) => !v)}
                                style={{ border: "none", background: "transparent", padding: 0, color: "var(--primary)", font: "inherit", fontWeight: 700, cursor: "pointer", display: "inline-flex", alignItems: "center", gap: 4 }}
                              >
                                Papa Samyam (L+M) {showPapaDetail ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                              </button>
                            </td>
                            <td className="num"><strong>{res.dosha_summary.manglik_refs_a.papa_samyam}</strong></td>
                            <td className="num"><strong>{res.dosha_summary.manglik_refs_b.papa_samyam}</strong></td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  )}

                  {showPapaDetail && res.dosha_summary.manglik_refs_a?.papa_rows && res.dosha_summary.manglik_refs_b?.papa_rows && (
                    <div style={{ marginTop: 10, paddingTop: 8, borderTop: "1px solid var(--glass-border-outer)" }}>
                      <div style={{ fontSize: "0.78rem", fontWeight: 700, color: "var(--primary)", marginBottom: 6 }}>
                        Planet-by-Planet Papa Samyam Weights (Mars 1.0 · Saturn 1.0 · Rahu/Ketu 0.75 · Sun 0.5)
                      </div>
                      <div className="table-wrap">
                        <table className="data" style={{ fontSize: "0.76rem" }}>
                          <thead><tr><th>Planet</th><th>{res.labels.a} (L / M / V)</th><th>{res.labels.b} (L / M / V)</th></tr></thead>
                          <tbody>
                            {res.dosha_summary.manglik_refs_a.papa_rows.map((ra: any, idx: number) => {
                              const rb = res.dosha_summary.manglik_refs_b.papa_rows[idx];
                              return (
                                <tr key={ra.planet}>
                                  <td><strong>{ra.planet}</strong> ({ra.base_weight})</td>
                                  <td className="num">{ra.lagna_weight} / {ra.moon_weight} / {ra.venus_weight} = <strong>{ra.row_total}</strong></td>
                                  <td className="num">{rb.lagna_weight} / {rb.moon_weight} / {rb.venus_weight} = <strong>{rb.row_total}</strong></td>
                                </tr>
                              );
                            })}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  )}

                  {res.dosha_summary.papa_samyam_note && (
                    <div style={{ fontSize: "0.79rem", color: "var(--text-muted)", marginTop: 6 }}>{res.dosha_summary.papa_samyam_note}</div>
                  )}
                </div>

                <div style={{ display: "flex", flexDirection: "column", gap: 9 }}>
                  {/* Explicit Bhanga Pass/Fail Matrix */}
                  {res.dosha_summary.manglik_refs_a?.bhanga_rules && (
                    <div className="stat-tile">
                      <div style={{ fontWeight: 700, fontSize: "0.86rem", color: "var(--primary)", marginBottom: 6 }}>
                        Deterministic Manglik Bhanga Rules
                      </div>
                      <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                        {res.dosha_summary.manglik_refs_a.bhanga_rules.map((ra: any, idx: number) => {
                          const rb = res.dosha_summary.manglik_refs_b?.bhanga_rules?.[idx];
                          return (
                            <div key={ra.rule} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, fontSize: "0.78rem", flexWrap: "wrap" }}>
                              <span style={{ color: "var(--text-muted)" }}>{ra.rule}</span>
                              <span style={{ display: "inline-flex", gap: 5, whiteSpace: "nowrap" }}>
                                <span className={`badge ${ra.passed ? "badge-emerald" : "badge-muted"}`}>A: {ra.passed ? "Pass" : "No"}</span>
                                {rb && <span className={`badge ${rb.passed ? "badge-emerald" : "badge-muted"}`}>B: {rb.passed ? "Pass" : "No"}</span>}
                              </span>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  <div className="stat-tile">
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <strong>Nadi Check</strong>
                      <span className={`badge ${!res.dosha_summary.nadi_dosha || res.dosha_summary.nadi_cancellation ? "badge-emerald" : "badge-gold"}`}>
                        {!res.dosha_summary.nadi_dosha ? "Clear" : res.dosha_summary.nadi_cancellation ? "Mitigated" : "Review"}
                      </span>
                    </div>
                    <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", marginTop: 4 }}>
                      {res.dosha_summary.nadi_cancellation || (res.dosha_summary.nadi_dosha ? "Same Nadi — cultural symbolism only, not a medical verdict." : "Different Nadis — classically favored.")}
                    </div>
                  </div>
                  <div className="stat-tile">
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <strong>Bhakoot Check</strong>
                      <span className={`badge ${!res.dosha_summary.bhakoot_dosha || res.dosha_summary.bhakoot_cancellation ? "badge-emerald" : "badge-gold"}`}>
                        {!res.dosha_summary.bhakoot_dosha ? "Clear" : res.dosha_summary.bhakoot_cancellation ? "Cancelled" : "Review"}
                      </span>
                    </div>
                    <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", marginTop: 4 }}>
                      {res.dosha_summary.bhakoot_cancellation || (res.dosha_summary.bhakoot_dosha ? "Contrasting Moon-sign axis — align routines and financial priorities early." : "Supportive Moon-sign axis.")}
                    </div>
                  </div>
                  <div className="stat-tile">
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <strong>Rajju &amp; Vedha (South Indian)</strong>
                      <span className={`badge ${!res.dosha_summary.same_rajju && !res.dosha_summary.vedha_present ? "badge-emerald" : "badge-gold"}`}>
                        {!res.dosha_summary.same_rajju && !res.dosha_summary.vedha_present ? "Both Clear" : "Check Details"}
                      </span>
                    </div>
                    <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", marginTop: 4 }}>
                      Rajju: {res.dosha_summary.same_rajju ? "Same group (review with family tradition)" : "Different groups (clear)"} · Vedha: {res.dosha_summary.vedha_present ? "Obstruction pair present" : "No Vedha obstruction"}
                    </div>
                  </div>
                </div>
              </div>
            </section>
          )}

          {/* Jaimini / D9 / UL-2nd + 5-Year Dasha & Sade Sati Sync */}
          <div className="grid-2">
            <section className="card">
              <h2 className="card-title" style={{ marginBottom: 10 }}>
                <ExplainTerm term="Navamsa" label="Jaimini & D9 Marriage Mirror" />
              </h2>
              {res.d9_check?.available ? (
                <div style={{ display: "flex", flexDirection: "column", gap: 8, fontSize: "0.85rem" }}>
                  <div className="stat-tile">
                    <div><strong>D9 Ascendant:</strong> {res.d9_check.d9_asc_pair}</div>
                    <div style={{ marginTop: 4 }}>
                      <strong>D9 Venus:</strong> {res.d9_check.venus_a} <span className="badge badge-muted">{res.d9_check.venus_a_dignity || "Standard"}</span> × {res.d9_check.venus_b} <span className="badge badge-muted">{res.d9_check.venus_b_dignity || "Standard"}</span>
                    </div>
                    <div style={{ marginTop: 4 }}>
                      <strong>D9 Jupiter:</strong> {res.d9_check.jupiter_a || "—"} <span className="badge badge-muted">{res.d9_check.jupiter_a_dignity || "Standard"}</span> × {res.d9_check.jupiter_b || "—"} <span className="badge badge-muted">{res.d9_check.jupiter_b_dignity || "Standard"}</span>
                    </div>
                    <div style={{ color: "var(--text-muted)", marginTop: 5 }}>
                      7th Lords: {res.d9_check.seventh_lords} · Venus–Mars element harmony:{" "}
                      <span style={{ whiteSpace: "nowrap", fontWeight: 600, color: res.d9_check.venus_mars_harmony ? "var(--emerald)" : "var(--text-muted)" }}>
                        {res.d9_check.venus_mars_harmony ? <>Yes&nbsp;<Check size={13} style={{ verticalAlign: "-2px" }} aria-hidden="true" /></> : "Complementary"}
                      </span>
                    </div>
                  </div>
                  {res.jaimini_mirror?.available && (
                    <div className="stat-tile">
                      <strong>{res.jaimini_mirror.ul_axis_note}</strong>
                      {(res.jaimini_mirror.ul_a_2nd || res.jaimini_mirror.ul_b_2nd) && (
                        <div style={{ fontSize: "0.79rem", color: "var(--gold)", marginTop: 4 }}>
                          2nd from UL (sustenance):{" "}
                          {res.jaimini_mirror.ul_a_2nd && <span>{res.labels.a} {res.jaimini_mirror.ul_a_2nd.sign} (Lord {res.jaimini_mirror.ul_a_2nd.lord})</span>}
                          {" · "}
                          {res.jaimini_mirror.ul_b_2nd && <span>{res.labels.b} {res.jaimini_mirror.ul_b_2nd.sign} (Lord {res.jaimini_mirror.ul_b_2nd.lord})</span>}
                        </div>
                      )}
                      {res.jaimini_mirror.notes.map((n: string, i: number) => (
                        <div key={i} style={{ color: "var(--text-muted)", marginTop: 5, lineHeight: 1.5 }}>{n}</div>
                      ))}
                      {(res.jaimini_mirror.spouse_karaka_a || res.jaimini_mirror.spouse_karaka_b) && (
                        <div style={{ marginTop: 7, paddingTop: 7, borderTop: "1px solid var(--glass-border-outer)", fontSize: "0.79rem", color: "var(--text-primary)", display: "flex", flexDirection: "column", gap: 3 }}>
                          {res.jaimini_mirror.spouse_karaka_a && <div>{res.jaimini_mirror.spouse_karaka_a.summary}</div>}
                          {res.jaimini_mirror.spouse_karaka_b && <div>{res.jaimini_mirror.spouse_karaka_b.summary}</div>}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ) : (
                <div style={{ fontSize: "0.85rem", color: "var(--text-muted)" }}>
                  Add exact birth times for both people to unlock D9 Navamsa dignities, Darakaraka (DK), and Upapada Lagna (UL) sustenance checks.
                </div>
              )}
            </section>

            <section className="card">
              <h2 className="card-title" style={{ marginBottom: 10 }}>
                <Clock size={16} aria-hidden="true" /> Active Dasha &amp; 5-Year Timing Sync
              </h2>
              {res.dasha_sync?.available ? (
                <div style={{ display: "flex", flexDirection: "column", gap: 10, fontSize: "0.84rem" }}>
                  <div className="grid-2" style={{ gap: 8 }}>
                    <div className="stat-tile">
                      <div className="stat-label">{res.labels.a}</div>
                      <strong className="num">{res.dasha_sync.a.md}–{res.dasha_sync.a.ad}</strong>
                      <div style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{res.dasha_sync.a.season} (until {res.dasha_sync.a.ad_end})</div>
                    </div>
                    <div className="stat-tile">
                      <div className="stat-label">{res.labels.b}</div>
                      <strong className="num">{res.dasha_sync.b.md}–{res.dasha_sync.b.ad}</strong>
                      <div style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{res.dasha_sync.b.season} (until {res.dasha_sync.b.ad_end})</div>
                    </div>
                  </div>
                  <div style={{ color: "var(--text-muted)", lineHeight: 1.5 }}>{res.dasha_sync.sync_note}</div>
                  {res.dasha_sync.timeline_5y?.length > 0 && (
                    <div style={{ overflowX: "auto", paddingBottom: 4 }}>
                      <div style={{ display: "flex", gap: 8, minWidth: "max-content" }}>
                        {res.dasha_sync.timeline_5y.map((b: any) => (
                          <div
                            key={b.date_iso}
                            className="stat-tile"
                            style={{
                              minWidth: 138,
                              padding: "8px 10px",
                              borderColor: b.sade_sati_overlap ? "var(--amber)" : b.sync_tag === "Aligned Expansion" ? "var(--emerald)" : "var(--glass-border-outer)",
                            }}
                          >
                            <div className="num" style={{ fontWeight: 700, fontSize: "0.78rem", color: "var(--primary)" }}>{b.label}</div>
                            <span className={`badge ${syncBadgeClass(b.sync_tag)}`} style={{ margin: "4px 0" }}>{b.sync_tag}</span>
                            <div className="num" style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>A: {b.a_period}</div>
                            <div className="num" style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>B: {b.b_period}</div>
                            {(b.sade_sati_a || b.sade_sati_b) && (
                              <div style={{ fontSize: "0.75rem", color: "var(--amber)", marginTop: 3, fontWeight: 600 }}>
                                {b.sade_sati_overlap ? "Dual Sade Sati/Dhaiya" : b.sade_sati_a ? `A: ${b.sade_sati_a}` : `B: ${b.sade_sati_b}`}
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div style={{ fontSize: "0.85rem", color: "var(--text-muted)" }}>
                  Exact birth times for both charts unlock side-by-side 5-year Vimshottari life-season &amp; Sade Sati overlap tracking.
                </div>
              )}
            </section>
          </div>

          {/* Expandable South Indian Dashakoota (10 Poruthams) */}
          <section className="card">
            <div className="card-header">
              <div>
                <h2 className="card-title">South Indian Dashakoota ({res.poruthams_matched}/10 Poruthams · {res.essential_poruthams_matched ?? "—"}/5 Essential)</h2>
                <p className="card-subtitle">Click any Porutham for its explanation. The 5 Essential Poruthams (Dina, Gana, Yoni, Rashi, Rajju) are explicitly badged.</p>
              </div>
            </div>
            <div className="grid-5">
              {res.dashakoota.map((d: any) => {
                const isOpen = openPorutham === d.name;
                return (
                  <button
                    key={d.name}
                    type="button"
                    aria-expanded={isOpen}
                    onClick={() => setOpenPorutham(isOpen ? null : d.name)}
                    className="stat-tile"
                    style={{
                      textAlign: "left",
                      color: "inherit",
                      fontFamily: "inherit",
                      cursor: "pointer",
                      borderColor: d.match ? "var(--emerald)" : "var(--gold)",
                    }}
                  >
                    <div style={{ fontWeight: 700, fontSize: "0.82rem", color: "var(--primary)" }}>{d.name}</div>
                    <div style={{ display: "flex", gap: 4, flexWrap: "wrap", margin: "4px 0" }}>
                      <span className={`badge ${d.match ? "badge-emerald" : "badge-gold"}`}>{d.match ? "Supportive" : "Review"}</span>
                      {d.essential && <span className="badge badge-primary">Essential</span>}
                    </div>
                    <div style={{ fontSize: "0.76rem", color: "var(--text-muted)" }}>{d.detail}</div>
                    {isOpen && d.explanation && (
                      <div style={{ marginTop: 6, paddingTop: 6, borderTop: "1px solid var(--glass-border-outer)", fontSize: "0.76rem", color: "var(--text-primary)", lineHeight: 1.45 }}>
                        {d.explanation}
                      </div>
                    )}
                  </button>
                );
              })}
            </div>
          </section>
        </>
      )}

      {/* ==================== VIEW B: SYNASTRY OVERLAY ==================== */}
      {res && !isMilan && (
        <>
          <div className="grid-3">
            <div className="card card-tight insight-accent-sage">
              <div className="stat-label" style={{ color: "var(--emerald)" }}>Core Alignment &amp; Strengths</div>
              <div style={{ fontSize: "0.88rem", marginTop: 6, lineHeight: 1.56 }}>{res.summary_cards.click}</div>
            </div>
            <div className="card card-tight insight-accent-amber">
              <div className="stat-label" style={{ color: "var(--amber)" }}>Friction Points &amp; Risk Dynamics</div>
              <div style={{ fontSize: "0.88rem", marginTop: 6, lineHeight: 1.56 }}>{res.summary_cards.patience}</div>
            </div>
            <div className="card card-tight" style={{ borderLeft: "3px solid var(--gold)" }}>
              <div className="stat-label" style={{ color: "var(--gold)" }}>Practical Alignment Strategy</div>
              <div style={{ fontSize: "0.88rem", marginTop: 6, lineHeight: 1.56 }}>{res.summary_cards.thrive}</div>
            </div>
          </div>

          <div className="bento-hero">
            <div className="card">
              <h2 className="card-title" style={{ marginBottom: 8 }}>Dual-Ring Synastry Orrery ({lensTitle(res.mode)})</h2>
              <SynastryOrrery data={res} />
            </div>

            <div className="card">
              <h2 className="card-title" style={{ marginBottom: 6 }}>6 Relationship Dimensions</h2>
              <p className="card-subtitle" style={{ marginBottom: 14 }}>Click any dimension bar to inspect the exact positive and friction drivers behind its index.</p>
              <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                {(res.relationship_dimensions || []).map((dim: any) => {
                  const isOpen = openDim === dim.id;
                  return (
                    <div key={dim.id}>
                      <button
                        type="button"
                        aria-expanded={isOpen}
                        onClick={() => setOpenDim(isOpen ? null : dim.id)}
                        style={{ width: "100%", border: "none", background: "transparent", padding: 0, textAlign: "left", color: "inherit", font: "inherit", cursor: "pointer" }}
                      >
                        <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.86rem", fontWeight: 600 }}>
                          <span>{dim.label}</span>
                          <span className="num" style={{ color: dim.score >= 72 ? "var(--emerald)" : dim.score >= 56 ? "var(--gold)" : "var(--accent-sky)" }}>
                            {dim.score} {isOpen ? "▴" : "▾"}
                          </span>
                        </div>
                        <div className="bar-track" style={{ margin: "4px 0" }}>
                          <div
                            className="bar-fill"
                            style={{
                              width: `${dim.score}%`,
                              background: dim.score >= 72 ? "var(--emerald)" : dim.score >= 56 ? "var(--gold-bright)" : "var(--accent-sky)",
                            }}
                          />
                        </div>
                        <div style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{dim.note}</div>
                      </button>
                      {isOpen && dim.drivers?.length > 0 && (
                        <div style={{ marginTop: 6, padding: "8px 10px", borderRadius: 10, background: "var(--glass-bg-soft)", border: "1px solid var(--glass-border-outer)", display: "flex", flexDirection: "column", gap: 4 }}>
                          {dim.drivers.map((drv: any, idx: number) => (
                            <div key={idx} style={{ display: "flex", justifyContent: "space-between", fontSize: "0.78rem", gap: 8 }}>
                              <span style={{ color: "var(--text-muted)" }}>{drv.label}</span>
                              <span className="num" style={{ fontWeight: 700, color: drv.polarity === "positive" ? "var(--emerald)" : drv.polarity === "challenge" ? "var(--amber)" : "var(--text-faint)" }}>
                                {drv.impact}
                              </span>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Inter-Chart Planetary Yogas & Mutual Amplification */}
          {res.interchart_yogas?.length > 0 && (
            <section className="card">
              <div className="card-header">
                <div>
                  <h2 className="card-title"><Layers size={17} style={{ color: "var(--gold)" }} aria-hidden="true" /> Inter-Chart Planetary Yogas &amp; Pressure Patterns</h2>
                  <p className="card-subtitle">Deterministic cross-chart combinations showing positive amplification, mixed catalysts, and high-friction patterns</p>
                </div>
              </div>
              <div className="grid-2" style={{ gap: 10 }}>
                {res.interchart_yogas.map((y: any, idx: number) => (
                  <article key={`${y.name}-${idx}`} className="stat-tile" style={{ borderLeft: `3px solid ${y.polarity === "Positive" ? "var(--emerald)" : y.polarity === "Mixed" ? "var(--gold)" : "var(--amber)"}` }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                      <strong style={{ fontSize: "0.92rem", color: "var(--primary)" }}>{y.name}</strong>
                      <span className={`badge ${yogaBadge(y.polarity)}`}>{y.polarity}</span>
                    </div>
                    <div style={{ fontSize: "0.79rem", color: "var(--gold)", marginTop: 4 }}>{y.trigger}</div>
                    <div style={{ fontSize: "0.84rem", color: "var(--text-primary)", marginTop: 5, lineHeight: 1.5 }}>{y.impact}</div>
                    {y.mitigation && (
                      <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", marginTop: 5 }}><strong>Mitigation:</strong> {y.mitigation}</div>
                    )}
                  </article>
                ))}
              </div>
            </section>
          )}

          {/* Mutual Life-Domain Impact Matrix */}
          {res.mutual_impact?.length > 0 && (
            <section className="card">
              <div className="card-header">
                <div>
                  <h2 className="card-title"><Compass size={17} style={{ color: "var(--accent-sky)" }} aria-hidden="true" /> Mutual Impact Across Life Domains ({lensTitle(res.mode)})</h2>
                  <p className="card-subtitle">How Person A impacts Person B and vice versa — balancing genuine tailwinds with concrete watch-outs</p>
                </div>
              </div>
              <div className="grid-2" style={{ gap: 12 }}>
                {res.mutual_impact.map((m: any) => (
                  <article key={m.id} className="stat-tile" style={{ display: "flex", flexDirection: "column", gap: 7 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                      <strong style={{ fontSize: "0.94rem", color: "var(--primary)" }}>{m.domain}</strong>
                      <span className={`badge ${m.net_dynamic === "Strong Tailwind" ? "badge-emerald" : m.net_dynamic === "Balanced with Trade-offs" ? "badge-gold" : "badge-primary"}`}>
                        {m.net_dynamic}
                      </span>
                    </div>
                    <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", lineHeight: 1.5 }}>
                      <strong style={{ color: "var(--primary)" }}>{res.labels.a} → {res.labels.b}:</strong> {m.a_to_b}
                    </div>
                    <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", lineHeight: 1.5 }}>
                      <strong style={{ color: "var(--primary)" }}>{res.labels.b} → {res.labels.a}:</strong> {m.b_to_a}
                    </div>
                    <div style={{ display: "flex", flexDirection: "column", gap: 4, paddingTop: 6, borderTop: "1px solid var(--glass-border-outer)", fontSize: "0.8rem" }}>
                      <div style={{ color: "var(--emerald)" }}><strong>Positive:</strong> {m.positive}</div>
                      <div style={{ color: "var(--amber)" }}><strong>Watch-Out:</strong> {m.watch_out}</div>
                    </div>
                  </article>
                ))}
              </div>
            </section>
          )}

          {/* Bidirectional House Overlays */}
          {res.house_overlays && (res.house_overlays.b_in_a?.length > 0 || res.house_overlays.a_in_b?.length > 0) && (
            <section className="card">
              <div className="card-header" style={{ flexWrap: "wrap", gap: 8 }}>
                <div>
                  <h2 className="card-title"><ArrowLeftRight size={17} aria-hidden="true" /> House Overlays — Mutual Life-Domain Activation</h2>
                  <p className="card-subtitle">Bespoke planet × house interpretations reflecting each graha’s classical nature</p>
                </div>
                <div className="seg" role="group" aria-label="House overlay direction">
                  <button type="button" className={overlayDir === "b_in_a" ? "active" : ""} onClick={() => setOverlayDir("b_in_a")}>
                    {res.labels.b} in {res.labels.a}’s chart
                  </button>
                  <button type="button" className={overlayDir === "a_in_b" ? "active" : ""} onClick={() => setOverlayDir("a_in_b")}>
                    {res.labels.a} in {res.labels.b}’s chart
                  </button>
                </div>
              </div>
              <div className="grid-3" style={{ gap: 10 }}>
                {(res.house_overlays[overlayDir] || []).map((ov: any) => (
                  <div key={ov.planet} className="stat-tile">
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
                      <strong style={{ color: PLANET_COLOR[ov.planet] }}>{ov.planet} ({ov.sign})</strong>
                      <div style={{ display: "flex", gap: 4 }}>
                        <span className={`badge ${ov.polarity === "Supportive" ? "badge-emerald" : ov.polarity === "Mixed" ? "badge-gold" : "badge-primary"}`}>
                          {ov.polarity || "Mixed"}
                        </span>
                        <span className="badge badge-muted num">H{ov.house}</span>
                      </div>
                    </div>
                    <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", marginTop: 5, lineHeight: 1.5 }}>{ov.meaning}</div>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Inter-Chart Aspect Table with Degree/Tajika vs Vedic Graha Drishti Toggle */}
          <section className="card">
            <div className="card-header" style={{ flexWrap: "wrap", gap: 8 }}>
              <div>
                <h2 className="card-title">Inter-Chart Planetary Aspects</h2>
                <p className="card-subtitle">
                  {aspectSystem === "degree"
                    ? "Degree / Tajika geometric aspects (0°, 60°, 90°, 120°, 180°) — tighter orbs (closer to 0.00°) register more sharply."
                    : "Classical sign-based Vedic Graha Drishti (Yuti, 7th + Mars 4/8, Jupiter 5/9, Saturn 3/10) across both charts."}
                </p>
              </div>
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                <div className="seg" role="group" aria-label="Aspect calculation system">
                  <button type="button" className={aspectSystem === "degree" ? "active" : ""} onClick={() => setAspectSystem("degree")}>
                    Degree / Tajika
                  </button>
                  <button type="button" className={aspectSystem === "vedic_drishti" ? "active" : ""} onClick={() => setAspectSystem("vedic_drishti")}>
                    Vedic Graha Drishti
                  </button>
                </div>
                <div className="seg" role="group" aria-label="Filter aspects">
                  <button type="button" className={aspectFilter === "all" ? "active" : ""} onClick={() => setAspectFilter("all")}>All ({displayedAspects.length})</button>
                  <button type="button" className={aspectFilter === "harmony" ? "active" : ""} onClick={() => setAspectFilter("harmony")}>Supportive</button>
                  <button type="button" className={aspectFilter === "tension" ? "active" : ""} onClick={() => setAspectFilter("tension")}>Friction</button>
                </div>
              </div>
            </div>
            <div className="table-wrap">
              <table className="data">
                <thead>
                  <tr><th>{res.labels.a}</th><th>Aspect</th><th>{res.labels.b}</th><th>Orb</th><th>Relational Impact &amp; Dynamic</th></tr>
                </thead>
                <tbody>
                  {filteredAspects.map((a: any, i: number) => (
                    <tr key={i}>
                      <td style={{ fontWeight: 700, color: PLANET_COLOR[a.planet_a] }}>{a.planet_a}</td>
                      <td>
                        <span className={`badge ${a.nature === "harmony" ? "badge-emerald" : "badge-gold"}`}>{a.aspect}</span>
                      </td>
                      <td style={{ fontWeight: 700, color: PLANET_COLOR[a.planet_b] }}>{a.planet_b}</td>
                      <td className="num">{a.orb_str || `${Number(a.orb).toFixed(2)}°`}</td>
                      <td style={{ fontSize: "0.84rem", color: "var(--text-muted)" }}>{a.meaning}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          {/* Tara-Bala Cross-Check + Composite Midpoint Snapshot */}
          {(res.tara_bala || res.composite_midpoints?.length > 0) && (
            <div className="grid-2">
              {res.tara_bala && (
                <section className="card">
                  <h2 className="card-title" style={{ marginBottom: 10 }}>Bidirectional Nakshatra Tara-Bala</h2>
                  <div className="grid-2" style={{ gap: 10 }}>
                    <div className="stat-tile">
                      <div className="stat-label">{res.labels.a} → {res.labels.b}</div>
                      <strong style={{ fontSize: "0.96rem", color: "var(--primary)" }}>#{res.tara_bala.a_to_b.count} {res.tara_bala.a_to_b.name}</strong>
                      <div style={{ marginTop: 4 }}>
                        <span className={`badge ${res.tara_bala.a_to_b.supportive ? "badge-emerald" : "badge-gold"}`}>{res.tara_bala.a_to_b.tone}</span>
                      </div>
                    </div>
                    <div className="stat-tile">
                      <div className="stat-label">{res.labels.b} → {res.labels.a}</div>
                      <strong style={{ fontSize: "0.96rem", color: "var(--primary)" }}>#{res.tara_bala.b_to_a.count} {res.tara_bala.b_to_a.name}</strong>
                      <div style={{ marginTop: 4 }}>
                        <span className={`badge ${res.tara_bala.b_to_a.supportive ? "badge-emerald" : "badge-gold"}`}>{res.tara_bala.b_to_a.tone}</span>
                      </div>
                    </div>
                  </div>
                </section>
              )}

              {res.composite_midpoints?.length > 0 && (
                <section className="card">
                  <h2 className="card-title" style={{ marginBottom: 10 }}>Composite (Midpoint) Snapshot</h2>
                  <div className="grid-4" style={{ gap: 8 }}>
                    {res.composite_midpoints.map((m: any) => (
                      <div key={m.planet} className="stat-tile" style={{ padding: "8px 10px" }}>
                        <div style={{ fontWeight: 700, fontSize: "0.8rem", color: PLANET_COLOR[m.planet] }}>{m.planet}</div>
                        <div className="num" style={{ fontSize: "0.8rem", color: "var(--primary)" }}>{m.sign} {m.degree}</div>
                      </div>
                    ))}
                  </div>
                </section>
              )}
            </div>
          )}

          {/* Chart-Driven Key Alignment Conversations */}
          {res.conversation_starters?.length > 0 && (
            <section className="card">
              <h2 className="card-title" style={{ marginBottom: 10 }}>
                <MessageCircle size={17} style={{ color: "var(--gold)" }} aria-hidden="true" /> Key Alignment Conversations ({lensTitle(res.mode)})
              </h2>
              <ol style={{ margin: 0, paddingLeft: 20, display: "flex", flexDirection: "column", gap: 9, fontSize: "0.9rem", lineHeight: 1.55 }}>
                {res.conversation_starters.map((item: any, i: number) => {
                  const q = typeof item === "string" ? item : item.question;
                  const src = typeof item === "string" ? null : item.source;
                  return (
                    <li key={i}>
                      <span>{q}</span>{" "}
                      {src && <span className="badge badge-muted" style={{ marginLeft: 4 }}>From {src}</span>}
                    </li>
                  );
                })}
              </ol>
            </section>
          )}
        </>
      )}

      {res && (
        <div className="banner banner-info" style={{ fontSize: "0.8rem" }}>
          <strong>Traditional Perspective vs. Science:</strong> {res.disclaimer} Cultural astrology compatibility tools support self-reflection and structured dialogue — never scientific prediction of relationship outcomes.
        </div>
      )}
    </div>
  );
};
