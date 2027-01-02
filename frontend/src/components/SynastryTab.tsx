import React, { useState } from "react";
import {
  ArrowLeftRight,
  Briefcase,
  ChevronDown,
  ChevronUp,
  Clock,
  FileText,
  Heart,
  MessageCircle,
  ShieldCheck,
  SlidersHorizontal,
  Sparkles,
  Users,
} from "lucide-react";
import { API_BASE, type BirthInput, PLANET_ABBR, PLANET_COLOR, SIGN_ABBR, type SavedProfile } from "../types";
import { ExplainTerm } from "./ExplainTerm";
import { GlassDatePicker, GlassTimePicker } from "./GlassPickers";
import { type GeoLocationResult, LocationAutocomplete } from "./LocationAutocomplete";

interface Props {
  birth: BirthInput;
  savedProfiles: SavedProfile[];
  initialView?: "milan" | "synastry";
  onSwitchView?: (view: "milan" | "synastry") => void;
  partnerB: BirthInput;
  onPartnerBChange: (b: BirthInput, mode: "romance" | "business" | "friendship") => void;
  result: any;
  onResultChange: (data: any) => void;
  onExportPdf?: (moduleId: string) => void;
}

function polar(cx: number, cy: number, r: number, lonDeg: number): [number, number] {
  const rad = ((lonDeg - 90) * Math.PI) / 180;
  return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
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
      <text x="48" y="61" textAnchor="middle" fontSize="10" fontWeight="600" fill="var(--text-faint)" className="num">
        of {max}
      </text>
    </svg>
  );
};

const SynastryOrrery: React.FC<{ data: any }> = ({ data }) => {
  const ov = data.overlay_planets;
  const cx = 220;
  const cy = 220;
  const rOuter = 200;
  const rSign = 176;
  const rB = 152;
  const rA = 112;
  const off = -(ov.asc_a || 0) * 30;

  return (
    <div style={{ aspectRatio: "1/1", maxWidth: 420, width: "100%", margin: "0 auto", padding: 8 }}>
      <svg viewBox="0 0 440 440" width="100%" height="100%">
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
                fill="var(--glass-bg-soft)"
                stroke="var(--glass-border-outer)"
                strokeWidth="0.8"
              />
              <text x={lx} y={ly} textAnchor="middle" dominantBaseline="middle" fontSize="9.5" fontWeight="700" fill="var(--primary)">{s}</text>
            </g>
          );
        })}

        <circle cx={cx} cy={cy} r={rB} fill="none" stroke="var(--gold)" strokeDasharray="3 3" strokeOpacity="0.55" />
        <circle cx={cx} cy={cy} r={rA} fill="none" stroke="var(--primary)" strokeOpacity="0.45" />

        {data.synastry_aspects.slice(0, 14).map((asp: any, i: number) => {
          const [ax, ay] = polar(cx, cy, rA, asp.lon_a + off);
          const [bx, by] = polar(cx, cy, rB, asp.lon_b + off);
          return (
            <line
              key={i}
              x1={ax} y1={ay} x2={bx} y2={by}
              stroke={asp.nature === "harmony" ? "var(--emerald)" : "var(--amber)"}
              strokeWidth={asp.orb <= 2 ? 1.9 : 1.05}
              strokeOpacity={asp.orb <= 2 ? 0.85 : 0.45}
            >
              <title>{`A ${asp.planet_a} ${asp.aspect} B ${asp.planet_b} (orb ${asp.orb}°) — ${asp.meaning || ""}`}</title>
            </line>
          );
        })}

        {Object.entries(ov.a).map(([p, d]: [string, any]) => {
          const [x, y] = polar(cx, cy, rA, d.lon + off);
          return (
            <g key={`a-${p}`}>
              <circle cx={x} cy={y} r={9} fill={PLANET_COLOR[p]} stroke="#fff" strokeWidth="1.2">
                <title>{`${data.labels.a} · ${p} in ${d.sign}`}</title>
              </circle>
              <text x={x} y={y + 0.5} textAnchor="middle" dominantBaseline="middle" fontSize="6.5" fontWeight="800" fill="#fff">{PLANET_ABBR[p]}</text>
            </g>
          );
        })}

        {Object.entries(ov.b).map(([p, d]: [string, any]) => {
          const [x, y] = polar(cx, cy, rB, d.lon + off);
          return (
            <g key={`b-${p}`}>
              <circle cx={x} cy={y} r={9} fill="var(--glass-menu-bg)" stroke={PLANET_COLOR[p]} strokeWidth="2.1">
                <title>{`${data.labels.b} · ${p} in ${d.sign}`}</title>
              </circle>
              <text x={x} y={y + 0.5} textAnchor="middle" dominantBaseline="middle" fontSize="6.3" fontWeight="800" fill={PLANET_COLOR[p]}>{PLANET_ABBR[p]}</text>
            </g>
          );
        })}

        <circle cx={cx} cy={cy} r={44} fill="var(--glass-menu-bg)" stroke="var(--gold)" strokeWidth="1.2" />
        <text x={cx} y={cy - 6} textAnchor="middle" fontSize="16" fontWeight="800" fill="var(--primary)" className="num">{data.aspect_counts.harmony}:{data.aspect_counts.tension}</text>
        <text x={cx} y={cy + 12} textAnchor="middle" fontSize="7.4" fontWeight="700" fill="var(--text-muted)">FLOW : EDGE</text>
      </svg>
      <div style={{ display: "flex", justifyContent: "center", gap: 12, flexWrap: "wrap", fontSize: "0.78rem", color: "var(--text-muted)" }}>
        <span>● Solid = {data.labels.a}</span>
        <span>○ Ring = {data.labels.b}</span>
        <span style={{ color: "var(--emerald)" }}>— Harmony ({data.aspect_counts.harmony})</span>
        <span style={{ color: "var(--amber)" }}>— Growth Edge ({data.aspect_counts.tension})</span>
      </div>
    </div>
  );
};

