import React, { useState } from "react";
import { RefreshCw } from "lucide-react";
import { API_BASE, type BirthInput, type ChartStyle, PLANET_COLOR, formatShortDateTime } from "../types";
import { buildChartTokensBySign } from "../utils/chartTokens";
import { VedicChartSvg } from "./VedicChartSvg";

interface Props {
  chart: any;
  birth: BirthInput;
  chartStyle: ChartStyle;
}

export const TraditionsTab: React.FC<Props> = ({ chart, birth, chartStyle }) => {
  const [sub, setSub] = useState<"nadi" | "tajika" | "lalkitab">("tajika");
  const [targetYear, setTargetYear] = useState(2027);
  const [varsha, setVarsha] = useState<any>(null);
  const [loadingV, setLoadingV] = useState(false);

  const loadVarsha = async () => {
    setLoadingV(true);
    try {
      const r = await fetch(`${API_BASE}/api/varshaphala`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ birth, target_year: targetYear }),
      });
      if (r.ok) setVarsha(await r.json());
    } finally {
      setLoadingV(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
      <div className="seg" style={{ alignSelf: "flex-start" }}>
        <button className={sub === "tajika" ? "active" : ""} onClick={() => setSub("tajika")}>Tajika / Varshaphala (Annual)</button>
        <button className={sub === "nadi" ? "active" : ""} onClick={() => setSub("nadi")}>Bhrigu Nadi & BCP</button>
        <button className={sub === "lalkitab" ? "active" : ""} onClick={() => setSub("lalkitab")}>Lal Kitab (Pakka Ghar)</button>
      </div>

      {/* TAJIKA / VARSHAPHALA */}
      {sub === "tajika" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title">Tajika Varshaphala (Annual Solar Return)</h3>
                <p className="card-subtitle">Exact sidereal solar return moment (&lt;0.01″ precision), Muntha, Varsheshwara, Mudda Dasha, Sahams & Tajika Yogas</p>
              </div>
              <div className="toolbar-group">
                <input className="input mono" type="number" min={1200} max={2400} value={targetYear} onChange={(e) => setTargetYear(Number(e.target.value))} style={{ width: 92 }} />
                <button className="btn btn-primary btn-sm" onClick={loadVarsha} disabled={loadingV || !chart.meta.birth_time_known}>
                  <RefreshCw size={13} /> {loadingV ? "Computing..." : "Cast Year Chart"}
                </button>
              </div>
            </div>
            {!chart.meta.birth_time_known && (
              <div className="banner banner-warn">Exact birth time is required for Varshaphala Lagna and Muntha calculations.</div>
            )}
            {varsha && (
              <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
                <div className="grid-4">
                  <div className="stat-tile">
                    <div className="stat-label">Solar Return Moment</div>
                    <div className="stat-val mono" style={{ fontSize: "0.86rem" }}>{formatShortDateTime(varsha.solar_return_local)}</div>
                    <div className="stat-sub mono">Error: {varsha.precision_arcsec}″</div>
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
                    <div className="stat-label">Varsheshwara (Year Lord)</div>
                    <div className="stat-val" style={{ color: "var(--gold)" }}>{varsha.varsheshwara.lord}</div>
                    <div className="stat-sub">Candidates: {varsha.varsheshwara.candidates.join(", ")}</div>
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
                    <h4 style={{ margin: "0 0 8px", fontSize: "0.9rem" }}>Mudda Dasha (1-Year Compressed Vimshottari)</h4>
                    <div className="table-wrap">
                      <table className="data">
                        <thead><tr><th>Lord</th><th>Days</th><th>Start</th><th>End</th></tr></thead>
                        <tbody>
                          {varsha.mudda_dasha.map((m: any) => (
                            <tr key={m.lord}>
                              <td style={{ fontWeight: 700, color: PLANET_COLOR[m.lord] }}>{m.lord}</td>
                              <td className="mono">{m.days}d</td>
                              <td className="mono">{m.start}</td>
                              <td className="mono">{m.end}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>

                <div className="grid-2">
                  <div>
                    <h4 style={{ margin: "0 0 8px", fontSize: "0.9rem" }}>Key Sahams (Annual Arabic/Tajika Lots)</h4>
                    <div className="table-wrap">
                      <table className="data">
                        <thead><tr><th>Saham</th><th>Sign</th><th>Deg</th><th>House</th></tr></thead>
                        <tbody>
                          {Object.entries(varsha.sahams).map(([k, v]: [string, any]) => (
                            <tr key={k}><td style={{ fontWeight: 600 }}>{k}</td><td>{v.sign}</td><td className="mono">{v.degree}°</td><td className="mono">H{v.house}</td></tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                  <div>
                    <h4 style={{ margin: "0 0 8px", fontSize: "0.9rem" }}>Tajika Yogas (Ithasala / Eshrafa Aspects)</h4>
                    <div className="table-wrap">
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
      )}

      {/* BHRIGU NADI */}
      {sub === "nadi" && chart.bhrigu_nadi && (
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div className="banner banner-info">{chart.bhrigu_nadi.tradition_note}</div>
          <div className="card">
            <h3 className="card-title" style={{ marginBottom: 12 }}>Directional Trine Planetary Chains (Nadi 1-5-9 Linkages)</h3>
            <div className="grid-2">
              {chart.bhrigu_nadi.trine_groups.map((g: any) => (
                <div key={g.direction} className="stat-tile">
                  <div className="stat-label">{g.direction} · {g.signs.join(" / ")}</div>
                  <div className="stat-val" style={{ fontSize: "0.92rem", margin: "5px 0" }}>{g.chain}</div>
                  <div style={{ display: "flex", flexDirection: "column", gap: 3 }}>
                    {g.planets_by_degree.map((p: any) => (
                      <div key={p.planet} style={{ fontSize: "0.76rem", color: "var(--text-muted)" }}>
                        <strong style={{ color: PLANET_COLOR[p.planet] }}>{p.planet}</strong> ({p.sign} {p.dms}) — {p.karaka}
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card">
            <h3 className="card-title" style={{ marginBottom: 10 }}>Karaka Linkage Matrix (1-5-9 / 2-12 / 7th)</h3>
            <div className="table-wrap">
              <table className="data">
                <thead><tr><th>Karaka Planet</th><th>Nadi Role</th><th>Sign (Deg)</th><th>Trine (1-5-9)</th><th>Adjacent (2-12)</th><th>Opposite (7th)</th></tr></thead>
                <tbody>
                  {chart.bhrigu_nadi.karaka_links.map((k: any) => (
                    <tr key={k.karaka_planet}>
                      <td style={{ fontWeight: 700, color: PLANET_COLOR[k.karaka_planet] }}>{k.karaka_planet}</td>
                      <td>{k.role}</td>
                      <td className="mono">{k.sign} {k.degree}°</td>
                      <td>{k.trine_1_5_9.join(", ") || "—"}</td>
                      <td>{k.adjacent_2_12.join(", ") || "—"}</td>
                      <td>{k.opposite_7.join(", ") || "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {chart.bhrigu_nadi.bcp_cycles?.length > 0 && (
            <div className="card">
              <h3 className="card-title" style={{ marginBottom: 10 }}>Bhrigu Chakra Paddhati (BCP Year-by-Year Activation)</h3>
              <div className="table-wrap" style={{ maxHeight: 360, overflowY: "auto" }}>
                <table className="data">
                  <thead><tr><th>Age</th><th>Active House</th><th>Sign (Lord)</th><th>Occupants</th><th>Theme</th></tr></thead>
                  <tbody>
                    {chart.bhrigu_nadi.bcp_cycles.map((b: any) => (
                      <tr key={b.age}>
                        <td className="mono"><strong>{b.age}</strong></td>
                        <td className="mono">H{b.house}</td>
                        <td>{b.sign} ({b.lord})</td>
                        <td>{b.occupants.join(", ") || "—"}</td>
                        <td style={{ fontSize: "0.76rem", color: "var(--text-muted)" }}>{b.theme}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* LAL KITAB */}
      {sub === "lalkitab" && (
        chart.lal_kitab ? (
          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <div className="banner banner-info">{chart.lal_kitab.tradition_note}</div>
            <div className="grid-2">
              <div className="card">
                <h3 className="card-title" style={{ marginBottom: 10 }}>Lal Kitab Fixed Kundli (Aries = House 1)</h3>
                <VedicChartSvg
                  style="north"
                  title="Lal Kitab"
                  subtitle="Fixed Houses"
                  ascSignId={0}
                  planetsBySign={(() => {
                    const m: Record<number, any[]> = {};
                    for (let i = 0; i < 12; i++) m[i] = [];
                    chart.lal_kitab.planets.forEach((p: any) => {
                      m[p.house - 1].push({ label: p.planet.slice(0, 2), color: PLANET_COLOR[p.planet] });
                    });
                    return m;
                  })()}
                />
              </div>
              <div className="card">
                <h3 className="card-title" style={{ marginBottom: 10 }}>Pakka Ghar Status & Enemy Alerts</h3>
                <div className="table-wrap">
                  <table className="data">
                    <thead><tr><th>Planet</th><th>H</th><th>Pakka Ghar</th><th>Status</th><th>Enemy Co-tenants</th></tr></thead>
                    <tbody>
                      {chart.lal_kitab.planets.map((p: any) => (
                        <tr key={p.planet}>
                          <td style={{ fontWeight: 700, color: PLANET_COLOR[p.planet] }}>{p.planet}</td>
                          <td className="mono">H{p.house}</td>
                          <td className="mono">{p.pakka_ghar.join(", ")}</td>
                          <td><span className={`badge ${p.status.includes("Exalt") || p.status.includes("Pakka") ? "badge-emerald" : p.status.includes("Debil") ? "badge-vermilion" : "badge-muted"}`}>{p.status}</span></td>
                          <td>{p.enemies_in_same_house.join(", ") || "—"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <div style={{ marginTop: 12, fontSize: "0.8rem" }}>
                  <strong>Sleeping Houses (empty & opposite empty):</strong> {chart.lal_kitab.sleeping_houses.length ? chart.lal_kitab.sleeping_houses.map((x: number) => `H${x}`).join(", ") : "None"}
                </div>
              </div>
            </div>
            <div className="card">
              <h3 className="card-title" style={{ marginBottom: 10 }}>Rina (Karmic Debt) Rule Indicators</h3>
              {chart.lal_kitab.rina_indicators.length === 0 ? (
                <div className="banner banner-info">None of the simplified classical Rina indicators triggered.</div>
              ) : (
                <div className="grid-2">
                  {chart.lal_kitab.rina_indicators.map((r: any) => (
                    <div key={r.name} className="stat-tile">
                      <div className="stat-val" style={{ fontSize: "0.9rem" }}>{r.name}</div>
                      <div className="stat-sub">{r.trigger}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        ) : (
          <div className="banner banner-warn">Lal Kitab Kundli requires an exact birth time to assign houses.</div>
        )
      )}
    </div>
  );
};
