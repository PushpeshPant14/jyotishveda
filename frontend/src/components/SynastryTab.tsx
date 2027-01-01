import React, { useState } from "react";
import { Briefcase, Heart, Users } from "lucide-react";
import { API_BASE, type BirthInput, PLANET_ABBR, PLANET_COLOR, SIGN_ABBR, type SavedProfile } from "../types";
import { GlassDatePicker, GlassTimePicker } from "./GlassPickers";

interface Props {
  birth: BirthInput;
  savedProfiles: SavedProfile[];
}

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
                fill="var(--glass-bg-soft)" stroke="var(--glass-border-outer)" strokeWidth="0.8"
              />
              <text x={lx} y={ly} textAnchor="middle" dominantBaseline="middle" fontSize="9" fontWeight="700" fill="var(--primary)">{s}</text>
            </g>
          );
        })}

        <circle cx={cx} cy={cy} r={rB} fill="none" stroke="var(--gold)" strokeDasharray="3 3" strokeOpacity="0.55" />
        <circle cx={cx} cy={cy} r={rA} fill="none" stroke="var(--primary)" strokeOpacity="0.45" />

        {/* Cross-chart aspect lines: emerald = harmony, amber = tension */}
        {data.synastry_aspects.slice(0, 14).map((asp: any, i: number) => {
          const [ax, ay] = polar(cx, cy, rA, asp.lon_a + off);
          const [bx, by] = polar(cx, cy, rB, asp.lon_b + off);
          return (
            <line
              key={i} x1={ax} y1={ay} x2={bx} y2={by}
              stroke={asp.nature === "harmony" ? "var(--emerald)" : "var(--amber)"}
              strokeWidth={asp.orb <= 2 ? 1.9 : 1.05}
              strokeOpacity={asp.orb <= 2 ? 0.85 : 0.45}
            >
              <title>{`A ${asp.planet_a} ${asp.aspect} B ${asp.planet_b} (orb ${asp.orb}°)`}</title>
            </line>
          );
        })}

        {/* Inner Ring: Person A */}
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

        {/* Outer Ring: Person B */}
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
        <text x={cx} y={cy - 6} textAnchor="middle" fontSize="17" fontWeight="800" fill="var(--primary)" className="mono">{data.total_score}/36</text>
        <text x={cx} y={cy + 12} textAnchor="middle" fontSize="7.4" fontWeight="700" fill="var(--text-muted)">{data.mode.toUpperCase()}</text>
      </svg>
      <div style={{ display: "flex", justifyContent: "center", gap: 12, fontSize: "0.78rem", color: "var(--text-muted)" }}>
        <span>● Solid = {data.labels.a}</span>
        <span>○ Ring = {data.labels.b}</span>
        <span style={{ color: "var(--emerald)" }}>— Harmony ({data.aspect_counts.harmony})</span>
        <span style={{ color: "var(--amber)" }}>— Tension ({data.aspect_counts.tension})</span>
      </div>
    </div>
  );
};

