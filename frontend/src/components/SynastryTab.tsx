import React, { useState } from "react";
import { Briefcase, FileText, Heart, SlidersHorizontal, Users } from "lucide-react";
import { API_BASE, type BirthInput, PLANET_ABBR, PLANET_COLOR, SIGN_ABBR, type SavedProfile } from "../types";
import { ExplainTerm } from "./ExplainTerm";
import { GlassDatePicker, GlassTimePicker } from "./GlassPickers";
import { type GeoLocationResult, LocationAutocomplete } from "./LocationAutocomplete";

interface Props {
  birth: BirthInput;
  savedProfiles: SavedProfile[];
  initialView?: "milan" | "synastry";
  onPartnerBChange?: (b: BirthInput, mode: string) => void;
  onExportPdf?: (moduleId: string) => void;
}

const KOOTA_PLAIN: Record<string, string> = {
  Varna: "Mutual respect, work ethos, and personal growth pace.",
  Vashya: "Natural magnetism and willingness to adapt to one another.",
  Tara: "Everyday comfort, timing rhythm, and mutual well-being.",
  Yoni: "Instinctive closeness, lifestyle habits, and emotional warmth.",
  "Graha Maitri": "Mental friendship and ease of honest conversation.",
  Gana: "Core temperament match (calm, active, or intense styles).",
  Bhakoot: "Emotional flow, shared household rhythm, and long-term luck.",
  Nadi: "Traditional vitality and complementary physiological/energy balance.",
};

function polar(cx: number, cy: number, r: number, lonDeg: number): [number, number] {
  const rad = ((lonDeg - 90) * Math.PI) / 180;
  return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
}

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
              x1={ax}
              y1={ay}
              x2={bx}
              y2={by}
              stroke={asp.nature === "harmony" ? "var(--emerald)" : "var(--amber)"}
              strokeWidth={asp.orb <= 2 ? 1.9 : 1.05}
              strokeOpacity={asp.orb <= 2 ? 0.85 : 0.45}
            >
              <title>{`A ${asp.planet_a} ${asp.aspect} B ${asp.planet_b} (orb ${asp.orb}°)`}</title>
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
        <text x={cx} y={cy - 6} textAnchor="middle" fontSize="17" fontWeight="800" fill="var(--primary)" className="num">{data.total_score}/36</text>
        <text x={cx} y={cy + 12} textAnchor="middle" fontSize="7.5" fontWeight="700" fill="var(--text-muted)">{data.mode.toUpperCase()}</text>
      </svg>
      <div style={{ display: "flex", justifyContent: "center", gap: 12, flexWrap: "wrap", fontSize: "0.78rem", color: "var(--text-muted)" }}>
        <span>● Solid = {data.labels.a}</span>
        <span>○ Ring = {data.labels.b}</span>
        <span style={{ color: "var(--emerald)" }}>— Harmony ({data.aspect_counts.harmony})</span>
        <span style={{ color: "var(--amber)" }}>— Tension ({data.aspect_counts.tension})</span>
      </div>
    </div>
  );
};

