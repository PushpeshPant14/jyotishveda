import React, { useState } from "react";
import { Activity, Clock } from "lucide-react";
import { type BirthInput, PLANET_COLOR } from "../types";
import { CosmicOrrery } from "./CosmicOrrery";
import { GlassDatePicker } from "./GlassPickers";
import { LifeTimelineChart } from "./LifeTimelineChart";
import { getActiveDasha } from "../utils/dasha";

interface Props {
  chart: any;
  birth: BirthInput;
  refDate: string;
  onRefDateChange: (d: string) => void;
  highlightedPlanet: string | null;
  onHighlightPlanet: (p: string | null) => void;
  onInspectPlanet: (p: string) => void;
}

export const DashasTab: React.FC<Props> = ({
  chart,
  birth,
  refDate,
  onRefDateChange,
  highlightedPlanet,
  onHighlightPlanet,
  onInspectPlanet,
}) => {
  const [sys, setSys] = useState<"vimshottari" | "yogini" | "ashtottari" | "chara" | "conditional">("vimshottari");
  const [openMd, setOpenMd] = useState<string | null>(null);
  const [openAd, setOpenAd] = useState<string | null>(null);

  if (!chart.meta.birth_time_known || !chart.dashas?.vimshottari) {
    return (
      <div className="banner banner-warn">
        Dasha timelines and the Cosmic Orrery depend on exact lunar degree & birth Lagna and are withheld when birth time is unknown.
      </div>
    );
  }

  const { vimshottari, yogini, ashtottari, chara, conditional } = chart.dashas;
  const exactActive = getActiveDasha(chart, refDate);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Signature Cosmic Orrery + Life-Timeline Wave */}
      <div className="bento-hero">
        <CosmicOrrery
          chart={chart}
          birth={birth}
          selectedDate={refDate}
          onDateChange={onRefDateChange}
          highlightedPlanet={highlightedPlanet}
          onHighlightPlanet={onHighlightPlanet}
          onInspectPlanet={onInspectPlanet}
        />
        <div className="card" style={{ display: "flex", flexDirection: "column", justifyContent: "space-between", gap: 14 }}>
          <div>
            <div className="card-header">
              <div>
                <h2 className="card-title"><Activity size={17} aria-hidden="true" /> Life-Timeline Intensity Wave (Age 0–90)</h2>
                <p className="card-subtitle">Composite favorability from Dasha lord dignity, house ownership, Shadbala &amp; SAV bindus</p>
              </div>
              <div className="toolbar-group" style={{ width: "auto" }}>
                <GlassDatePicker value={refDate} onChange={onRefDateChange} compact ariaLabel="Dasha Lookup Date" />
              </div>
            </div>
            <LifeTimelineChart
              chart={chart}
              birth={birth}
              timeline={chart.insights?.timeline || []}
              selectedDate={refDate}
              onSelectDate={onRefDateChange}
            />
          </div>

          <div className="grid-2">
            <div className="stat-tile" style={{ borderColor: "var(--gold)" }}>
              <div className="stat-label">Vimshottari (120y · {chart.meta.dasha_year_days}d)</div>
              <div className="stat-val">{exactActive ? `${exactActive.md} – ${exactActive.ad}` : `${vimshottari.active.mahadasha} – ${vimshottari.active.antardasha}`}</div>
              <div className="stat-sub mono">PD: {exactActive?.pd || vimshottari.active.pratyantardasha} → {exactActive?.pdEnd || vimshottari.active.pd_end}</div>
            </div>
            <div className="stat-tile">
              <div className="stat-label">Yogini (36y)</div>
              <div className="stat-val">{yogini.active.mahadasha}</div>
              <div className="stat-sub">AD: {yogini.active.antardasha}</div>
            </div>
            <div className="stat-tile">
              <div className="stat-label">Ashtottari (108y)</div>
              <div className="stat-val">{ashtottari.active.mahadasha} – {ashtottari.active.antardasha}</div>
              <div className="stat-sub">{ashtottari.is_applicable ? "Applicable" : "Reference only"}</div>
            </div>
            <div className="stat-tile">
              <div className="stat-label">Jaimini Chara (K.N. Rao)</div>
              <div className="stat-val">{chara.active.mahadasha} – {chara.active.antardasha}</div>
              <div className="stat-sub">{chara.direction}</div>
            </div>
          </div>
        </div>
      </div>

      {/* System Switch */}
      <div className="seg" style={{ alignSelf: "flex-start" }} role="tablist" aria-label="Dasha system">
        <button type="button" role="tab" aria-selected={sys === "vimshottari"} className={sys === "vimshottari" ? "active" : ""} onClick={() => setSys("vimshottari")}>Vimshottari (MD/AD/PD)</button>
        <button type="button" role="tab" aria-selected={sys === "yogini"} className={sys === "yogini" ? "active" : ""} onClick={() => setSys("yogini")}>Yogini (36y)</button>
        <button type="button" role="tab" aria-selected={sys === "ashtottari"} className={sys === "ashtottari" ? "active" : ""} onClick={() => setSys("ashtottari")}>Ashtottari (108y)</button>
        <button type="button" role="tab" aria-selected={sys === "chara"} className={sys === "chara" ? "active" : ""} onClick={() => setSys("chara")}>Chara Dasha</button>
        <button type="button" role="tab" aria-selected={sys === "conditional"} className={sys === "conditional" ? "active" : ""} onClick={() => setSys("conditional")}>Conditional</button>
      </div>

      {sys === "vimshottari" && (
        <div className="card">
          <div className="card-header">
            <div>
              <h2 className="card-title"><Clock size={17} aria-hidden="true" /> Vimshottari Mahadasha → Antardasha → Pratyantardasha</h2>
              <p className="card-subtitle">Birth balance: {vimshottari.birth_balance.lord} ({vimshottari.birth_balance.human}) · Click any period to sync Orrery</p>
            </div>
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {vimshottari.mahadashas.map((md: any) => {
              const isActive = md.lord === (exactActive?.md || vimshottari.active.mahadasha);
              const isOpen = openMd ? openMd === md.lord : isActive;
              return (
                <div key={md.lord} style={{ border: isActive ? "1.5px solid var(--gold)" : "1px solid var(--glass-border-outer)", borderRadius: 14, overflow: "hidden" }}>
                  <button
                    type="button"
                    aria-expanded={isOpen}
                    onClick={() => { setOpenMd(isOpen ? "__none__" : md.lord); onHighlightPlanet(md.lord); }}
                    style={{
                      width: "100%", border: "none", fontFamily: "inherit", color: "inherit", textAlign: "left",
                      display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8,
                      padding: "11px 14px", cursor: "pointer",
                      background: isActive ? "var(--gold-soft)" : "var(--glass-bg-soft)",
                    }}
                  >
                    <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                      <span style={{ fontWeight: 700, color: PLANET_COLOR[md.lord] }}>{md.lord} Mahadasha</span>
                      <span className="badge badge-muted num">{md.full_years}y</span>
                      {md.is_birth_balance && <span className="badge badge-primary">Birth Balance</span>}
                      {isActive && <span className="badge badge-gold">Active</span>}
                    </div>
                    <span className="num" style={{ fontSize: "0.84rem", whiteSpace: "nowrap" }}>{md.start} → {md.end}</span>
                  </button>
                  {isOpen && (
                    <div style={{ padding: 12, display: "flex", flexDirection: "column", gap: 6 }}>
                      {md.antardashas.map((ad: any) => {
                        const key = `${md.lord}-${ad.lord}`;
                        const adActive = isActive && ad.lord === (exactActive?.ad || vimshottari.active.antardasha);
                        const adOpen = openAd ? openAd === key : adActive;
                        return (
                          <div key={key} style={{ border: "1px solid var(--glass-border-outer)", borderRadius: 10, overflow: "hidden" }}>
                            <button
                              type="button"
                              aria-expanded={adOpen}
                              onClick={() => { setOpenAd(adOpen ? "__none__" : key); onRefDateChange(ad.start); }}
                              style={{
                                width: "100%", border: "none", fontFamily: "inherit", color: "inherit", textAlign: "left",
                                display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 6, padding: "8px 11px",
                                cursor: "pointer", fontSize: "0.84rem",
                                background: adActive ? "var(--primary-soft)" : "transparent",
                              }}
                            >
                              <span><strong>{md.lord} – {ad.lord}</strong> {adActive && <span className="badge badge-emerald" style={{ marginLeft: 6 }}>Active AD</span>}</span>
                              <span className="num" style={{ whiteSpace: "nowrap" }}>{ad.start} → {ad.end}</span>
                            </button>
                            {adOpen && ad.pratyantardashas && (
                              <div style={{ padding: "8px 11px", background: "var(--glass-bg-soft)", display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(185px, 1fr))", gap: 6 }}>
                                {ad.pratyantardashas.map((pd: any) => {
                                  const pdActive = adActive && pd.lord === (exactActive?.pd || vimshottari.active.pratyantardasha);
                                  return (
                                    <button
                                      key={pd.lord + pd.start}
                                      type="button"
                                      onClick={() => onRefDateChange(pd.start)}
                                      style={{
                                        fontFamily: "inherit", color: "inherit", textAlign: "left",
                                        padding: "6px 9px", borderRadius: 8, cursor: "pointer",
                                        border: pdActive ? "1px solid var(--gold)" : "1px solid var(--glass-border-outer)",
                                        background: pdActive ? "var(--gold-soft)" : "var(--glass-bg)", fontSize: "0.78rem",
                                      }}
                                    >
                                      <strong>{pd.lord}</strong> {pdActive && "• Active"}
                                      <div className="num" style={{ color: "var(--text-muted)", whiteSpace: "nowrap" }}>{pd.start} → {pd.end}</div>
                                    </button>
                                  );
                                })}
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {sys === "yogini" && (
        <div className="card">
          <h3 className="card-title" style={{ marginBottom: 10 }}>Yogini Dasha (36-Year Cycle × 3)</h3>
          <div className="table-wrap">
            <table className="data">
              <thead><tr><th>Yogini (Lord)</th><th>Years</th><th>Start</th><th>End</th><th>Status</th></tr></thead>
              <tbody>
                {yogini.mahadashas.map((m: any, i: number) => {
                  const isAct = m.start <= refDate && refDate < m.end;
                  return (
                    <tr
                      key={i}
                      tabIndex={0}
                      className={isAct ? "highlight-row" : ""}
                      style={{ cursor: "pointer" }}
                      onClick={() => onRefDateChange(m.start)}
                      onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onRefDateChange(m.start); } }}
                    >
                      <td><strong>{m.yogini}</strong> ({m.lord})</td>
                      <td className="mono">{m.years}y</td>
                      <td className="mono">{m.start}</td>
                      <td className="mono">{m.end}</td>
                      <td>{isAct ? <span className="badge badge-gold">Active</span> : "—"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {sys === "ashtottari" && (
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Ashtottari Dasha (108 Years, excl. Ketu)</h3>
              <p className="card-subtitle">{ashtottari.applicability_reasons.join(" · ")}</p>
            </div>
            <span className={`badge ${ashtottari.is_applicable ? "badge-emerald" : "badge-muted"}`}>
              {ashtottari.is_applicable ? "Classical Conditions Met" : "Reference Only"}
            </span>
          </div>
          <div className="table-wrap">
            <table className="data">
              <thead><tr><th>Lord</th><th>Years</th><th>Start</th><th>End</th><th>Active</th></tr></thead>
              <tbody>
                {ashtottari.mahadashas.map((m: any) => {
                  const isAct = m.start <= refDate && refDate < m.end;
                  return (
                    <tr
                      key={m.lord}
                      tabIndex={0}
                      className={isAct ? "highlight-row" : ""}
                      style={{ cursor: "pointer" }}
                      onClick={() => onRefDateChange(m.start)}
                      onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onRefDateChange(m.start); } }}
                    >
                      <td style={{ fontWeight: 700, color: PLANET_COLOR[m.lord] }}>{m.lord}</td>
                      <td className="mono">{m.years}y</td>
                      <td className="mono">{m.start}</td>
                      <td className="mono">{m.end}</td>
                      <td>{isAct ? <span className="badge badge-gold">Active</span> : "—"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {sys === "chara" && (
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Jaimini Chara Dasha (K.N. Rao)</h3>
              <p className="card-subtitle">Sequence: {chara.direction} (driven by 9th sign: {chara.ninth_sign_driver})</p>
            </div>
          </div>
          <div className="table-wrap">
            <table className="data">
              <thead><tr><th>Cycle</th><th>Sign</th><th>Lord Used</th><th>Years</th><th>Start</th><th>End</th><th>Status</th></tr></thead>
              <tbody>
                {chara.mahadashas.map((m: any, i: number) => {
                  const isAct = m.start <= refDate && refDate < m.end;
                  return (
                    <tr
                      key={i}
                      tabIndex={0}
                      className={isAct ? "highlight-row" : ""}
                      style={{ cursor: "pointer" }}
                      onClick={() => onRefDateChange(m.start)}
                      onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onRefDateChange(m.start); } }}
                    >
                      <td className="mono">{m.cycle}</td>
                      <td><strong>{m.sign}</strong></td>
                      <td>{m.lord_used}</td>
                      <td className="mono">{m.years}y</td>
                      <td className="mono">{m.start}</td>
                      <td className="mono">{m.end}</td>
                      <td>{isAct ? <span className="badge badge-gold">Active</span> : "—"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {sys === "conditional" && (
        <div className="card">
          <h3 className="card-title" style={{ marginBottom: 10 }}>Conditional Nakshatra Dashas (BPHS Ch. 46)</h3>
          <div className="table-wrap">
            <table className="data">
              <thead><tr><th>Dasha System</th><th>Applies?</th><th>Classical Trigger Rule</th></tr></thead>
              <tbody>
                {conditional.map((c: any) => (
                  <tr key={c.name}>
                    <td style={{ fontWeight: 700 }}>{c.name}</td>
                    <td>{c.applicable ? <span className="badge badge-emerald">Applicable</span> : <span className="badge badge-muted">No</span>}</td>
                    <td>{c.condition}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
