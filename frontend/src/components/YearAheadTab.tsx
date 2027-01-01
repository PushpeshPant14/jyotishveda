import React, { useCallback, useEffect, useState } from "react";
import { Calendar, ChevronLeft, ChevronRight, RefreshCw } from "lucide-react";
import { API_BASE, type BirthInput, type ChartStyle, PLANET_COLOR, formatShortDateTime } from "../types";
import { buildChartTokensBySign } from "../utils/chartTokens";
import { VedicChartSvg } from "./VedicChartSvg";

interface Props {
  chart: any;
  birth: BirthInput;
  chartStyle: ChartStyle;
}

export const YearAheadTab: React.FC<Props> = ({ chart, birth, chartStyle }) => {
  const [targetYear, setTargetYear] = useState(() => new Date().getFullYear());
  const [varsha, setVarsha] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const load = useCallback((yr: number, signal?: AbortSignal) => {
    if (!chart.meta.birth_time_known) return;
    fetch(`${API_BASE}/api/varshaphala`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ birth, target_year: yr }),
      signal,
    })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (d) setVarsha(d); })
      .catch(() => {})
      .finally(() => { if (!signal?.aborted) setLoading(false); });
  }, [birth, chart.meta.birth_time_known]);

  useEffect(() => {
    if (!chart.meta.birth_time_known) return;
    const ctrl = new AbortController();
    load(targetYear, ctrl.signal);
    return () => ctrl.abort();
  }, [chart.meta.birth_time_known, load, targetYear]);

  if (!chart.meta.birth_time_known) {
    return <div className="banner banner-warn">Exact birth time is required to compute the Solar Return (Varsha Pravesh) chart and Muntha.</div>;
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title"><Calendar size={18} style={{ color: "var(--gold)" }} /> Year Ahead — Solar Return (Varshaphala)</h3>
            <p className="card-subtitle">Exact sidereal Solar Return timestamp, Muntha, Varshesh, Tajika Yogas & 12-Month Mudda Dasha highlights</p>
          </div>
          <div className="toolbar-group" style={{ width: "auto" }}>
            <button className="btn btn-sm" aria-label="Previous year" onClick={() => setTargetYear((y) => y - 1)}><ChevronLeft size={14} /></button>
            <input className="input mono" aria-label="Target solar return year" type="number" min={1200} max={2400} value={targetYear} onChange={(e) => setTargetYear(Number(e.target.value))} style={{ width: 88, textAlign: "center" }} />
            <button className="btn btn-sm" aria-label="Next year" onClick={() => setTargetYear((y) => y + 1)}><ChevronRight size={14} /></button>
            <button className="btn btn-primary btn-sm" onClick={() => { setLoading(true); load(targetYear); }} disabled={loading}>
              <RefreshCw size={13} /> {loading ? "Loading…" : "Recalc"}
            </button>
          </div>
        </div>

        {varsha && (
          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <div className="grid-4">
              <div className="stat-tile">
                <div className="stat-label">Varsha Pravesh (Solar Return)</div>
                <div className="stat-val mono" style={{ fontSize: "0.86rem" }}>{formatShortDateTime(varsha.solar_return_local)}</div>
                <div className="stat-sub mono">Precision: {varsha.precision_arcsec}″</div>
              </div>
              <div className="stat-tile">
                <div className="stat-label">Varsha Lagna</div>
                <div className="stat-val">{varsha.ascendant.sign}</div>
                <div className="stat-sub mono">{varsha.ascendant.dms}</div>
              </div>
              <div className="stat-tile">
                <div className="stat-label">Muntha (Age {varsha.age_starting})</div>
                <div className="stat-val">{varsha.muntha.sign} (H{varsha.muntha.house})</div>
                <div className="stat-sub">Lord: {varsha.muntha.lord}</div>
              </div>
              <div className="stat-tile" style={{ borderColor: "var(--gold)" }}>
                <div className="stat-label">Varshesh (Lord of Year)</div>
                <div className="stat-val" style={{ color: "var(--gold)" }}>{varsha.varsheshwara.lord}</div>
                <div className="stat-sub">Pool: {varsha.varsheshwara.candidates.join(", ")}</div>
              </div>
            </div>

            {/* 12-Month Mudda Dasha Calendar: Top 3 Opportunity & Top 2 Caution */}
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8, marginBottom: 10 }}>
                <h4 style={{ margin: 0, fontSize: "0.92rem", color: "var(--primary)" }}>Mudda Dasha Annual Calendar</h4>
                <div style={{ display: "flex", gap: 6 }}>
                  <span className="badge badge-emerald">Top 3 Opportunity</span>
                  <span className="badge badge-vermilion">Top 2 Caution</span>
                </div>
              </div>
              <div className="grid-3">
                {varsha.mudda_dasha.map((m: any) => {
                  const isOpp = m.tag === "Opportunity";
                  const isCaut = m.tag === "Caution";
                  return (
                    <div
                      key={m.lord}
                      className="stat-tile"
                      style={{
                        borderColor: isOpp ? "var(--emerald)" : isCaut ? "var(--vermilion)" : undefined,
                        background: isOpp ? "var(--emerald-soft)" : isCaut ? "var(--vermilion-soft)" : "var(--glass-bg-soft)",
                      }}
                    >
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <strong style={{ color: PLANET_COLOR[m.lord] }}>{m.lord} ({m.days}d)</strong>
                        <span className={`badge ${isOpp ? "badge-emerald" : isCaut ? "badge-vermilion" : "badge-muted"} mono`}>
                          {m.tag} · {m.score}
                        </span>
                      </div>
                      <div className="mono" style={{ fontSize: "0.75rem", marginTop: 4 }}>{m.start} → {m.end}</div>
                      <div className="stat-sub">Activated Varsha House: H{m.house}</div>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="grid-2">
              <VedicChartSvg
                style={chartStyle}
                title={`Varsha ${varsha.target_year}`}
                subtitle={`Muntha: ${varsha.muntha.sign}`}
                ascSignId={varsha.ascendant.sign_id}
                planetsBySign={buildChartTokensBySign({ ...varsha.planets, Ascendant: varsha.ascendant })}
              />
              <div>
                <h4 style={{ margin: "0 0 8px", fontSize: "0.9rem" }}>Active Tajika Yogas (Ithasala / Eshrafa)</h4>
                <div className="table-wrap" style={{ maxHeight: 340, overflowY: "auto" }}>
                  <table className="data">
                    <thead><tr><th>Pair</th><th>Aspect</th><th>Orb</th><th>Yoga</th></tr></thead>
                    <tbody>
                      {varsha.tajika_yogas.map((y: any, i: number) => (
                        <tr key={i}>
                          <td><strong>{y.planet_a}–{y.planet_b}</strong></td>
                          <td>{y.aspect}</td>
                          <td className="mono">{y.orb}°</td>
                          <td><span className={`badge ${y.nature === "Favorable" ? "badge-emerald" : "badge-vermilion"}`}>{y.yoga}</span></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
