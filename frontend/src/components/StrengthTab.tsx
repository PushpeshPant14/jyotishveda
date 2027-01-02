import React, { useState } from "react";
import { CheckCircle2 } from "lucide-react";
import { PLANET_COLOR, SIGN_ABBR } from "../types";

interface Props {
  chart: any;
  highlightedPlanet?: string | null;
  onHighlightPlanet?: (p: string | null) => void;
  onInspectPlanet?: (p: string) => void;
}

export const StrengthTab: React.FC<Props> = ({ chart, highlightedPlanet, onHighlightPlanet, onInspectPlanet }) => {
  const [bavPlanet, setBavPlanet] = useState("Jupiter");
  const [maitriMode, setMaitriMode] = useState<"compound" | "natural" | "temporary">("compound");

  if (!chart.meta.birth_time_known || !chart.shadbala || !chart.ashtakavarga) {
    return (
      <div className="banner banner-warn">
        Shadbala, Bhavabala, and Ashtakavarga require an exact birth time to determine houses, angles, and sunrise offsets.
      </div>
    );
  }

  const sb = chart.shadbala.shadbala;
  const bb = chart.shadbala.bhavabala;
  const av = chart.ashtakavarga;
  const planetsList = Object.keys(sb);
  const avPlanets = Object.keys(av.bav);
  const activeBav = av.bav[bavPlanet] || av.bav.Jupiter;
  const allGrahas = Object.keys(chart.maitri.compound);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
      {/* Shadbala */}
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Shadbala (Six-Fold Planetary Strength — BPHS Ch. 27)</h3>
            <p className="card-subtitle">{chart.shadbala.methodology_note}</p>
          </div>
        </div>
        <div className="table-wrap">
          <table className="data">
            <thead>
              <tr>
                <th>Rank</th><th>Planet</th><th>Sthana</th><th>Dig</th><th>Kala</th><th>Chesta</th><th>Naisargika</th><th>Drik</th>
                <th>Total (Rupas)</th><th>Req.</th><th>Ratio</th><th>Ishta / Kashta</th>
              </tr>
            </thead>
            <tbody>
              {[...planetsList].sort((a, b) => sb[a].rank - sb[b].rank).map((p) => {
                const r = sb[p];
                return (
                  <tr
                    key={p}
                    className={highlightedPlanet === p ? "highlight-row" : ""}
                    style={{ cursor: onHighlightPlanet ? "pointer" : "default" }}
                    onMouseEnter={() => onHighlightPlanet?.(p)}
                    onMouseLeave={() => onHighlightPlanet?.(null)}
                    onClick={() => (onInspectPlanet ? onInspectPlanet(p) : onHighlightPlanet?.(highlightedPlanet === p ? null : p))}
                  >
                    <td className="mono">#{r.rank}</td>
                    <td style={{ fontWeight: 700, color: PLANET_COLOR[p] }}>{p}</td>
                    <td className="mono">{r.sthana}</td>
                    <td className="mono">{r.dig}</td>
                    <td className="mono">{r.kala}</td>
                    <td className="mono">{r.chesta}</td>
                    <td className="mono">{r.naisargika}</td>
                    <td className="mono">{r.drik}</td>
                    <td className="mono"><strong>{r.total_rupas}</strong></td>
                    <td className="mono">{r.required_rupas}</td>
                    <td>
                      <span className={`badge ${r.is_strong ? "badge-emerald" : "badge-vermilion"} mono`}>{r.ratio}×</span>
                    </td>
                    <td className="mono">{r.ishta_phala} / {r.kashta_phala}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Ashtakavarga */}
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Sarvashtakavarga (SAV) & Bhinnashtakavarga (BAV)</h3>
            <p className="card-subtitle">Houses with 28+ bindus generally support easier fulfillment; &lt;25 require more effort.</p>
          </div>
          <span className="badge badge-emerald mono">
            <CheckCircle2 size={12} /> Total SAV = {av.sav_total} (BPHS Invariant: 337)
          </span>
        </div>

        {/* House-aligned SAV Visual Bars */}
        <div className="sav-bars-scroll" style={{ marginBottom: 16 }}>
        <div className="sav-bars-grid">
          {av.sav_by_house.map((item: any) => {
            const pct = Math.min(100, (item.bindus / 42) * 100);
            const strong = item.bindus >= 30;
            const weak = item.bindus < 25;
            return (
              <div key={item.house} style={{ textAlign: "center", background: "var(--bg-soft)", borderRadius: 8, padding: "8px 4px", border: "1px solid var(--border)" }}>
                <div className="mono" style={{ fontSize: "0.78rem", fontWeight: 700, color: strong ? "var(--emerald)" : weak ? "var(--vermilion)" : "var(--text)" }}>
                  {item.bindus}
                </div>
                <div style={{ height: 68, display: "flex", alignItems: "flex-end", justifyContent: "center", margin: "4px 0" }}>
                  <div style={{ width: 18, height: `${pct}%`, borderRadius: "4px 4px 0 0", background: strong ? "var(--emerald)" : weak ? "var(--vermilion)" : "var(--gold)" }} />
                </div>
                <div style={{ fontSize: "0.75rem", fontWeight: 700 }}>H{item.house}</div>
                <div style={{ fontSize: "0.75rem", color: "var(--text-faint)" }}>{SIGN_ABBR[item.sign_id]}</div>
              </div>
            );
          })}
        </div>
        </div>

        {/* Full BAV Sign Matrix */}
        <div className="table-wrap" style={{ marginBottom: 16 }}>
          <table className="data">
            <thead>
              <tr>
                <th>Planet</th>
                {SIGN_ABBR.map((s) => <th key={s}>{s}</th>)}
                <th>Sum</th>
                <th>Shodhya Pinda</th>
              </tr>
            </thead>
            <tbody>
              {avPlanets.map((p) => (
                <tr
                  key={p}
                  tabIndex={0}
                  onClick={() => setBavPlanet(p)}
                  onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); setBavPlanet(p); } }}
                  style={{ cursor: "pointer" }}
                  className={bavPlanet === p ? "highlight-row" : ""}
                >
                  <td style={{ fontWeight: 700, color: PLANET_COLOR[p] }}>{p}</td>
                  {av.bav[p].bindus.map((v: number, i: number) => (
                    <td key={i} className="mono" style={{ fontWeight: v >= 5 ? 700 : 400, color: v >= 5 ? "var(--emerald)" : v <= 2 ? "var(--vermilion)" : undefined }}>{v}</td>
                  ))}
                  <td className="mono"><strong>{av.bav[p].total}</strong></td>
                  <td className="mono">{av.bav[p].shodhya_pinda}</td>
                </tr>
              ))}
              <tr className="highlight-row">
                <td><strong>SAV (7 Grahas)</strong></td>
                {av.sav.map((v: number, i: number) => <td key={i} className="mono"><strong>{v}</strong></td>)}
                <td className="mono"><strong>{av.sav_total}</strong></td>
                <td>—</td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* Shodhana & Contributor breakdown for clicked planet */}
        <div style={{ background: "var(--bg-soft)", borderRadius: 10, padding: 12, border: "1px solid var(--border)" }}>
          <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8, marginBottom: 8 }}>
            <strong style={{ fontSize: "0.86rem" }}>
              {bavPlanet} BAV Detail & Shodhana (Click any row above)
            </strong>
            <span className="mono" style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>
              Rashi Pinda: {activeBav.rashi_pinda} · Graha Pinda: {activeBav.graha_pinda} · Shodhya Pinda: <strong>{activeBav.shodhya_pinda}</strong>
            </span>
          </div>
          <div className="table-wrap">
            <table className="data">
              <thead><tr><th>Stage</th>{SIGN_ABBR.map((s) => <th key={s}>{s}</th>)}</tr></thead>
              <tbody>
                <tr><td>Raw Bindus</td>{activeBav.bindus.map((v: number, i: number) => <td key={i} className="mono">{v}</td>)}</tr>
                <tr><td>Trikona Shodhana</td>{activeBav.trikona_shodhana.map((v: number, i: number) => <td key={i} className="mono">{v}</td>)}</tr>
                <tr><td>Ekadhipatya Shodhana</td>{activeBav.ekadhipatya_shodhana.map((v: number, i: number) => <td key={i} className="mono"><strong>{v}</strong></td>)}</tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Bhavabala */}
      <div className="card">
        <h3 className="card-title" style={{ marginBottom: 10 }}>Bhavabala (House Strengths — 12 Bhavas)</h3>
        <div className="table-wrap">
          <table className="data">
            <thead><tr><th>House</th><th>Sign (Lord)</th><th>Bhavadhipati</th><th>Bhava Dig</th><th>Bhava Drishti</th><th>Total (Rupas)</th><th>Bar</th></tr></thead>
            <tbody>
              {bb.map((h: any) => (
                <tr key={h.house}>
                  <td className="mono"><strong>H{h.house}</strong></td>
                  <td>{h.sign} <span style={{ color: "var(--text-faint)" }}>({h.lord})</span></td>
                  <td className="mono">{h.bhavadhipati}</td>
                  <td className="mono">{h.bhava_dig}</td>
                  <td className="mono">{h.bhava_drishti}</td>
                  <td className="mono"><strong>{h.total_rupas}</strong></td>
                  <td style={{ minWidth: 140 }}>
                    <div className="bar-track"><div className="bar-fill" style={{ width: `${Math.min(100, (h.total_rupas / 12) * 100)}%` }} /></div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Panchadha Maitri & Virupa Drishti */}
      <div className="grid-2">
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Graha Maitri (9×9)</h3>
            <div className="seg">
              <button className={maitriMode === "compound" ? "active" : ""} onClick={() => setMaitriMode("compound")}>5-Fold</button>
              <button className={maitriMode === "natural" ? "active" : ""} onClick={() => setMaitriMode("natural")}>Natural</button>
              <button className={maitriMode === "temporary" ? "active" : ""} onClick={() => setMaitriMode("temporary")}>Temp</button>
            </div>
          </div>
          <div className="table-wrap">
            <table className="data" style={{ fontSize: "0.78rem" }}>
              <thead><tr><th>P\O</th>{allGrahas.map((o) => <th key={o}>{o.slice(0, 2)}</th>)}</tr></thead>
              <tbody>
                {allGrahas.map((p) => (
                  <tr key={p}>
                    <td style={{ fontWeight: 700, color: PLANET_COLOR[p] }}>{p.slice(0, 2)}</td>
                    {allGrahas.map((o) => {
                      const val = chart.maitri[maitriMode][p][o];
                      const short = val === "Great Friend" ? "GF" : val === "Great Enemy" ? "GE" : val === "Friend" ? "Fr" : val === "Enemy" ? "En" : val === "Neutral" ? "Ne" : "—";
                      const col = short.startsWith("G") && short.endsWith("F") ? "var(--emerald)" : short === "Fr" ? "var(--emerald)" : short.includes("E") ? "var(--vermilion)" : "var(--text-faint)";
                      return <td key={o} style={{ color: col, fontWeight: short !== "Ne" && short !== "—" ? 700 : 400 }}>{short}</td>;
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Graha Drishti (Virupa Matrix 0–60)</h3>
            <span className="badge badge-muted">60 = Full Aspect</span>
          </div>
          <div className="table-wrap">
            <table className="data" style={{ fontSize: "0.78rem" }}>
              <thead><tr><th>From\To</th>{allGrahas.map((o) => <th key={o}>{o.slice(0, 2)}</th>)}</tr></thead>
              <tbody>
                {planetsList.map((p) => (
                  <tr
                    key={p}
                    className={highlightedPlanet === p ? "highlight-row" : ""}
                    style={{ cursor: onHighlightPlanet ? "pointer" : "default" }}
                    onMouseEnter={() => onHighlightPlanet?.(p)}
                    onMouseLeave={() => onHighlightPlanet?.(null)}
                  >
                    <td style={{ fontWeight: 700, color: PLANET_COLOR[p] }}>{p.slice(0, 2)}</td>
                    {allGrahas.map((o) => {
                      const v = p === o ? null : chart.aspects.virupa_matrix[p]?.[o];
                      const colHit = highlightedPlanet === o;
                      return (
                        <td
                          key={o}
                          className="mono"
                          style={{
                            background: colHit ? "var(--gold-soft)" : undefined,
                            color: v && v >= 55 ? "var(--gold)" : v && v >= 30 ? "var(--text)" : "var(--text-faint)",
                            fontWeight: v && v >= 55 ? 700 : 400,
                          }}
                        >
                          {v === null || v === undefined ? "—" : v.toFixed(0)}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};
