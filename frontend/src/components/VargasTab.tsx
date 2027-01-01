import React, { useState } from "react";
import { type ChartStyle, PLANET_COLOR } from "../types";
import { buildChartTokensBySign } from "../utils/chartTokens";
import { VedicChartSvg } from "./VedicChartSvg";

interface Props {
  chart: any;
  chartStyle: ChartStyle;
}

export const VargasTab: React.FC<Props> = ({ chart, chartStyle }) => {
  const [activeId, setActiveId] = useState("D9");

  if (!chart.meta.birth_time_known || !chart.vargas) {
    return (
      <div className="banner banner-warn">
        Shodashvarga divisional charts (D2–D60) are strictly sensitive to birth time and are intentionally withheld when birth time is marked unknown.
      </div>
    );
  }

  const vargas = chart.vargas.vargas;
  const vList = Object.values(vargas) as any[];
  const current = vargas[activeId] || vargas.D9;
  const tokens = buildChartTokensBySign(current.placements, undefined, undefined, true);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
      {/* Varga Selector pills */}
      <div className="card card-tight">
        <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
          {vList.map((v) => (
            <button
              key={v.id}
              className={`btn btn-sm ${activeId === v.id ? "btn-primary" : ""}`}
              onClick={() => setActiveId(v.id)}
            >
              {v.id} · {v.name}
            </button>
          ))}
        </div>
      </div>

      {/* Selected Large Varga + Planet Table */}
      <div className="grid-2">
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">{current.id} — {current.name} ({current.sanskrit})</h3>
              <p className="card-subtitle">{current.signification}</p>
            </div>
            <span className="badge badge-gold">Asc: {current.placements.Ascendant.sign}</span>
          </div>
          <VedicChartSvg
            style={chartStyle}
            title={current.id}
            subtitle={current.name}
            ascSignId={current.asc_sign_id}
            planetsBySign={tokens}
          />
        </div>

        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">{current.id} Placements & Dignities</h3>
              <p className="card-subtitle">
                {current.id === "D2" ? `Hora mode: ${chart.vargas.hora_mode}` : current.id === "D30" ? "Classical BPHS unequal Trimsamsa" : current.id === "D60" ? "Includes Shashtiamsa Deities" : "Computed directly from Swiss Ephemeris longitudes"}
              </p>
            </div>
          </div>
          <div className="table-wrap">
            <table className="data">
              <thead>
                <tr>
                  <th>Point</th>
                  <th>Sign</th>
                  <th>Deg</th>
                  <th>House</th>
                  <th>Dignity</th>
                  {(current.id === "D60" || current.id === "D30" || current.id === "D2") && <th>Deity / Ruler</th>}
                </tr>
              </thead>
              <tbody>
                {Object.entries(current.placements).map(([name, pd]: [string, any]) => (
                  <tr key={name} className={name === "Ascendant" ? "highlight-row" : ""}>
                    <td style={{ fontWeight: 700, color: PLANET_COLOR[name] }}>{name}</td>
                    <td>{pd.sign} {pd.is_vargottama && <span className="badge badge-gold" style={{ marginLeft: 4 }}>Vargottama</span>}</td>
                    <td className="mono">{pd.degree.toFixed(2)}°</td>
                    <td className="mono">H{pd.house}</td>
                    <td>
                      {pd.dignity ? (
                        <span className={`badge ${pd.dignity === "Exalted" || pd.dignity === "Own" || pd.dignity === "Moolatrikona" ? "badge-emerald" : pd.dignity === "Debilitated" || pd.dignity === "Enemy" ? "badge-vermilion" : "badge-muted"}`}>
                          {pd.dignity}
                        </span>
                      ) : "—"}
                    </td>
                    {(current.id === "D60" || current.id === "D30" || current.id === "D2") && (
                      <td style={{ fontSize: "0.78rem" }}>{pd.deity || "—"}</td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Vimshopaka Bala */}
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Vimshopaka Bala (Multi-Divisional Strength out of 20)</h3>
            <p className="card-subtitle">Weighted dignity score across Shadvarga (6), Saptavarga (7), Dashavarga (10), and Shodashvarga (16)</p>
          </div>
        </div>
        <div className="table-wrap">
          <table className="data">
            <thead>
              <tr><th>Planet</th><th>Shadvarga (6)</th><th>Saptavarga (7)</th><th>Dashavarga (10)</th><th>Shodashvarga (16)</th><th>Strength Visual</th></tr>
            </thead>
            <tbody>
              {Object.entries(chart.vargas.vimshopaka).map(([p, sc]: [string, any]) => (
                <tr key={p}>
                  <td style={{ fontWeight: 700, color: PLANET_COLOR[p] }}>{p}</td>
                  <td className="mono">{sc.Shadvarga.toFixed(2)}</td>
                  <td className="mono">{sc.Saptavarga.toFixed(2)}</td>
                  <td className="mono">{sc.Dashavarga.toFixed(2)}</td>
                  <td className="mono"><strong>{sc.Shodashvarga.toFixed(2)}</strong> / 20</td>
                  <td style={{ minWidth: 160 }}>
                    <div className="bar-track"><div className="bar-fill" style={{ width: `${(sc.Shodashvarga / 20) * 100}%` }} /></div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Compact Thumbnail Grid of Key Vargas */}
      <div className="card">
        <h3 className="card-title" style={{ marginBottom: 12 }}>All 16 Shodashvarga Overview Grid</h3>
        <div className="grid-4">
          {vList.map((v) => (
            <div
              key={v.id}
              onClick={() => setActiveId(v.id)}
              style={{
                cursor: "pointer",
                padding: 10,
                borderRadius: 10,
                border: activeId === v.id ? "2px solid var(--gold)" : "1px solid var(--border)",
                background: activeId === v.id ? "var(--gold-soft)" : "var(--bg-soft)",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.78rem", fontWeight: 700, marginBottom: 6 }}>
                <span>{v.id} · {v.name}</span>
                <span style={{ color: "var(--gold)" }}>{v.placements.Ascendant.sign.slice(0, 3)}</span>
              </div>
              <VedicChartSvg
                style={chartStyle}
                title={v.id}
                ascSignId={v.asc_sign_id}
                planetsBySign={buildChartTokensBySign(v.placements, undefined, undefined, false)}
                compact
              />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
