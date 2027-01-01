import React, { useState } from "react";
import { type ChartStyle, PLANET_COLOR } from "../types";
import { buildChartTokensBySign } from "../utils/chartTokens";
import { VedicChartSvg } from "./VedicChartSvg";

export const JaiminiTab: React.FC<{ chart: any; chartStyle: ChartStyle }> = ({ chart, chartStyle }) => {
  const [karakaMode, setKarakaMode] = useState<"7" | "8">("7");
  if (!chart.meta.birth_time_known || !chart.jaimini) {
    return <div className="banner banner-warn">Jaimini Arudhas, Karakamsa, and Argala require an exact birth time.</div>;
  }

  const jm = chart.jaimini;
  const karakas = karakaMode === "7" ? jm.karakas_7 : jm.karakas_8;
  const arudhaBadge: Record<number, string> = {};
  jm.arudha_padas.forEach((a: any) => {
    arudhaBadge[a.arudha_sign_id] = arudhaBadge[a.arudha_sign_id] ? `${arudhaBadge[a.arudha_sign_id]},${a.code}` : a.code;
  });

  const d1Map = buildChartTokensBySign({ ...chart.planets, Ascendant: chart.houses.ascendant }, chart.states, undefined, true);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
      <div className="grid-2">
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Chara Karakas (Jaimini Upadesha Sutras)</h3>
              <p className="card-subtitle">Degree-ordered soul & life significators</p>
            </div>
            <div className="seg">
              <button className={karakaMode === "7" ? "active" : ""} onClick={() => setKarakaMode("7")}>7-Karaka (K.N. Rao)</button>
              <button className={karakaMode === "8" ? "active" : ""} onClick={() => setKarakaMode("8")}>8-Karaka (incl. Rahu)</button>
            </div>
          </div>
          <div className="table-wrap">
            <table className="data">
              <thead><tr><th>Code</th><th>Role</th><th>Planet</th><th>Sign</th><th>Eff. Deg</th><th>Meaning</th></tr></thead>
              <tbody>
                {karakas.map((k: any) => (
                  <tr key={k.code}>
                    <td><span className="badge badge-gold">{k.code}</span></td>
                    <td style={{ fontWeight: 600 }}>{k.title}</td>
                    <td style={{ fontWeight: 700, color: PLANET_COLOR[k.planet] }}>{k.planet}</td>
                    <td>{k.sign}</td>
                    <td className="mono">{k.effective_degree.toFixed(2)}°</td>
                    <td style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{k.meaning}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="banner banner-info" style={{ marginTop: 12 }}>
            <div>
              <strong>Karakamsa:</strong> {jm.karakamsa.sign} (AK: {jm.karakamsa.atmakaraka}, D1 House {jm.karakamsa.house_in_d1}) · <strong>Swamsa (D9 Asc):</strong> {jm.karakamsa.swamsa_d9_asc}
              <div style={{ fontSize: "0.76rem", marginTop: 2 }}>
                D9 12th from Karakamsa: {jm.karakamsa.planets_in_12th_from_km_d9.join(", ") || "Empty"} · D9 10th from Karakamsa: {jm.karakamsa.planets_in_10th_from_km_d9.join(", ") || "Empty"}
              </div>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Arudha Padas Overlay (AL / A2–A11 / UL)</h3>
              <p className="card-subtitle">Maya / perceived manifestation of each house (gold tags)</p>
            </div>
          </div>
          <VedicChartSvg
            style={chartStyle}
            title="Arudhas"
            subtitle="D1 + AL..UL"
            ascSignId={chart.houses.ascendant.sign_id}
            planetsBySign={d1Map}
            badgeBySign={arudhaBadge}
          />
        </div>
      </div>

      {/* Arudha Padas Table */}
      <div className="card">
        <h3 className="card-title" style={{ marginBottom: 10 }}>All 12 Arudha Padas (with Classical 1st/7th Jump Exception)</h3>
        <div className="table-wrap">
          <table className="data">
            <thead><tr><th>Pada</th><th>House Sign (Lord)</th><th>Lord In</th><th>Arudha Sign</th><th>From Lagna</th><th>Exception?</th></tr></thead>
            <tbody>
              {jm.arudha_padas.map((a: any) => (
                <tr key={a.code} className={a.code === "AL" || a.code === "UL" ? "highlight-row" : ""}>
                  <td><strong>{a.label}</strong></td>
                  <td>{a.house_sign} ({a.lord})</td>
                  <td>{a.lord_sign}</td>
                  <td><strong>{a.arudha_sign}</strong></td>
                  <td className="mono">H{a.arudha_house_from_lagna}</td>
                  <td>{a.exception_applied ? <span className="badge badge-gold">10th Jump Applied</span> : "Direct"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Rashi Drishti & Argala */}
      <div className="grid-2">
        <div className="card">
          <h3 className="card-title" style={{ marginBottom: 10 }}>Rashi Drishti (Sign Aspects)</h3>
          <div className="table-wrap">
            <table className="data">
              <thead><tr><th>Sign</th><th>Type</th><th>Aspects Signs</th><th>Occupants</th></tr></thead>
              <tbody>
                {jm.rashi_drishti.map((r: any) => (
                  <tr key={r.sign_id}>
                    <td><strong>{r.sign}</strong></td>
                    <td>{r.modality}</td>
                    <td>{r.aspects.join(", ")}</td>
                    <td>{r.planets_here.join(", ") || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card">
          <h3 className="card-title" style={{ marginBottom: 10 }}>Argala & Virodhargala (Intervention & Obstruction)</h3>
          <div className="table-wrap" style={{ maxHeight: 420, overflowY: "auto" }}>
            <table className="data">
              <thead><tr><th>House</th><th>Source</th><th>Argala</th><th>Virodha</th><th>Net</th></tr></thead>
              <tbody>
                {jm.argala.flatMap((h: any) =>
                  h.interventions.map((iv: any, idx: number) => (
                    <tr key={`${h.house}-${idx}`}>
                      <td className="mono">H{h.house}</td>
                      <td>{iv.source.split(" (")[0]}</td>
                      <td>{iv.argala_planets.join(", ") || "—"}</td>
                      <td>{iv.virodha_planets.join(", ") || "—"}</td>
                      <td>
                        <span className={`badge ${iv.status.includes("Unobstructed") || iv.status.includes("Prevails") ? "badge-emerald" : "badge-muted"}`}>
                          {iv.status}
                        </span>
                      </td>
                    </tr>
                  )),
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export const KpTab: React.FC<{ chart: any }> = ({ chart }) => {
  if (!chart.meta.birth_time_known || !chart.kp) {
    return <div className="banner banner-warn">KP Placidus cusps and 249 Sub-Lords require an exact birth time.</div>;
  }

  const kp = chart.kp;
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Krishnamurti Paddhati (KP Stellar Astrology)</h3>
            <p className="card-subtitle">Always calculated strictly with KP Ayanamsa & Placidus Cusps · Exact 249-Sub Vimshottari divisions</p>
          </div>
          <span className="badge badge-gold">{kp.ayanamsa_used}</span>
        </div>
        <div className="grid-4">
          <div className="stat-tile"><div className="stat-label">Day Lord (RP)</div><div className="stat-val">{kp.ruling_planets.day_lord}</div></div>
          <div className="stat-tile"><div className="stat-label">Lagna Sign / Star / Sub</div><div className="stat-val" style={{ fontSize: "0.88rem" }}>{kp.ruling_planets.lagna_sign_lord} / {kp.ruling_planets.lagna_star_lord} / {kp.ruling_planets.lagna_sub_lord}</div></div>
          <div className="stat-tile"><div className="stat-label">Moon Sign / Star / Sub</div><div className="stat-val" style={{ fontSize: "0.88rem" }}>{kp.ruling_planets.moon_sign_lord} / {kp.ruling_planets.moon_star_lord} / {kp.ruling_planets.moon_sub_lord}</div></div>
          <div className="stat-tile"><div className="stat-label">Cusp 10 (Career Sub)</div><div className="stat-val">{kp.cusps[9].sub_lord}</div><div className="stat-sub">Star: {kp.cusps[9].star_lord}</div></div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3 className="card-title" style={{ marginBottom: 10 }}>12 Placidus House Cusps</h3>
          <div className="table-wrap">
            <table className="data">
              <thead><tr><th>Cusp</th><th>Sign (Deg)</th><th>Sign L</th><th>Star L</th><th>Sub L</th><th>Sub-Sub</th></tr></thead>
              <tbody>
                {kp.cusps.map((c: any) => (
                  <tr key={c.cusp}>
                    <td className="mono"><strong>{c.cusp}</strong></td>
                    <td className="mono">{c.sign} {c.degree_in_sign.toFixed(2)}°</td>
                    <td>{c.sign_lord}</td>
                    <td>{c.star_lord}</td>
                    <td><strong>{c.sub_lord}</strong></td>
                    <td style={{ color: "var(--text-muted)" }}>{c.sub_sub_lord}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card">
          <h3 className="card-title" style={{ marginBottom: 10 }}>9 Planets (KP Stellar Table)</h3>
          <div className="table-wrap">
            <table className="data">
              <thead><tr><th>Planet</th><th>H</th><th>Sign (Deg)</th><th>Star L</th><th>Sub L</th><th>Sub-Sub</th></tr></thead>
              <tbody>
                {kp.planets.map((p: any) => (
                  <tr key={p.planet}>
                    <td style={{ fontWeight: 700, color: PLANET_COLOR[p.planet] }}>{p.planet}{p.is_retrograde ? "ᴿ" : ""}</td>
                    <td className="mono">H{p.house}</td>
                    <td className="mono">{p.sign} {p.degree_in_sign.toFixed(2)}°</td>
                    <td>{p.star_lord}</td>
                    <td><strong>{p.sub_lord}</strong></td>
                    <td style={{ color: "var(--text-muted)" }}>{p.sub_sub_lord}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div className="card">
        <h3 className="card-title" style={{ marginBottom: 10 }}>4-Level KP House Significators (A = Strongest → D)</h3>
        <div className="table-wrap">
          <table className="data">
            <thead><tr><th>House</th><th>Lvl A (Star of Occ)</th><th>Lvl B (Occupant)</th><th>Lvl C (Star of Owner)</th><th>Lvl D (Owner)</th><th>All Significators</th></tr></thead>
            <tbody>
              {kp.house_significators.map((h: any) => (
                <tr key={h.house}>
                  <td className="mono"><strong>H{h.house}</strong></td>
                  <td>{h.level_a_star_of_occupant.join(", ") || "—"}</td>
                  <td>{h.level_b_occupant.join(", ") || "—"}</td>
                  <td>{h.level_c_star_of_owner.join(", ") || "—"}</td>
                  <td>{h.level_d_owner.join(", ")}</td>
                  <td><strong>{h.all.join(", ")}</strong></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