export const SynastryTab: React.FC<Props> = ({
  birth,
  savedProfiles,
  initialView = "milan",
  onPartnerBChange,
  onExportPdf,
}) => {
  const [mode, setMode] = useState<"romance" | "business" | "friendship">("romance");
  const [partnerB, setPartnerB] = useState<BirthInput>({
    ...birth,
    name: "Partner B",
    year: 1992,
    month: 11,
    day: 20,
    hour: 14,
    minute: 15,
    location_label: birth.location_label || "New Delhi, Delhi, India",
  });
  const [tzHintB, setTzHintB] = useState("");
  const [showManualCoords, setShowManualCoords] = useState(false);
  const [res, setRes] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  const pbDate = `${String(partnerB.year).padStart(4, "0")}-${String(partnerB.month).padStart(2, "0")}-${String(partnerB.day).padStart(2, "0")}`;

  const updatePartnerB = (next: BirthInput, nextMode = mode) => {
    setPartnerB(next);
    onPartnerBChange?.(next, nextMode);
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
    onPartnerBChange?.(partnerB, activeMode);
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
      setRes(await r.json());
    } catch (e: any) {
      setErr(e.message || "Could not run compatibility check.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div className="card">
        <div className="card-header" style={{ flexWrap: "wrap", gap: 10 }}>
          <div>
            <h1 className="card-title" style={{ fontSize: "1.32rem" }}>
              <Heart size={18} style={{ color: "var(--vermilion)" }} aria-hidden="true" />{" "}
              {initialView === "milan" ? "Kundali Milan (36-Point Ashtakoota)" : "Synastry & Relationship Overlay"}
            </h1>
            <p className="card-subtitle">
              Comparing <strong>{birth.name}</strong> ({birth.location_label || "birthplace set"}) with Person B — just enter birthplaces, no coordinates needed.
            </p>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
            <div className="seg" role="group" aria-label="Compatibility mode">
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
              <button type="button" className="btn btn-sm" onClick={() => { onPartnerBChange?.(partnerB, mode); onExportPdf("synastry"); }}>
                <FileText size={13} /> Export PDF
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
          <div style={{ display: "flex", gap: 14, flexWrap: "wrap", alignItems: "center" }}>
            <label style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: "0.82rem", color: "var(--text-muted)", cursor: "pointer" }}>
              <input
                type="checkbox"
                checked={!partnerB.birth_time_known}
                onChange={(e) => updatePartnerB({ ...partnerB, birth_time_known: !e.target.checked })}
              />
              Time unknown (Moon-only Ashtakoota)
            </label>
            <button type="button" className="btn btn-sm" onClick={() => setShowManualCoords((v) => !v)}>
              <SlidersHorizontal size={12} /> Advanced coordinates
            </button>
          </div>
          <button type="button" className="btn btn-primary" onClick={() => compare()} disabled={loading}>
            {loading ? "Calculating Match…" : "Run Kundali Milan & Synastry"}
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

      {res && (
        <>
          <div className="grid-3">
            <div className="card card-tight" style={{ borderColor: "var(--emerald)" }}>
              <div className="stat-label" style={{ color: "var(--emerald)" }}>Where You Click</div>
              <div style={{ fontSize: "0.86rem", marginTop: 6, lineHeight: 1.55 }}>{res.summary_cards.click}</div>
            </div>
            <div className="card card-tight" style={{ borderColor: "var(--amber)" }}>
              <div className="stat-label" style={{ color: "var(--amber)" }}>Where You'll Need Patience</div>
              <div style={{ fontSize: "0.86rem", marginTop: 6, lineHeight: 1.55 }}>{res.summary_cards.patience}</div>
            </div>
            <div className="card card-tight" style={{ borderColor: "var(--gold)" }}>
              <div className="stat-label" style={{ color: "var(--gold)" }}>How to Make It Thrive</div>
              <div style={{ fontSize: "0.86rem", marginTop: 6, lineHeight: 1.55 }}>{res.summary_cards.thrive}</div>
            </div>
          </div>

          <div className="bento-hero">
            <div className="card">
              <h2 className="card-title" style={{ marginBottom: 8 }}>Dual-Ring Synastry Orrery</h2>
              <SynastryOrrery data={res} />
            </div>

            <div className="card">
              <h2 className="card-title" style={{ marginBottom: 10 }}>
                Ashtakoota Guna Milan (<span className="num">{res.total_score}/36</span> · {res.verdict})
              </h2>
              <div className="table-wrap">
                <table className="data">
                  <thead>
                    <tr>
                      <th>Koota & Plain Meaning</th>
                      <th>{res.labels.a}</th>
                      <th>{res.labels.b}</th>
                      <th>Pts</th>
                      <th>Bhanga / Notes</th>
                    </tr>
                  </thead>
                  <tbody>
                    {res.ashtakoota.map((k: any) => (
                      <tr key={k.koota}>
                        <td>
                          <div style={{ fontWeight: 700 }}>{k.koota}</div>
                          <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{KOOTA_PLAIN[k.koota] || ""}</div>
                        </td>
                        <td>{k.a}</td>
                        <td>{k.b}</td>
                        <td className="num"><strong>{k.score}/{k.max}</strong></td>
                        <td style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{k.note}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {res.dosha_summary && (
                <div className="stat-tile" style={{ marginTop: 12 }}>
                  <div style={{ fontWeight: 700, fontSize: "0.84rem", marginBottom: 4 }}>
                    <ExplainTerm term="Manglik Dosha" label="Manglik & Dosha Cross-Check" />
                  </div>
                  <div style={{ fontSize: "0.82rem", color: "var(--text-muted)" }}>{JSON.stringify(res.dosha_summary).replace(/[{}"[\]]/g, " ")}</div>
                </div>
              )}

              {res.d9_check?.available && (
                <div className="banner banner-info" style={{ marginTop: 12, fontSize: "0.8rem" }}>
                  <div>
                    <strong><ExplainTerm term="Navamsa" label="D9 Navamsa Cross-Check" />:</strong> D9 Asc {res.d9_check.d9_asc_pair} · Venus {res.d9_check.venus_a} × {res.d9_check.venus_b} · 7th Lords: {res.d9_check.seventh_lords} · Harmony: {res.d9_check.venus_mars_harmony ? "Yes ✓" : "Complementary growth"}
                  </div>
                </div>
              )}
            </div>
          </div>

          <div className="card">
            <h2 className="card-title" style={{ marginBottom: 10 }}>South Indian Dashakoota ({res.poruthams_matched}/10 Poruthams)</h2>
            <div className="grid-5">
              {res.dashakoota.map((d: any) => (
                <div key={d.name} className="stat-tile" style={{ borderColor: d.match ? "var(--emerald)" : "var(--vermilion)" }}>
                  <div style={{ fontWeight: 700, fontSize: "0.8rem" }}>{d.name}</div>
                  <span className={`badge ${d.match ? "badge-emerald" : "badge-vermilion"}`} style={{ margin: "4px 0" }}>
                    {d.match ? "Match" : "Caution"}
                  </span>
                  <div style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{d.detail}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="banner banner-info" style={{ fontSize: "0.8rem" }}>
            <strong>Traditional Perspective vs. Science:</strong> {res.disclaimer} Ashtakoota Guna Milan reflects classical cultural compatibility symbolism, not scientific proof of relationship success. Mutual respect, trust, and communication matter most.
          </div>
        </>
      )}
    </div>
  );
};