export const SynastryTab: React.FC<Props> = ({ birth, savedProfiles }) => {
  const [mode, setMode] = useState<"romance" | "business" | "friendship">("romance");
  const [partnerB, setPartnerB] = useState<BirthInput>({
    ...birth,
    name: "Partner B",
    year: 1992,
    month: 11,
    day: 20,
    hour: 14,
    minute: 15,
  });
  const [res, setRes] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const pbDate = `${String(partnerB.year).padStart(4, "0")}-${String(partnerB.month).padStart(2, "0")}-${String(partnerB.day).padStart(2, "0")}`;

  const compare = async (overrideMode?: "romance" | "business" | "friendship") => {
    setLoading(true);
    try {
      const r = await fetch(`${API_BASE}/api/synastry`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ partner_a: birth, partner_b: partnerB, mode: overrideMode || mode }),
      });
      if (r.ok) setRes(await r.json());
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title"><Heart size={18} style={{ color: "var(--vermilion)" }} /> Match & Synastry Studio (2-Chart Comparison)</h3>
            <p className="card-subtitle">Comparing <strong>{birth.name}</strong> with any saved profile or custom birth details</p>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
            <div className="seg">
              <button className={mode === "romance" ? "active" : ""} onClick={() => { setMode("romance"); if (res) compare("romance"); }}>
                <Heart size={12} style={{ verticalAlign: "-2px", marginRight: 4 }} />Romance
              </button>
              <button className={mode === "business" ? "active" : ""} onClick={() => { setMode("business"); if (res) compare("business"); }}>
                <Briefcase size={12} style={{ verticalAlign: "-2px", marginRight: 4 }} />Co-Founder
              </button>
              <button className={mode === "friendship" ? "active" : ""} onClick={() => { setMode("friendship"); if (res) compare("friendship"); }}>
                <Users size={12} style={{ verticalAlign: "-2px", marginRight: 4 }} />Friendship
              </button>
            </div>
            {savedProfiles.length > 0 && (
              <select
                className="select"
                defaultValue=""
                onChange={(e) => {
                  const found = savedProfiles.find((p) => p.id === e.target.value);
                  if (found) setPartnerB(found.birth);
                }}
              >
                <option value="">Load saved chart…</option>
                {savedProfiles.map((p) => <option key={p.id} value={p.id}>{p.birth.name}</option>)}
              </select>
            )}
          </div>
        </div>

        <div className="match-form-grid">
          <div className="field"><label>Person B Name</label><input className="input" value={partnerB.name} onChange={(e) => setPartnerB({ ...partnerB, name: e.target.value })} /></div>
          <div className="field">
            <label>DOB</label>
            <GlassDatePicker
              value={pbDate}
              onChange={(iso) => { const [y, m, d] = iso.split("-").map(Number); if (y) setPartnerB({ ...partnerB, year: y, month: m, day: d }); }}
            />
          </div>
          <div className="field">
            <label>Time</label>
            <GlassTimePicker hour={partnerB.hour} minute={partnerB.minute} onChange={(h, m) => setPartnerB({ ...partnerB, hour: h, minute: m })} />
          </div>
          <div className="field"><label>Lat</label><input className="input mono" type="number" step="0.01" value={partnerB.lat} onChange={(e) => setPartnerB({ ...partnerB, lat: Number(e.target.value), tz_name: undefined })} /></div>
          <div className="field"><label>Lon</label><input className="input mono" type="number" step="0.01" value={partnerB.lon} onChange={(e) => setPartnerB({ ...partnerB, lon: Number(e.target.value), tz_name: undefined })} /></div>
          <button className="btn btn-primary" onClick={() => compare()} disabled={loading}>
            {loading ? "Matching…" : "Run Synastry"}
          </button>
        </div>
      </div>

      {res && (
        <>
          {/* 3 Plain-English Bento Summary Cards */}
          <div className="grid-3">
            <div className="card card-tight" style={{ borderColor: "var(--emerald)" }}>
              <div className="stat-label" style={{ color: "var(--emerald)" }}>Where You Click</div>
              <div style={{ fontSize: "0.82rem", marginTop: 6 }}>{res.summary_cards.click}</div>
            </div>
            <div className="card card-tight" style={{ borderColor: "var(--amber)" }}>
              <div className="stat-label" style={{ color: "var(--amber)" }}>Where You'll Need Patience</div>
              <div style={{ fontSize: "0.82rem", marginTop: 6 }}>{res.summary_cards.patience}</div>
            </div>
            <div className="card card-tight" style={{ borderColor: "var(--gold)" }}>
              <div className="stat-label" style={{ color: "var(--gold)" }}>How to Make It Thrive</div>
              <div style={{ fontSize: "0.82rem", marginTop: 6 }}>{res.summary_cards.thrive}</div>
            </div>
          </div>

          <div className="bento-hero">
            <div className="card">
              <h3 className="card-title" style={{ marginBottom: 8 }}>Dual-Ring Synastry Orrery</h3>
              <SynastryOrrery data={res} />
            </div>

            <div className="card">
              <h3 className="card-title" style={{ marginBottom: 10 }}>Ashtakoota Guna Milan ({res.total_score}/36 · {res.verdict})</h3>
              <div className="table-wrap">
                <table className="data">
                  <thead><tr><th>Koota</th><th>{res.labels.a}</th><th>{res.labels.b}</th><th>Pts</th><th>Notes / Bhanga</th></tr></thead>
                  <tbody>
                    {res.ashtakoota.map((k: any) => (
                      <tr key={k.koota}>
                        <td style={{ fontWeight: 700 }}>{k.koota}</td>
                        <td>{k.a}</td>
                        <td>{k.b}</td>
                        <td className="mono"><strong>{k.score}/{k.max}</strong></td>
                        <td style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{k.note}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {res.d9_check?.available && (
                <div className="banner banner-info" style={{ marginTop: 12, fontSize: "0.76rem" }}>
                  <div>
                    <strong>D9 Navamsa Cross-Check:</strong> D9 Asc {res.d9_check.d9_asc_pair} · Venus {res.d9_check.venus_a} × {res.d9_check.venus_b} · 7th Lords: {res.d9_check.seventh_lords} · Venus–Mars Element Match: {res.d9_check.venus_mars_harmony ? "Yes ✓" : "Complementary growth"}
                  </div>
                </div>
              )}
            </div>
          </div>

          <div className="card">
            <h3 className="card-title" style={{ marginBottom: 10 }}>South Indian Dashakoota ({res.poruthams_matched}/10 Poruthams)</h3>
            <div className="grid-5">
              {res.dashakoota.map((d: any) => (
                <div key={d.name} className="stat-tile" style={{ borderColor: d.match ? "var(--emerald)" : "var(--vermilion)" }}>
                  <div style={{ fontWeight: 700, fontSize: "0.79rem" }}>{d.name}</div>
                  <span className={`badge ${d.match ? "badge-emerald" : "badge-vermilion"}`} style={{ margin: "4px 0" }}>
                    {d.match ? "Match" : "Caution"}
                  </span>
                  <div style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{d.detail}</div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
};
