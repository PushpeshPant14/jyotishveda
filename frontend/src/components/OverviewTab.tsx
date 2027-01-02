import React, { useEffect, useMemo, useState } from "react";
import { AlertTriangle, ArrowRight, CheckCircle2, Compass, Sparkles, Sun } from "lucide-react";
import {
  API_BASE,
  type BirthInput,
  type ChartStyle,
  PLANET_COLOR,
  type ReadingDepth,
  SIGN_NAMES,
  formatShortTime,
} from "../types";
import { buildChartTokensBySign } from "../utils/chartTokens";
import { CosmicOrrery } from "./CosmicOrrery";
import { ExplainTerm } from "./ExplainTerm";
import { SensitivitySlider } from "./SensitivitySlider";
import { VedicChartSvg } from "./VedicChartSvg";
import { getActiveDasha, getTodayIso } from "../utils/dasha";

interface Props {
  chart: any;
  birth: BirthInput;
  chartStyle: ChartStyle;
  readingDepth: ReadingDepth;
  highlightedPlanet: string | null;
  onHighlightPlanet: (p: string | null) => void;
  onInspectPlanet: (p: string) => void;
  orreryDate: string;
  onOrreryDateChange: (iso: string) => void;
  onJumpToDashas: () => void;
  onJumpToPlaybook: () => void;
  onJumpToToday: () => void;
  onExportPdf?: (moduleId: string) => void;
}

function progressPct(startIso: string, curIso: string, endIso: string): number {
  if (!startIso || !endIso) return 0;
  const s = new Date(startIso + "T12:00:00Z").getTime();
  const c = new Date(curIso + "T12:00:00Z").getTime();
  const e = new Date(endIso + "T12:00:00Z").getTime();
  if (e <= s) return 0;
  return Math.max(0, Math.min(100, Math.round(((c - s) / (e - s)) * 100)));
}

const ScoreRing: React.FC<{ score: number; label?: string }> = ({ score, label }) => {
  const r = 24;
  const c = 2 * Math.PI * r;
  const offset = c * (1 - score / 100);
  // Calm non-alarming palette: never use threatening red for low ease indices!
  const col =
    score >= 76 ? "var(--emerald)"
    : score >= 62 ? "var(--gold-bright)"
    : score >= 48 ? "var(--accent-sky)"
    : "var(--amber)";
  return (
    <svg
      width="60"
      height="60"
      viewBox="0 0 60 60"
      style={{ flexShrink: 0 }}
      role="img"
      aria-label={label ? `${label} ease index ${score}` : `Ease index ${score}`}
    >
      <circle cx="30" cy="30" r={r} fill="none" stroke="var(--glass-border-outer)" strokeWidth="5" />
      <circle
        cx="30"
        cy="30"
        r={r}
        fill="none"
        stroke={col}
        strokeWidth="5"
        strokeLinecap="round"
        strokeDasharray={c}
        strokeDashoffset={offset}
        transform="rotate(-90 30 30)"
        style={{ transition: "stroke-dashoffset 0.55s cubic-bezier(0.22,1,0.36,1)" }}
      />
      <text x="30" y="31" textAnchor="middle" dominantBaseline="middle" fontSize="14" fontWeight="700" fill="var(--text)" className="num">
        {score}
      </text>
    </svg>
  );
};

