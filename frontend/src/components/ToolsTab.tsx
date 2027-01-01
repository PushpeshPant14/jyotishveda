import React, { useState } from "react";
import { Compass, Heart, Radio, RefreshCw } from "lucide-react";
import { API_BASE, type BirthInput, type ChartStyle, PLANET_COLOR, type SavedProfile } from "../types";
import { GlassDatePicker, GlassTimePicker } from "./GlassPickers";
import { buildChartTokensBySign } from "../utils/chartTokens";
import { VedicChartSvg } from "./VedicChartSvg";

interface Props {
  mode: "gochara_prashna" | "matching";
  chart: any;
  birth: BirthInput;
  chartStyle: ChartStyle;
  savedProfiles: SavedProfile[];
}

export const ToolsTab: React.FC<Props> = ({ mode, chart, birth, chartStyle, savedProfiles }) => {
  const [tDate, setTDate] = useState("2027-01-01");
  const [transits, setTransits] = useState<any>(null);
  const [loadingT, setLoadingT] = useState(false);

  const [pHouse, setPHouse] = useState(10);
  const [pQuestion, setPQuestion] = useState("");
  const [prashna, setPrashna] = useState<any>(null);
  const [loadingP, setLoadingP] = useState(false);

  const [partnerB, setPartnerB] = useState<BirthInput>({
    ...birth,
    name: "Partner B",
    year: 1992,
    month: 11,
    day: 20,
    hour: 14,
    minute: 15,
  });
  const [matchRes, setMatchRes] = useState<any>(null);
  const [loadingM, setLoadingM] = useState(false);

  const fetchTransits = async () => {
    setLoadingT(true);
    try {
      const r = await fetch(`${API_BASE}/api/transits`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ birth, transit_date_iso: tDate }),
      });
      setTransits(await r.json());
    } finally {
      setLoadingT(false);
    }
  };

  const castPrashna = async () => {
    setLoadingP(true);
    try {
      const r = await fetch(`${API_BASE}/api/prashna`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          lat: birth.lat, lon: birth.lon, tz_name: chart.meta.timezone,
          query_house: pHouse, question: pQuestion,
          ayanamsa: birth.ayanamsa, node_mode: birth.node_mode,
        }),
      });
      setPrashna(await r.json());
    } finally {
      setLoadingP(false);
    }
  };

  const runMatch = async () => {
    setLoadingM(true);
    try {
      const r = await fetch(`${API_BASE}/api/match`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ partner_a: birth, partner_b: partnerB }),
      });
      setMatchRes(await r.json());
    } finally {
      setLoadingM(false);
    }
  };

  if (mode === "gochara_prashna") {
    return (
      <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
        {/* Gochara Transits */}
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title"><Radio size={18} /> Gochara (Transits, Vedha, Sade Sati & Double Transit)</h3>
              <p className="card-subtitle">Overlaid on natal Moon ({chart.planets.Moon.sign}) & Lagna with Ashtakavarga transit bindus</p>
            </div>
            <div className="toolbar-group" style={{ width: "auto" }}>
              <GlassDatePicker value={tDate} onChange={setTDate} compact ariaLabel="Transit Date" />
              <button className="btn btn-primary btn-sm" onClick={fetchTransits} disabled={loadingT}>
                <RefreshCw size={13} /> {loadingT ? "Computing..." : "Compute Transits"}
              </button>
            </div>
          </div>

          {transits && (
            <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
              <div className="grid-4">
                <div className="stat-tile" style={{ borderColor: transits.sade_sati.active ? "var(--vermilion)" : "var(--emerald)" }}>
                  <div className="stat-label">Sade Sati / Dhaiya</div>
                  <div className="stat-val" style={{ fontSize: "0.88rem" }}>{transits.sade_sati.phase}</div>
                  <div className="stat-sub">{transits.sade_sati.note}</div>
                </div>
                <div className="stat-tile">
                  <div className="stat-label">Tara Bala</div>
                  <div className="stat-val">{transits.tara_bala.tara}</div>
                  <div className="stat-sub">{transits.tara_bala.description}</div>
                </div>
                <div className="stat-tile">
                  <div className="stat-label">Chandra Bala</div>
                  <div className="stat-val">H{transits.chandra_bala.house_from_moon} from Moon</div>
                  <div className="stat-sub">{transits.chandra_bala.favorable ? "Supportive" : "Go gently"}</div>
                </div>
                <div className="stat-tile">
                  <div className="stat-label">Double Transit (Ju + Sa)</div>
                  <div className="stat-val" style={{ fontSize: "0.86rem" }}>
                    {transits.double_transit.map((d: any) => `${d.sign}${d.house_from_lagna ? ` (H${d.house_from_lagna})` : ""}`).join(", ") || "None"}
                  </div>
                  <div className="stat-sub">Activated house themes</div>
                </div>
              </div>

              <div className="table-wrap">
                <table className="data">
                  <thead><tr><th>Planet</th><th>Transit Sign</th><th>Deg</th><th>From Moon</th><th>From Lagna</th><th>BAV / SAV</th><th>Vedha</th><th>Net Gochara</th></tr></thead>
                  <tbody>
                    {transits.rows.map((r: any) => (
                      <tr key={r.planet}>
                        <td style={{ fontWeight: 700, color: PLANET_COLOR[r.planet] }}>{r.planet}{r.is_retrograde ? "ᴿ" : ""}</td>
                        <td>{r.transit_sign} <span style={{ color: "var(--text-faint)", fontSize: "0.78rem" }}>({r.nakshatra})</span></td>
                        <td className="mono">{r.dms}</td>
                        <td className="mono">H{r.house_from_moon}</td>
                        <td className="mono">{r.house_from_lagna ? `H${r.house_from_lagna}` : "—"}</td>
                        <td className="mono">{r.bav_bindus ?? "—"} / {r.sav_bindus ?? "—"}</td>
                        <td>{r.vedha_by?.length ? `Blocked by ${r.vedha_by.join(", ")}` : "Clear"}</td>
                        <td>
                          <span className={`badge ${r.net_status === "Favorable" ? "badge-emerald" : r.net_status.includes("Obstructed") ? "badge-gold" : "badge-muted"}`}>
                            {r.net_status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>

        {/* Prashna Horary */}
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title"><Compass size={18} /> Instant Prashna (Horary) Chart</h3>
              <p className="card-subtitle">Casts a Tajika-Parashari horary chart for this exact moment at your active location</p>
            </div>
          </div>
          <div className="prashna-form-grid" style={{ marginBottom: 14 }}>
            <div className="field">
              <label>Reflective Question</label>
              <input className="input" value={pQuestion} onChange={(e) => setPQuestion(e.target.value)} placeholder="e.g., Is this a supportive season for a career pivot?" />
            </div>
            <div className="field">
              <label>Bhava (Topic House)</label>
              <select className="select" value={String(pHouse)} onChange={(e) => setPHouse(Number(e.target.value))}>
                <option value="1">H1 — Self / Health</option>
                <option value="2">H2 — Finance / Family</option>
                <option value="4">H4 — Home / Property</option>
                <option value="5">H5 — Study / Creativity</option>
                <option value="7">H7 — Partnership / Marriage</option>
                <option value="9">H9 — Travel / Higher Ed</option>
                <option value="10">H10 — Career / Role</option>
                <option value="11">H11 — Gains / Outcome</option>
              </select>
            </div>
            <button className="btn btn-primary" onClick={castPrashna} disabled={loadingP}>
              {loadingP ? "Casting..." : "Cast Prashna Now"}
            </button>
          </div>
          {prashna && (
            <div className="grid-2">
              <VedicChartSvg
                style={chartStyle}
                title="Prashna"
                subtitle={`H${prashna.query_house} Query`}
                ascSignId={prashna.ascendant.sign_id}
                planetsBySign={buildChartTokensBySign({ ...prashna.planets, Ascendant: prashna.ascendant })}
              />
              <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                <div className="grid-2">
                  <div className="stat-tile"><div className="stat-label">Lagnesha (Querent)</div><div className="stat-val">{prashna.lagnesha.planet}</div><div className="stat-sub">{prashna.lagnesha.sign} (H{prashna.lagnesha.house})</div></div>
                  <div className="stat-tile"><div className="stat-label">Karyesha (H{prashna.query_house} Matter)</div><div className="stat-val">{prashna.karyesha.planet}</div><div className="stat-sub">{prashna.karyesha.sign} (H{prashna.karyesha.house})</div></div>
                </div>
                <div className="banner banner-info">
                  <div>
                    <strong>Horary Indicators ({prashna.panchanga_snapshot.tithi} · {prashna.panchanga_snapshot.nakshatra}):</strong>
                    <ul style={{ margin: "6px 0 0", paddingLeft: 18 }}>
                      {prashna.signals.map((s: string, i: number) => <li key={i}>{s}</li>)}
                    </ul>
                  </div>
                </div>
                <div style={{ fontSize: "0.78rem", color: "var(--text-faint)" }}>{prashna.note}</div>
              </div>
            </div>
          )}
        </div>
      </div>
    );
  }

  // MATCHING / KUNDLI MILAN
  const pbDate = `${String(partnerB.year).padStart(4, "0")}-${String(partnerB.month).padStart(2, "0")}-${String(partnerB.day).padStart(2, "0")}`;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title"><Heart size={18} /> Kundli Milan (Ashtakoota 36 Gunas & Dashakoota 10 Poruthams)</h3>
            <p className="card-subtitle">Comparing active chart <strong>{birth.name}</strong> with Partner B (includes Nadi/Bhakoot/Kuja cancellation checks)</p>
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
              <option value="">Load saved profile...</option>
              {savedProfiles.map((p) => <option key={p.id} value={p.id}>{p.birth.name}</option>)}
            </select>
          )}
        </div>
        <div className="match-form-grid">
          <div className="field"><label>Partner B Name</label><input className="input" value={partnerB.name} onChange={(e) => setPartnerB({ ...partnerB, name: e.target.value })} /></div>
          <div className="field">
            <label>DOB</label>
            <GlassDatePicker
              value={pbDate}
              onChange={(iso) => {
                const [y, m, d] = iso.split("-").map(Number);
                if (y) setPartnerB({ ...partnerB, year: y, month: m, day: d });
              }}
              ariaLabel="Partner B Date of Birth"
            />
          </div>
          <div className="field">
            <label>Time</label>
            <GlassTimePicker
              hour={partnerB.hour}
              minute={partnerB.minute}
              onChange={(h, mi) => setPartnerB({ ...partnerB, hour: h, minute: mi })}
              ariaLabel="Partner B Birth Time"
            />
          </div>
          <div className="field"><label>Lat</label><input className="input mono" type="number" step="0.01" value={partnerB.lat} onChange={(e) => setPartnerB({ ...partnerB, lat: Number(e.target.value), tz_name: undefined })} /></div>
          <div className="field"><label>Lon</label><input className="input mono" type="number" step="0.01" value={partnerB.lon} onChange={(e) => setPartnerB({ ...partnerB, lon: Number(e.target.value), tz_name: undefined })} /></div>
          <button className="btn btn-primary" onClick={runMatch} disabled={loadingM}>
            {loadingM ? "Matching..." : "Compare"}
          </button>
        </div>
      </div>

      {matchRes && (
        <>
          <div className="grid-3">
            <div className="stat-tile" style={{ borderColor: matchRes.total_score >= 21 ? "var(--emerald)" : "var(--gold)" }}>
              <div className="stat-label">Ashtakoota Score</div>
              <div className="stat-val mono" style={{ fontSize: "1.4rem" }}>{matchRes.total_score} / 36</div>
              <div className="stat-sub">{matchRes.verdict}</div>
            </div>
            <div className="stat-tile">
              <div className="stat-label">Dashakoota Poruthams</div>
              <div className="stat-val mono" style={{ fontSize: "1.4rem" }}>{matchRes.poruthams_matched} / 10</div>
              <div className="stat-sub">South Indian lunar matching</div>
            </div>
            <div className="stat-tile">
              <div className="stat-label">Kuja / Manglik Balance</div>
              <div className="stat-val" style={{ fontSize: "0.86rem" }}>{matchRes.dosha_summary.kuja_a} / {matchRes.dosha_summary.kuja_b}</div>
              <div className="stat-sub">{matchRes.dosha_summary.kuja_balance}</div>
            </div>
          </div>

          <div className="grid-2">
            <div className="card">
              <h3 className="card-title" style={{ marginBottom: 10 }}>Ashtakoota (North Indian — 36 Gunas)</h3>
              <div className="table-wrap">
                <table className="data">
                  <thead><tr><th>Koota</th><th>{matchRes.labels.a}</th><th>{matchRes.labels.b}</th><th>Pts</th><th>Notes / Cancellation</th></tr></thead>
                  <tbody>
                    {matchRes.ashtakoota.map((k: any) => (
                      <tr key={k.koota}>
                        <td style={{ fontWeight: 700 }}>{k.koota}</td>
                        <td>{k.a}</td>
                        <td>{k.b}</td>
                        <td className="mono"><strong>{k.score}/{k.max}</strong></td>
                        <td style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{k.note}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="card">
              <h3 className="card-title" style={{ marginBottom: 10 }}>Dashakoota (South Indian — 10 Poruthams)</h3>
              <div className="table-wrap">
                <table className="data">
                  <thead><tr><th>Porutham</th><th>Status</th><th>Detail</th></tr></thead>
                  <tbody>
                    {matchRes.dashakoota.map((d: any) => (
                      <tr key={d.name}>
                        <td style={{ fontWeight: 600 }}>{d.name}</td>
                        <td><span className={`badge ${d.match ? "badge-emerald" : "badge-vermilion"}`}>{d.match ? "Match" : "Caution"}</span></td>
                        <td style={{ fontSize: "0.77rem", color: "var(--text-muted)" }}>{d.detail}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
          <div className="banner banner-info">{matchRes.disclaimer}</div>
        </>
      )}
    </div>
  );
};