export const SynastryTab: React.FC<Props> = ({
  birth,
  savedProfiles,
  initialView = "milan",
  onSwitchView,
  partnerB,
  onPartnerBChange,
  result: res,
  onResultChange,
  onExportPdf,
}) => {
  const [mode, setMode] = useState<"romance" | "business" | "friendship">("romance");
  const [tzHintB, setTzHintB] = useState("");
  const [showManualCoords, setShowManualCoords] = useState(false);
  const [openKoota, setOpenKoota] = useState<string | null>("Nadi");
  const [overlayDir, setOverlayDir] = useState<"b_in_a" | "a_in_b">("b_in_a");
  const [aspectFilter, setAspectFilter] = useState<"all" | "harmony" | "tension">("all");
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  const isMilan = initialView === "milan";
  const pbDate = `${String(partnerB.year).padStart(4, "0")}-${String(partnerB.month).padStart(2, "0")}-${String(partnerB.day).padStart(2, "0")}`;

  const updatePartnerB = (next: BirthInput, nextMode = mode) => {
    onPartnerBChange(next, nextMode);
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

  const compare = async (overrideMode?: "romance" | "business" | "friendship") => {
    const activeMode = overrideMode || mode;
    setLoading(true);
    setErr(null);
    onPartnerBChange(partnerB, activeMode);
    try {
      const r = await fetch(`${API_BASE}/api/synastry`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ partner_a: birth, partner_b: partnerB, mode: activeMode }),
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

  const kootaBadge = (status: string) => {
    if (status === "Strong" || status === "Cancelled") return "badge-emerald";
    if (status === "Moderate") return "badge-gold";
    return "badge-primary";
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Shared Partner B Input Header + Clear View Switcher */}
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
                ? `Traditional Vedic matching for ${birth.name} & ${partnerB.name}: 36-point Ashtakoota, Manglik/Bhanga, Papa Samyam, 10 Poruthams & Jaimini mirror.`
                : `Modern chart-to-chart dynamics for ${birth.name} & ${partnerB.name}: Dual-ring Orrery, 6 relationship dimensions, house overlays & aspect meanings.`}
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
              <button type="button" className="btn btn-sm" onClick={() => { onPartnerBChange(partnerB, mode); onExportPdf("synastry"); }}>
                <FileText size={13} aria-hidden="true" /> Section PDF
              </button>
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
            {!isMilan && (
              <div className="seg" role="group" aria-label="Synastry mode">
                <button type="button" className={mode === "romance" ? "active" : ""} onClick={() => { setMode("romance"); if (res) compare("romance"); }}>
                  <Heart size={12} style={{ verticalAlign: "-2px", marginRight: 4 }} />Romance
                </button>
                <button type="button" className={mode === "business" ? "active" : ""} onClick={() => { setMode("business"); if (res) compare("business"); }}>
                  <Briefcase size={12} style={{ verticalAlign: "-2px", marginRight: 4 }} />Co-Founder
                </button>
                <button type="button" className={mode === "friendship" ? "active" : ""} onClick={() => { setMode("friendship"); if (res) compare("friendship"); }}>
                  <Users size={12} style={{ verticalAlign: "-2px", marginRight: 4 }} />Friendship
                </button>
              </div>
            )}
          </div>
          <button type="button" className="btn btn-primary" onClick={() => compare()} disabled={loading}>
            {loading ? "Calculating…" : isMilan ? "Run Kundali Milan" : "Run Synastry Overlay"}
          </button>
        </div>

        {showManualCoords && (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: 10, marginTop: 12, padding: 12, borderRadius: 12, background: "var(--glass-bg-soft)", border: "1px solid var(--glass-border-outer)" }}>
            <div className="field"><label>Latitude (°N)</label><input className="input num" type="number" step="0.0001" value={partnerB.lat} onChange={(e) => updatePartnerB({ ...partnerB, lat: Number(e.target.value), tz_name: undefined })} /></div>
            <div className="field"><label>Longitude (°E)</label><input className="input num" type="number" step="0.0001" value={partnerB.lon} onChange={(e) => updatePartnerB({ ...partnerB, lon: Number(e.target.value), tz_name: undefined })} /></div>
            <div className="field"><label>Timezone Override</label><input className="input num" value={partnerB.tz_name || ""} placeholder="Auto-detect" onChange={(e) => updatePartnerB({ ...partnerB, tz_name: e.target.value || undefined })} /></div>
          </div>
        )}

        {err && <div className="banner banner-warn" role="alert" style={{ marginTop: 12, marginBottom: 0 }}>{err}</div>}
      </div>

      {/* Empty State Explaining the Difference */}
      {!res && (
        <div className="grid-2">
          <div className="card insight-accent-sage">
            <h2 className="card-title">What’s in Kundali Milan</h2>
            <p className="insight-prose" style={{ fontSize: "0.9rem" }}>
              Traditional marriage &amp; family matching: all <strong>8 Ashtakoota Kootas</strong> (with personalized meaning + Bhanga cancellations + habit tips), <strong>Manglik from Lagna, Moon &amp; Venus</strong>, <strong>Papa Samyam</strong> intensity balance, South Indian <strong>10 Poruthams</strong>, <strong>Jaimini Darakaraka &amp; Upapada Lagna</strong>, and active Dasha readiness.
            </p>
          </div>
          <div className="card" style={{ borderLeft: "3px solid var(--accent-sky)" }}>
            <h2 className="card-title">What’s in Synastry Overlay</h2>
            <p className="insight-prose" style={{ fontSize: "0.9rem" }}>
              Modern relationship dynamics for <strong>Romance, Co-Founders, or Friends</strong>: an interactive <strong>Dual-Ring Orrery</strong>, <strong>6 practical relationship dimensions</strong>, exact <strong>House Overlays</strong> (where Person B lands inside Person A’s life areas), every inter-chart aspect explained plainly, and 5 real-life conversation starters.
            </p>
          </div>
        </div>
      )}

      {/* ==================== VIEW A: KUNDALI MILAN ==================== */}
      {res && isMilan && (
        <>
          {/* Hero 36-Point Ashtakoota Scorecard */}
          <div className="card" style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 18 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 18, flexWrap: "wrap" }}>
              <ScoreRing score={res.total_score} max={36} label="Ashtakoota score" />
              <div>
                <div style={{ fontSize: "0.78rem", fontWeight: 700, color: "var(--gold)" }}>Traditional 36-Point Ashtakoota Guna Milan</div>
                <h2 style={{ fontSize: "1.45rem", color: "var(--primary)", margin: "2px 0 4px" }}>{res.verdict}</h2>
                <div className="meta-row">
                  <span>{res.labels.a} × {res.labels.b}</span>
                  <span className="meta-sep">·</span>
                  <span className="num">Dashakoota: {res.poruthams_matched}/10 Poruthams</span>
                  <span className="meta-sep">·</span>
                  <span className="num">Intensity diff: {res.dosha_summary?.papa_samyam_diff ?? "—"}</span>
                </div>
              </div>
            </div>
            {onSwitchView && (
              <button type="button" className="btn btn-sm" onClick={() => onSwitchView("synastry")}>
                Open Synastry Overlay &amp; House Map →
              </button>
            )}
          </div>

          {/* Interactive 8 Koota Deep Cards */}
          <section className="card">
            <div className="card-header">
              <div>
                <h2 className="card-title"><Sparkles size={17} style={{ color: "var(--gold)" }} aria-hidden="true" /> Every Koota Explained (Ashtakoota · 8 Factors)</h2>
                <p className="card-subtitle">Click any Koota to read what it means, how your pair scored, classical exceptions (Bhanga), and a practical habit tip</p>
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
                        <div><strong>What it measures:</strong> {k.plain_meaning || k.note}</div>
                        <div><strong>Your pair:</strong> {k.interpretation || k.note}</div>
                        {k.action_tip && (
                          <div style={{ color: "var(--emerald)" }}><strong>Practical tip:</strong> {k.action_tip}</div>
                        )}
                      </div>
                    )}
                  </article>
                );
              })}
            </div>
          </section>

          {/* Deep Dosha, Manglik (Lagna/Moon/Venus), Bhanga & Papa Samyam Audit */}
          {res.dosha_summary && (
            <section className="card">
              <div className="card-header">
                <div>
                  <h2 className="card-title"><ShieldCheck size={17} style={{ color: "var(--emerald)" }} aria-hidden="true" /> Complete Dosha, Cancellation &amp; Intensity Audit</h2>
                  <p className="card-subtitle">Checks Manglik from Lagna, Moon &amp; Venus separately, Nadi/Bhakoot exceptions, Rajju, Vedha &amp; Papa Samyam balance</p>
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
                            <td><strong>Papa Samyam</strong></td>
                            <td className="num"><strong>{res.dosha_summary.manglik_refs_a.papa_samyam}</strong></td>
                            <td className="num"><strong>{res.dosha_summary.manglik_refs_b.papa_samyam}</strong></td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  )}
                  {res.dosha_summary.papa_samyam_note && (
                    <div style={{ fontSize: "0.79rem", color: "var(--text-muted)", marginTop: 6 }}>{res.dosha_summary.papa_samyam_note}</div>
                  )}
                </div>

                <div style={{ display: "flex", flexDirection: "column", gap: 9 }}>
                  <div className="stat-tile">
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <strong>Nadi Check</strong>
                      <span className={`badge ${!res.dosha_summary.nadi_dosha || res.dosha_summary.nadi_cancellation ? "badge-emerald" : "badge-gold"}`}>
                        {!res.dosha_summary.nadi_dosha ? "Clear" : res.dosha_summary.nadi_cancellation ? "Mitigated" : "Review"}
                      </span>
                    </div>
                    <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", marginTop: 4 }}>
                      {res.dosha_summary.nadi_cancellation || (res.dosha_summary.nadi_dosha ? "Same Nadi — review classical exceptions & D9; cultural symbolism only, not a medical verdict." : "Different Nadis — classically favored.")}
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
                      {res.dosha_summary.bhakoot_cancellation || (res.dosha_summary.bhakoot_dosha ? "Contrasting Moon-sign axis — discuss routines, savings, and family styles early." : "Supportive Moon-sign axis.")}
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

          {/* Jaimini Mirror + D9 + Dasha Timing Readiness */}
          <div className="grid-2">
            <section className="card">
              <h2 className="card-title" style={{ marginBottom: 10 }}>
                <ExplainTerm term="Navamsa" label="Jaimini & D9 Marriage Mirror" />
              </h2>
              {res.d9_check?.available ? (
                <div style={{ display: "flex", flexDirection: "column", gap: 8, fontSize: "0.85rem" }}>
                  <div className="stat-tile">
                    <strong>D9 Navamsa:</strong> {res.d9_check.d9_asc_pair} · Venus {res.d9_check.venus_a} × {res.d9_check.venus_b}
                    <div style={{ color: "var(--text-muted)", marginTop: 3 }}>7th Lords: {res.d9_check.seventh_lords} · Venus–Mars element harmony: {res.d9_check.venus_mars_harmony ? "Yes ✓" : "Complementary growth"}</div>
                  </div>
                  {res.jaimini_mirror?.available && (
                    <div className="stat-tile">
                      <strong>{res.jaimini_mirror.ul_axis_note}</strong>
                      {res.jaimini_mirror.notes.map((n: string, i: number) => (
                        <div key={i} style={{ color: "var(--text-muted)", marginTop: 4 }}>{n}</div>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                <div style={{ fontSize: "0.85rem", color: "var(--text-muted)" }}>
                  Add exact birth times for both people to unlock D9 Navamsa, Darakaraka (DK), and Upapada Lagna (UL) comparison.
                </div>
              )}
            </section>

            <section className="card">
              <h2 className="card-title" style={{ marginBottom: 10 }}>
                <Clock size={16} aria-hidden="true" /> Active Dasha &amp; Timing Sync
              </h2>
              {res.dasha_sync?.available ? (
                <div style={{ display: "flex", flexDirection: "column", gap: 8, fontSize: "0.85rem" }}>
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
                  <div style={{ color: "var(--text-muted)", lineHeight: 1.55 }}>{res.dasha_sync.sync_note}</div>
                </div>
              ) : (
                <div style={{ fontSize: "0.85rem", color: "var(--text-muted)" }}>
                  Exact birth times for both charts unlock side-by-side Vimshottari life-season comparison.
                </div>
              )}
            </section>
          </div>

          {/* South Indian Dashakoota (10 Poruthams) */}
          <section className="card">
            <h2 className="card-title" style={{ marginBottom: 10 }}>South Indian Dashakoota ({res.poruthams_matched}/10 Poruthams)</h2>
            <div className="grid-5">
              {res.dashakoota.map((d: any) => (
                <div key={d.name} className="stat-tile" style={{ borderColor: d.match ? "var(--emerald)" : "var(--gold)" }}>
                  <div style={{ fontWeight: 700, fontSize: "0.8rem" }}>{d.name}</div>
                  <span className={`badge ${d.match ? "badge-emerald" : "badge-gold"}`} style={{ margin: "4px 0" }}>
                    {d.match ? "Supportive" : "Review"}
                  </span>
                  <div style={{ fontSize: "0.76rem", color: "var(--text-muted)" }}>{d.detail}</div>
                </div>
              ))}
            </div>
          </section>
        </>
      )}

      {/* ==================== VIEW B: SYNASTRY OVERLAY ==================== */}
      {res && !isMilan && (
        <>
          <div className="grid-3">
            <div className="card card-tight insight-accent-sage">
              <div className="stat-label" style={{ color: "var(--emerald)" }}>Where You Click</div>
              <div style={{ fontSize: "0.88rem", marginTop: 6, lineHeight: 1.55 }}>{res.summary_cards.click}</div>
            </div>
            <div className="card card-tight insight-accent-amber">
              <div className="stat-label" style={{ color: "var(--amber)" }}>Where You’ll Need Patience</div>
              <div style={{ fontSize: "0.88rem", marginTop: 6, lineHeight: 1.55 }}>{res.summary_cards.patience}</div>
            </div>
            <div className="card card-tight" style={{ borderLeft: "3px solid var(--gold)" }}>
              <div className="stat-label" style={{ color: "var(--gold)" }}>How to Make It Thrive</div>
              <div style={{ fontSize: "0.88rem", marginTop: 6, lineHeight: 1.55 }}>{res.summary_cards.thrive}</div>
            </div>
          </div>

          <div className="bento-hero">
            <div className="card">
              <h2 className="card-title" style={{ marginBottom: 8 }}>Dual-Ring Synastry Orrery ({res.mode})</h2>
              <SynastryOrrery data={res} />
            </div>

            <div className="card">
              <h2 className="card-title" style={{ marginBottom: 6 }}>6 Relationship Dimensions</h2>
              <p className="card-subtitle" style={{ marginBottom: 14 }}>Ease indices combining planetary aspects, lunar rhythm &amp; D9 depth — not pass/fail grades.</p>
              <div style={{ display: "flex", flexDirection: "column", gap: 11 }}>
                {(res.relationship_dimensions || []).map((dim: any) => (
                  <div key={dim.id}>
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.86rem", fontWeight: 600 }}>
                      <span>{dim.label}</span>
                      <span className="num" style={{ color: dim.score >= 72 ? "var(--emerald)" : dim.score >= 56 ? "var(--gold)" : "var(--accent-sky)" }}>
                        {dim.score}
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
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* House Overlays: Where Each Person's Planets Land in the Other's Houses */}
          {res.house_overlays && (res.house_overlays.b_in_a?.length > 0 || res.house_overlays.a_in_b?.length > 0) && (
            <section className="card">
              <div className="card-header" style={{ flexWrap: "wrap", gap: 8 }}>
                <div>
                  <h2 className="card-title"><ArrowLeftRight size={17} aria-hidden="true" /> House Overlays — Which Life Areas You Activate</h2>
                  <p className="card-subtitle">Shows where one person’s planets land inside the other person’s birth houses</p>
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
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <strong style={{ color: PLANET_COLOR[ov.planet] }}>{ov.planet} ({ov.sign})</strong>
                      <span className="badge badge-muted num">House {ov.house}</span>
                    </div>
                    <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", marginTop: 5, lineHeight: 1.5 }}>{ov.meaning}</div>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Filterable Inter-Chart Aspects Table */}
          <section className="card">
            <div className="card-header" style={{ flexWrap: "wrap", gap: 8 }}>
              <div>
                <h2 className="card-title">Every Inter-Chart Planetary Aspect</h2>
                <p className="card-subtitle">Tighter orbs (closer to 0°) are felt more vividly day to day</p>
              </div>
              <div className="seg" role="group" aria-label="Filter aspects">
                <button type="button" className={aspectFilter === "all" ? "active" : ""} onClick={() => setAspectFilter("all")}>All ({res.synastry_aspects.length})</button>
                <button type="button" className={aspectFilter === "harmony" ? "active" : ""} onClick={() => setAspectFilter("harmony")}>Harmony ({res.aspect_counts.harmony})</button>
                <button type="button" className={aspectFilter === "tension" ? "active" : ""} onClick={() => setAspectFilter("tension")}>Growth Edge ({res.aspect_counts.tension})</button>
              </div>
            </div>
            <div className="table-wrap">
              <table className="data">
                <thead>
                  <tr><th>{res.labels.a}</th><th>Aspect</th><th>{res.labels.b}</th><th>Orb</th><th>What It Feels Like</th></tr>
                </thead>
                <tbody>
                  {res.synastry_aspects
                    .filter((a: any) => aspectFilter === "all" || a.nature === aspectFilter)
                    .map((a: any, i: number) => (
                      <tr key={i}>
                        <td style={{ fontWeight: 700, color: PLANET_COLOR[a.planet_a] }}>{a.planet_a}</td>
                        <td>
                          <span className={`badge ${a.nature === "harmony" ? "badge-emerald" : "badge-gold"}`}>{a.aspect}</span>
                        </td>
                        <td style={{ fontWeight: 700, color: PLANET_COLOR[a.planet_b] }}>{a.planet_b}</td>
                        <td className="num">{a.orb}°</td>
                        <td style={{ fontSize: "0.84rem", color: "var(--text-muted)" }}>{a.meaning}</td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          </section>

          {/* 5 Real-World Conversation Starters */}
          {res.conversation_starters?.length > 0 && (
            <section className="card">
              <h2 className="card-title" style={{ marginBottom: 10 }}>
                <MessageCircle size={17} style={{ color: "var(--gold)" }} aria-hidden="true" /> 5 Real-Life Questions to Talk Through ({res.mode})
              </h2>
              <ol style={{ margin: 0, paddingLeft: 20, display: "flex", flexDirection: "column", gap: 7, fontSize: "0.9rem", lineHeight: 1.55 }}>
                {res.conversation_starters.map((q: string, i: number) => (
                  <li key={i}>{q}</li>
                ))}
              </ol>
            </section>
          )}
        </>
      )}

      {res && (
        <div className="banner banner-info" style={{ fontSize: "0.8rem" }}>
          <strong>Traditional Perspective vs. Science:</strong> {res.disclaimer} Cultural astrology compatibility tools support self-reflection and conversation — never scientific prediction of relationship success.
        </div>
      )}
    </div>
  );
};