export const OverviewTab: React.FC<Props> = ({
  chart,
  birth,
  chartStyle,
  readingDepth,
  highlightedPlanet,
  onHighlightPlanet,
  onInspectPlanet,
  orreryDate,
  onOrreryDateChange,
  onJumpToDashas,
  onJumpToPlaybook,
  onJumpToToday,
  onExportPdf,
}) => {
  const [selectedSign, setSelectedSign] = useState<number | null>(null);
  const [showSens, setShowSens] = useState(false);
  const [expandedDomain, setExpandedDomain] = useState<string | null>(null);
  const [todayStrip, setTodayStrip] = useState<any>(null);

  useEffect(() => {
    let active = true;
    fetch(`${API_BASE}/api/daily_weather`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ birth, date_iso: getTodayIso() }),
    })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (active) setTodayStrip(d);
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [birth]);

  const { meta, panchanga, planets, houses, states, vargas, shadbala, upagrahas_lagnas, ashtakavarga, insights, playbook } = chart;
  const known = meta.birth_time_known;
  const syncedDasha = getActiveDasha(chart, orreryDate);
  const adPct = syncedDasha ? progressPct(syncedDasha.adStart, orreryDate, syncedDasha.adEnd) : 0;

  const summaryItems: any[] = insights?.executive_summary || [];
  const strengthItem = summaryItems.find((x) => /strength/i.test(x.tag)) || summaryItems[2];
  const watchItem = summaryItems.find((x) => /watch|focus|caution|growth/i.test(x.tag)) || summaryItems[3];
  const peakWindow = todayStrip?.muhurta_blocks?.find((b: any) => b.tier === "Peak");

  const d1Tokens = useMemo(() => {
    const d1Placements: Record<string, any> = { ...planets };
    if (known && houses?.ascendant) d1Placements["Ascendant"] = houses.ascendant;
    return buildChartTokensBySign(d1Placements, states, vargas?.special_flags, known);
  }, [planets, houses, states, vargas?.special_flags, known]);

  const savBadges = useMemo(() => {
    const out: Record<number, string> = {};
    if (ashtakavarga?.sav) ashtakavarga.sav.forEach((v: number, idx: number) => { out[idx] = `${v}`; });
    return out;
  }, [ashtakavarga]);

  const d9Tokens = useMemo(
    () => (vargas?.vargas?.D9 ? buildChartTokensBySign(vargas.vargas.D9.placements, undefined, undefined, true) : {}),
    [vargas],
  );

  const shiftedPlanets = useMemo(
    () => Object.values(planets).filter((p: any) => p.chalit_shifted) as any[],
    [planets],
  );

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
      {/* Warnings Banner */}
      {meta.warnings?.length > 0 && (
        <div className="banner banner-warn">
          <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
          <div>
            <strong>Calculation Notes & Guards</strong>
            <ul style={{ margin: "4px 0 0", paddingLeft: 18 }}>
              {meta.warnings.map((w: string, i: number) => <li key={i}>{w}</li>)}
            </ul>
          </div>
        </div>
      )}

      {/* 1. FULL-WIDTH EDITORIAL HERO SPOTLIGHT (Core Identity + Active Chapter + Today's Energy) */}
      <section className="card hero-spotlight" aria-label="Chart Identity and Current Life Chapter">
        <div className="hero-spotlight-top">
          <div style={{ maxWidth: "68ch", minWidth: 0 }}>
            <h1 className="hero-display">
              {known && houses
                ? `${houses.ascendant.sign} Rising · ${planets.Moon.sign} Moon`
                : `${planets.Moon.sign} Moon · Sign Reference`}
            </h1>

            <div className="hero-chapter-sub">
              {known && syncedDasha ? (
                <>
                  <strong style={{ color: "var(--text)" }}>
                    {syncedDasha.md}–{syncedDasha.ad} Season
                  </strong>
                  <span className="meta-sep" style={{ margin: "0 8px" }}>·</span>
                  <span>{syncedDasha.pd} PD</span>
                </>
              ) : (
                "Confirm exact birth time to unlock Ascendant, Dasha timing, and the live Orrery"
              )}
            </div>

            {/* Clean Passive Metadata Line — NO pill clutter */}
            <div className="meta-row" style={{ marginTop: 10 }}>
              {known && houses && (
                <>
                  <span className="meta-item">
                    <ExplainTerm term="Lagna" label={`Lagna: ${houses.ascendant.sign}`} context={`${houses.ascendant.sign} at ${houses.ascendant.dms} (${houses.ascendant.nakshatra})`} />
                  </span>
                  <span className="meta-sep">·</span>
                </>
              )}
              <span className="meta-item">
                <ExplainTerm term="Nakshatra" label={planets.Moon.nakshatra} context={`${planets.Moon.sign} P${planets.Moon.pada}`} />
              </span>
              <span className="meta-sep">·</span>
              <span className="meta-item">{panchanga.tithi.name}</span>
              <span className="meta-sep">·</span>
              <span className="meta-item">{panchanga.vara.name}</span>
              <span className="meta-sep">·</span>
              <span className="meta-item num" style={{ whiteSpace: "nowrap" }}>
                Rise {formatShortTime(panchanga.sun_times.sunrise)} / Set {formatShortTime(panchanga.sun_times.sunset)}
              </span>
              {ashtakavarga && (
                <>
                  <span className="meta-sep">·</span>
                  <span className="meta-item num">
                    <ExplainTerm term="SAV Bindus" label={`SAV ${ashtakavarga.sav_total} (fixed sum)`} context="337 is a mathematical sum invariant across all 12 signs (average ~28/house), not a grade out of 337." />
                  </span>
                </>
              )}
            </div>
          </div>

          <div className="toolbar-group no-print" style={{ alignItems: "center" }}>
            {todayStrip && (
              <button type="button" className="hero-today-inline" onClick={onJumpToToday} title="Open Today's Weather & Muhurta Windows">
                <Sun size={15} style={{ color: "var(--accent-sky)" }} aria-hidden="true" />
                <span className="num">
                  Today <strong style={{ color: "var(--primary)" }}>{todayStrip.daily_score}/100</strong>
                </span>
                {peakWindow && (
                  <>
                    <span className="meta-sep">·</span>
                    <span className="num" style={{ color: "var(--accent-sky)", whiteSpace: "nowrap" }}>
                      {peakWindow.label || "Peak Window"} {peakWindow.start}–{peakWindow.end}
                    </span>
                  </>
                )}
              </button>
            )}
            {known && (
              <button type="button" className="btn btn-sm" onClick={() => setShowSens((v) => !v)}>
                ±15m check
              </button>
            )}
            {onExportPdf && (
              <button type="button" className="btn btn-sm" onClick={() => onExportPdf("overview")}>
                Export PDF
              </button>
            )}
          </div>
        </div>

        {/* Antardasha Progress Bar */}
        {known && syncedDasha && (
          <div className="hero-progress-wrap">
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 12, flexWrap: "wrap", fontSize: "0.8125rem" }}>
                <span style={{ color: "var(--text-muted)" }}>
                  <strong style={{ color: "var(--text)" }}>{syncedDasha.ad} Antardasha</strong> progress ({adPct}% elapsed on{" "}
                  <span className="num" style={{ whiteSpace: "nowrap" }}>{orreryDate}</span>)
                </span>
                <span className="num" style={{ color: "var(--text-faint)", whiteSpace: "nowrap" }}>
                  {syncedDasha.adStart} → {syncedDasha.adEnd}
                </span>
              </div>
              <div className="ad-progress-track" role="progressbar" aria-valuenow={adPct} aria-valuemin={0} aria-valuemax={100} aria-label="Current Antardasha progress">
                <div className="ad-progress-fill" style={{ width: `${adPct}%` }} />
              </div>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
              <span className="num" style={{ fontSize: "0.8125rem", color: "var(--text-faint)", whiteSpace: "nowrap" }}>
                {syncedDasha.md} MD: {syncedDasha.mdStart} → {syncedDasha.mdEnd}
              </span>
              <button type="button" className="btn btn-sm btn-primary no-print" onClick={onJumpToDashas}>
                <Compass size={14} aria-hidden="true" /> Open Timeline
              </button>
            </div>
          </div>
        )}
      </section>

      {/* Collapsible ±15 Min Birth Time Sensitivity */}
      <SensitivitySlider birth={birth} visible={showSens} />

      {/* 2. MAIN ASYMMETRIC STAGE: Sage/Amber Reading Cards | Jewel Midnight-Indigo Orrery */}
      <div className="bento-hero">
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {strengthItem && (
            <article className="card insight-card insight-accent-sage">
              <div style={{ fontSize: "0.8125rem", fontWeight: 650, color: "var(--emerald)" }}>
                Biggest Strength · What Supports You
              </div>
              <h2 className="card-title" style={{ fontSize: "1.22rem" }}>{strengthItem.title}</h2>
              <p className="insight-prose">
                {readingDepth === "scholar" ? strengthItem.scholar : strengthItem.plain}
              </p>
              {readingDepth === "balanced" && (
                <div className="insight-basis"><strong>Calculation basis:</strong> {strengthItem.scholar}</div>
              )}
              {readingDepth === "plain" && (
                <details style={{ marginTop: 6, fontSize: "0.8125rem", color: "var(--text-faint)" }}>
                  <summary style={{ cursor: "pointer", fontWeight: 600 }}>Why am I seeing this?</summary>
                  <div style={{ marginTop: 4 }}>{strengthItem.scholar}</div>
                </details>
              )}
            </article>
          )}

          {watchItem && (
            <article className="card insight-card insight-accent-amber">
              <div style={{ fontSize: "0.8125rem", fontWeight: 650, color: "var(--amber)" }}>
                Watch-Out & Balance · Where Patience Helps
              </div>
              <h2 className="card-title" style={{ fontSize: "1.22rem" }}>{watchItem.title}</h2>
              <p className="insight-prose">
                {readingDepth === "scholar" ? watchItem.scholar : watchItem.plain}
              </p>
              {readingDepth === "balanced" && (
                <div className="insight-basis"><strong>Calculation basis:</strong> {watchItem.scholar}</div>
              )}
              {readingDepth === "plain" && (
                <details style={{ marginTop: 6, fontSize: "0.8125rem", color: "var(--text-faint)" }}>
                  <summary style={{ cursor: "pointer", fontWeight: 600 }}>Why am I seeing this?</summary>
                  <div style={{ marginTop: 4 }}>{watchItem.scholar}</div>
                </details>
              )}
            </article>
          )}

          {/* Top 3 Playbook Priorities */}
          {known && playbook?.available && playbook.teaser_top_3?.length > 0 && (
            <section className="card" style={{ padding: "20px 24px" }}>
              <div className="card-header" style={{ marginBottom: 12 }}>
                <div>
                  <h2 className="card-title" style={{ fontSize: "1.12rem" }}>Playbook Priorities</h2>
                  <p className="card-subtitle">Three high-leverage moves for this Dasha cycle</p>
                </div>
                <button type="button" className="btn btn-sm no-print" onClick={onJumpToPlaybook}>
                  Open Playbook <ArrowRight size={13} aria-hidden="true" />
                </button>
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                {playbook.teaser_top_3.map((t: any, i: number) => (
                  <button
                    key={i}
                    type="button"
                    className="stat-tile tile-btn"
                    onClick={onJumpToPlaybook}
                    style={{ display: "flex", alignItems: "flex-start", gap: 12 }}
                  >
                    <span className={`badge ${t.type === "Do" ? "badge-emerald" : t.type === "Avoid" ? "badge-vermilion" : "badge-gold"}`} style={{ marginTop: 2 }}>
                      {t.type}
                    </span>
                    <div style={{ minWidth: 0 }}>
                      <div style={{ fontWeight: 650, fontSize: "0.9375rem", color: "var(--text)" }}>{t.text}</div>
                      <div style={{ fontSize: "0.8125rem", color: "var(--text-faint)", marginTop: 2 }}>{t.basis}</div>
                    </div>
                  </button>
                ))}
              </div>
            </section>
          )}
        </div>

        {/* Right Anchor: Deep Midnight-Indigo Astrolabe Orrery */}
        <div>
          {known ? (
            <CosmicOrrery
              chart={chart}
              birth={birth}
              selectedDate={orreryDate}
              onDateChange={onOrreryDateChange}
              highlightedPlanet={highlightedPlanet}
              onHighlightPlanet={onHighlightPlanet}
              onInspectPlanet={onInspectPlanet}
              compact
            />
          ) : (
            <div className="card banner banner-info">Exact birth time unlocks the interactive Dasha Planetary Orrery.</div>
          )}
        </div>
      </div>

      {/* 3. Life-Domain Scorecards + Full Multi-House Blueprints */}
      {known && insights?.life_domains?.length > 0 && (
        <section className="card">
          <div className="card-header">
            <div>
              <h2 className="card-title">Life-Domain Blueprints</h2>
              <p className="card-subtitle">
                Natural ease index — <strong>not exam grades or fate</strong>. Lower scores simply highlight areas built through steady habits &amp; timing. Select any card for its full multi-house blueprint.
              </p>
            </div>
          </div>
          <div className="grid-5">
            {insights.life_domains.map((dom: any) => {
              const isOpen = expandedDomain === dom.id;
              const bp = dom.blueprint;
              const ratingCol =
                dom.score >= 76 ? "var(--emerald)"
                : dom.score >= 62 ? "var(--gold)"
                : dom.score >= 48 ? "var(--accent-sky)"
                : "var(--amber)";
              return (
                <button
                  key={dom.id}
                  type="button"
                  onClick={() => setExpandedDomain(isOpen ? null : dom.id)}
                  aria-expanded={isOpen}
                  className="stat-tile tile-btn"
                  style={{
                    borderColor: isOpen ? "var(--gold)" : undefined,
                    display: "flex",
                    flexDirection: "column",
                    gap: 9,
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8 }}>
                    <ScoreRing score={dom.score} label={dom.domain} />
                    <div style={{ textAlign: "right", minWidth: 0 }}>
                      <div style={{ fontSize: "0.75rem", fontWeight: 700, color: ratingCol }}>{dom.rating}</div>
                      <div style={{ fontWeight: 700, fontSize: "0.9375rem", color: "var(--text)" }}>{dom.domain}</div>
                      <div className="num" style={{ fontSize: "0.75rem", color: "var(--text-faint)" }}>
                        House {dom.house}{dom.sign ? ` · ${dom.sign}` : ""}
                      </div>
                    </div>
                  </div>
                  <div style={{ fontSize: "0.84rem", color: "var(--text-muted)", lineHeight: 1.5 }}>
                    {readingDepth === "scholar" ? dom.summary_scholar : dom.summary_plain}
                  </div>
                  {bp && (
                    <div style={{ marginTop: "auto", paddingTop: 6, borderTop: "1px solid var(--glass-border-outer)", display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6, fontSize: "0.75rem" }}>
                      <span style={{ color: "var(--text-faint)" }}>Full blueprint</span>
                      <span className="num" style={{ fontWeight: 700, color: bp.full_score >= dom.score + 5 ? "var(--emerald)" : "var(--primary)" }}>
                        {bp.full_score} · {bp.full_rating}
                      </span>
                    </div>
                  )}
                </button>
              );
            })}
          </div>

          {expandedDomain &&
            (() => {
              const dom = insights.life_domains.find((d: any) => d.id === expandedDomain);
              if (!dom) return null;
              const bp = dom.blueprint;
              return (
                <div style={{ marginTop: 16, padding: 22, borderRadius: 16, background: "var(--glass-bg-soft)", border: "1px solid var(--gold)", animation: "fadeSlide 0.24s var(--spring)", display: "flex", flexDirection: "column", gap: 16 }}>
                  {/* Header: Narrow Single-House Index vs Full Multi-House Blueprint */}
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: 14 }}>
                    <div>
                      <h3 style={{ fontSize: "1.12rem", color: "var(--primary)", margin: 0 }}>
                        {dom.domain} — Complete Blueprint
                      </h3>
                      <p style={{ margin: "4px 0 0", fontSize: "0.84rem", color: "var(--text-muted)", maxWidth: "70ch" }}>
                        {bp?.scope_label || `House ${dom.house} breakdown`} · Not a fixed grade — timing and steady habits shift how smoothly it expresses.
                      </p>
                    </div>
                    <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
                      <div className="stat-tile" style={{ padding: "7px 12px" }}>
                        <div style={{ fontSize: "0.75rem", color: "var(--text-faint)" }}>{bp?.narrow_label || `House ${dom.house} index`}</div>
                        <div className="num" style={{ fontWeight: 700, fontSize: "0.95rem", color: "var(--primary)" }}>
                          {dom.score} · {dom.rating}
                        </div>
                      </div>
                      {bp && (
                        <div className="stat-tile" style={{ padding: "7px 12px", borderColor: "var(--emerald)" }}>
                          <div style={{ fontSize: "0.75rem", color: "var(--emerald)" }}>Full multi-house blueprint</div>
                          <div className="num" style={{ fontWeight: 700, fontSize: "0.95rem", color: "var(--primary)" }}>
                            {bp.full_score} · {bp.full_rating}
                          </div>
                        </div>
                      )}
                      {dom.potential_score > dom.score && (
                        <div className="stat-tile" style={{ padding: "7px 12px" }}>
                          <div style={{ fontSize: "0.75rem", color: "var(--text-faint)" }}>With active Dasha boost</div>
                          <div className="num" style={{ fontWeight: 700, fontSize: "0.95rem", color: "var(--gold)" }}>
                            up to {dom.potential_score}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Honest, Calm Reframe Explaining WHY It Reads This Way */}
                  {dom.reframe_note && (
                    <div style={{ padding: "11px 14px", borderRadius: 12, background: "var(--glass-bg)", borderLeft: "3px solid var(--accent-sky)", fontSize: "0.875rem", lineHeight: 1.58, color: "var(--text)" }}>
                      <strong style={{ color: "var(--primary)" }}>Why it reads this way: </strong>
                      {dom.reframe_note}
                    </div>
                  )}

                  {/* Full Multi-House Pillars */}
                  {bp?.pillars?.length > 0 && (
                    <div>
                      <div className="stat-label" style={{ marginBottom: 8 }}>Supporting Blueprint Houses</div>
                      <div className="grid-4" style={{ gap: 10 }}>
                        {bp.pillars.map((pl: any) => (
                          <div key={pl.house} className="stat-tile" style={{ padding: "11px 13px" }}>
                            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 6 }}>
                              <strong style={{ fontSize: "0.86rem", color: "var(--primary)" }}>{pl.label}</strong>
                              <span className="num" style={{ fontSize: "0.8125rem", fontWeight: 700, color: pl.score >= 76 ? "var(--emerald)" : pl.score >= 62 ? "var(--gold)" : "var(--accent-sky)" }}>
                                {pl.score}
                              </span>
                            </div>
                            <div className="num" style={{ fontSize: "0.75rem", color: "var(--text-faint)", marginTop: 2 }}>
                              House {pl.house} · {pl.sign} · {pl.lord} · SAV {pl.sav}
                            </div>
                            <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", marginTop: 5, lineHeight: 1.45 }}>
                              {pl.meaning}
                            </div>
                          </div>
                        ))}
                      </div>
                      <div style={{ marginTop: 8, display: "flex", flexWrap: "wrap", gap: 10, justifyContent: "space-between", alignItems: "center", fontSize: "0.8125rem", color: "var(--text-muted)" }}>
                        <span><strong style={{ color: "var(--emerald)" }}>Key anchor:</strong> {bp.strength_anchor}</span>
                        <span>{bp.divisional_note}</span>
                      </div>
                    </div>
                  )}

                  {/* Upcoming Timing Window */}
                  {dom.next_window && (
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10, padding: "10px 14px", borderRadius: 12, background: "var(--gold-soft)", border: "1px solid color-mix(in srgb, var(--gold) 24%, transparent)" }}>
                      <div style={{ fontSize: "0.84rem" }}>
                        <strong style={{ color: "var(--gold)" }}>{dom.next_window.status} boost window:</strong>{" "}
                        <strong>{dom.next_window.period}</strong>{" "}
                        <span className="num" style={{ color: "var(--text-muted)", whiteSpace: "nowrap" }}>
                          ({dom.next_window.start} → {dom.next_window.end})
                        </span>{" "}
                        — activates {dom.next_window.lord} themes in this area.
                      </div>
                      <button
                        type="button"
                        className="btn btn-sm no-print"
                        onClick={() => {
                          onOrreryDateChange(dom.next_window.start);
                          onJumpToDashas();
                        }}
                      >
                        View on Timeline <ArrowRight size={12} aria-hidden="true" />
                      </button>
                    </div>
                  )}

                  {/* 3-Column Transparent Math + Growth Blueprint + Optional Practices */}
                  <div className="grid-3">
                    <div>
                      <div className="stat-label" style={{ marginBottom: 6 }}>House {dom.house} Formula Breakdown</div>
                      {dom.factors.map((f: any) => (
                        <div key={f.name} style={{ marginBottom: 8, fontSize: "0.84rem" }}>
                          <div style={{ display: "flex", justifyContent: "space-between" }}>
                            <strong>{f.name}</strong>
                            <span className="num">{f.value}/100</span>
                          </div>
                          <div className="bar-track" style={{ margin: "3px 0" }}>
                            <div className="bar-fill" style={{ width: `${f.value}%` }} />
                          </div>
                          <div style={{ fontSize: "0.78rem", color: "var(--text-faint)" }}>{f.note}</div>
                        </div>
                      ))}
                      {readingDepth === "scholar" && (
                        <div className="num" style={{ fontSize: "0.76rem", color: "var(--text-faint)", marginTop: 6 }}>{dom.summary_scholar}</div>
                      )}
                    </div>
                    <div>
                      <div className="stat-label" style={{ marginBottom: 6, color: "var(--emerald)" }}>3-Step Growth Blueprint</div>
                      <ul style={{ margin: 0, paddingLeft: 18, fontSize: "0.86rem", lineHeight: 1.56, display: "flex", flexDirection: "column", gap: 6 }}>
                        {(bp?.when_low_guide || []).map((g: string, i: number) => <li key={`g-${i}`}>{g}</li>)}
                        {dom.practical_actions.map((a: string, i: number) => <li key={`a-${i}`}>{a}</li>)}
                      </ul>
                    </div>
                    <div style={{ display: "flex", flexDirection: "column", justifyContent: "space-between", gap: 10 }}>
                      <div>
                        <div className="stat-label" style={{ marginBottom: 6, color: "var(--gold)" }}>Optional Traditional Practices</div>
                        <ul style={{ margin: 0, paddingLeft: 18, fontSize: "0.86rem", lineHeight: 1.56, display: "flex", flexDirection: "column", gap: 6 }}>
                          {dom.vedic_upayas.map((u: string, i: number) => <li key={i}>{u}</li>)}
                        </ul>
                      </div>
                      {bp?.playbook_section && (
                        <button type="button" className="btn btn-sm btn-primary no-print" style={{ alignSelf: "flex-start" }} onClick={onJumpToPlaybook}>
                          Open Full Remedies &amp; Playbook <ArrowRight size={13} aria-hidden="true" />
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              );
            })()}
        </section>
      )}

      {/* 4. Interactive Cross-Highlighted Charts: D1 Rashi & D9 Navamsa */}
      <div className="grid-2">
        <div className="card">
          <div className="card-header">
            <div>
              <h2 className="card-title">D1 Rashi Chart</h2>
              <p className="card-subtitle">Hover to cross-highlight · Click any planet to open its full Inspector</p>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              {highlightedPlanet && (
                <button type="button" className="btn btn-sm" onClick={() => onHighlightPlanet(null)}>
                  Clear: {highlightedPlanet}
                </button>
              )}
              <span style={{ fontSize: "0.8125rem", fontWeight: 600, color: "var(--gold)", whiteSpace: "nowrap" }}>
                {known ? `${houses.ascendant.sign} Lagna` : "Sign-only"}
              </span>
            </div>
          </div>
          <VedicChartSvg
            style={chartStyle}
            title="D1 Rashi"
            subtitle={known ? `${houses.ascendant.sign} Lagna` : "Sign-only"}
            ascSignId={known ? houses.ascendant.sign_id : null}
            planetsBySign={d1Tokens}
            badgeBySign={known ? savBadges : undefined}
            selectedSign={selectedSign}
            onSelectSign={(s) => setSelectedSign((prev) => (prev === s ? null : s))}
            highlightedPlanet={highlightedPlanet}
            onHighlightPlanet={onHighlightPlanet}
            onInspectPlanet={onInspectPlanet}
          />
          {highlightedPlanet && chart.aspects?.outgoing?.[highlightedPlanet] && (
            <div style={{ marginTop: 10, fontSize: "0.8125rem", color: "var(--gold)", textAlign: "center" }} aria-live="polite">
              <strong>{highlightedPlanet} Graha Drishti:</strong>{" "}
              {chart.aspects.outgoing[highlightedPlanet].length
                ? chart.aspects.outgoing[highlightedPlanet].map((a: any) => `${a.target} (${a.house_offset}th)`).join(" · ")
                : "No occupied aspect targets"}
            </div>
          )}
          {selectedSign !== null && (
            <div className="num" style={{ marginTop: 10, fontSize: "0.84rem", color: "var(--text-muted)", textAlign: "center" }}>
              Selected: <strong>{SIGN_NAMES[selectedSign]}</strong>
              {known && ` · House ${((selectedSign - houses.ascendant.sign_id + 12) % 12) + 1}`}
              {ashtakavarga?.sav && ` · SAV ${ashtakavarga.sav[selectedSign]} bindus`}
            </div>
          )}
        </div>

        <div className="card">
          <div className="card-header">
            <div>
              <h2 className="card-title">D9 Navamsa Chart</h2>
              <p className="card-subtitle">Dharma, inner strength, partnerships & planet fruit quality</p>
            </div>
            {known && vargas?.vargas?.D9 && (
              <span style={{ fontSize: "0.8125rem", fontWeight: 600, color: "var(--primary)", whiteSpace: "nowrap" }}>
                {vargas.vargas.D9.placements.Ascendant.sign} Lagna
              </span>
            )}
          </div>
          {known && vargas?.vargas?.D9 ? (
            <VedicChartSvg
              style={chartStyle}
              title="D9 Navamsa"
              subtitle={`${vargas.vargas.D9.placements.Ascendant.sign} Lagna`}
              ascSignId={vargas.vargas.D9.asc_sign_id}
              planetsBySign={d9Tokens}
              highlightedPlanet={highlightedPlanet}
              onHighlightPlanet={onHighlightPlanet}
              onInspectPlanet={onInspectPlanet}
            />
          ) : (
            <div className="banner banner-info" style={{ marginTop: 32 }}>Exact birth time required for D9 Navamsa.</div>
          )}
        </div>
      </div>

      {/* Bhava Chalit shift alert */}
      {known && shiftedPlanets.length > 0 && (
        <div className="banner banner-info">
          <Sparkles size={16} style={{ flexShrink: 0, marginTop: 2 }} />
          <div>
            <strong>Sripati Bhava Chalit Shifts:</strong>{" "}
            {shiftedPlanets.map((p) => `${p.name} (D1 H${p.house} → Chalit H${p.chalit_house})`).join(" · ")}
          </div>
        </div>
      )}

      {/* 5. Navagraha Positions Table */}
      <section className="card">
        <div className="card-header">
          <div>
            <h2 className="card-title">Navagraha Positions</h2>
            <p className="card-subtitle">Swiss Ephemeris DE441 · Click any row to inspect full coordinates, Vargas & Shadbala</p>
          </div>
          <span className="badge badge-emerald num">
            <CheckCircle2 size={13} aria-hidden="true" /> Verified · {meta.ayanamsa_dms || `${meta.ayanamsa_deg}°`}
          </span>
        </div>
        <div className="table-wrap">
          <table className="data">
            <thead>
              <tr>
                <th>Graha</th>
                <th>Sign</th>
                <th>Degree</th>
                {known && <th>House</th>}
                <th>Nakshatra · Pada</th>
                <th>Dignity</th>
                <th>Status</th>
                {readingDepth !== "plain" && <th>Avastha</th>}
                {known && <th><ExplainTerm term="Shadbala" /></th>}
              </tr>
            </thead>
            <tbody>
              {known && houses?.ascendant && (
                <tr className="highlight-row">
                  <td style={{ color: "var(--vermilion)", fontWeight: 700 }}>Ascendant</td>
                  <td>{houses.ascendant.sign}</td>
                  <td className="num" style={{ whiteSpace: "nowrap" }}>{houses.ascendant.dms}</td>
                  <td className="num">H1</td>
                  <td>{houses.ascendant.nakshatra} P{houses.ascendant.pada}</td>
                  <td>—</td>
                  <td style={{ fontSize: "0.8125rem", color: "var(--text-muted)" }}>Lord: {houses.ascendant.sign_lord}</td>
                  {readingDepth !== "plain" && <td>—</td>}
                  <td>—</td>
                </tr>
              )}
              {Object.values(planets).map((p: any) => {
                const st = states[p.name];
                const sb = shadbala?.shadbala?.[p.name];
                const sf = vargas?.special_flags?.[p.name];
                const isHit = highlightedPlanet === p.name;
                return (
                  <tr
                    key={p.name}
                    className={isHit ? "highlight-row" : ""}
                    style={{ cursor: "pointer" }}
                    onMouseEnter={() => onHighlightPlanet(p.name)}
                    onMouseLeave={() => onHighlightPlanet(null)}
                    onClick={() => onInspectPlanet(p.name)}
                  >
                    <td style={{ fontWeight: 700, color: PLANET_COLOR[p.name] }}>{p.name}</td>
                    <td>{p.sign}</td>
                    <td className="num" style={{ whiteSpace: "nowrap" }}>{p.dms}</td>
                    {known && (
                      <td className="num" style={{ whiteSpace: "nowrap" }}>
                        H{p.house}
                        {p.chalit_shifted && <span style={{ marginLeft: 5, fontSize: "0.75rem", color: "var(--gold)", fontWeight: 600 }}>→ H{p.chalit_house}</span>}
                      </td>
                    )}
                    <td style={{ whiteSpace: "nowrap" }}>{p.nakshatra} P{p.pada}</td>
                    <td>
                      <span
                        className={`badge ${
                          st.dignity === "Exalted" || st.dignity === "Own Sign" || st.dignity === "Moolatrikona"
                            ? "badge-emerald"
                            : st.dignity === "Debilitated" || st.dignity.includes("Enemy")
                              ? "badge-vermilion"
                              : "badge-muted"
                        }`}
                      >
                        {st.dignity}
                      </span>
                    </td>
                    <td>
                      <div style={{ display: "flex", gap: 5, flexWrap: "wrap", alignItems: "center" }}>
                        {p.show_retro_badge && <span className="badge badge-primary">Rx</span>}
                        {st.is_combust && (
                          <span className="badge badge-vermilion">
                            <ExplainTerm term="Combust" label={`Combust ${st.sun_separation_deg}°`} context={`${p.name} is within its ${st.combust_orb_deg}° solar orb.`} />
                          </span>
                        )}
                        {sf?.vargottama && (
                          <span className="badge badge-gold">
                            <ExplainTerm term="Vargottama" context={`${p.name} occupies ${p.sign} in both D1 and D9.`} />
                          </span>
                        )}
                        {sf?.pushkara_navamsa && (
                          <span className="badge badge-emerald">
                            <ExplainTerm term="Pushkara" context={`${p.name} sits in a nourishing Pushkara Navamsa.`} />
                          </span>
                        )}
                        {p.is_mean_node && <span style={{ fontSize: "0.78rem", color: "var(--text-faint)" }}>Mean Node</span>}
                      </div>
                    </td>
                    {readingDepth !== "plain" && (
                      <td style={{ fontSize: "0.8125rem", color: "var(--text-muted)", whiteSpace: "nowrap" }}>
                        {st.avasthas.baladi.split(" ")[0]} · {st.avasthas.deeptadi.split(" ")[0]}
                      </td>
                    )}
                    {known && (
                      <td className="num" style={{ whiteSpace: "nowrap" }}>
                        {sb ? (
                          <span>
                            {sb.total_rupas}R{" "}
                            <span style={{ color: sb.is_strong ? "var(--emerald)" : "var(--vermilion)", fontWeight: 600 }}>
                              ({sb.ratio}×)
                            </span>
                          </span>
                        ) : (
                          "—"
                        )}
                      </td>
                    )}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>

      {/* Special Lagnas & Upagrahas */}
      {known && upagrahas_lagnas && readingDepth !== "plain" && (
        <div className="grid-2">
          <div className="card">
            <h2 className="card-title" style={{ marginBottom: 12 }}>Special Lagnas (BPHS Ch. 5)</h2>
            <div className="table-wrap">
              <table className="data">
                <thead><tr><th>Lagna</th><th>Sign</th><th>Degree</th><th>Nakshatra</th></tr></thead>
                <tbody>
                  {Object.entries(upagrahas_lagnas.special_lagnas).map(([k, v]: [string, any]) => (
                    <tr key={k}>
                      <td style={{ fontWeight: 600 }}>{k}</td>
                      <td>{v.sign}</td>
                      <td className="num" style={{ whiteSpace: "nowrap" }}>{v.dms}</td>
                      <td>{v.nakshatra} P{v.pada}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
          <div className="card">
            <h2 className="card-title" style={{ marginBottom: 12 }}>Upagrahas & Aprakashya Grahas</h2>
            <div className="table-wrap">
              <table className="data">
                <thead><tr><th>Point</th><th>Sign</th><th>Degree</th><th>Nakshatra</th></tr></thead>
                <tbody>
                  {Object.entries(upagrahas_lagnas.upagrahas).map(([k, v]: [string, any]) => (
                    <tr key={k}>
                      <td style={{ fontWeight: 600 }}>{k}</td>
                      <td>{v.sign}</td>
                      <td className="num" style={{ whiteSpace: "nowrap" }}>{v.dms}</td>
                      <td>{v.nakshatra} P{v.pada}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
