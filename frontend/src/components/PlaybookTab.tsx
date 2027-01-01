import React, { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  Award,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Coins,
  Gem,
  ShieldAlert,
  Sparkles,
  TrendingUp,
  XCircle,
} from "lucide-react";
import { API_BASE, type BirthInput, PLANET_COLOR, type ReadingDepth } from "../types";
import { getActiveDasha } from "../utils/dasha";

interface Props {
  chart: any;
  birth: BirthInput;
  selectedDate: string;
  readingDepth: ReadingDepth;
  onJumpToDate: (iso: string) => void;
}

type FilterId = "all" | "remedies" | "dos_donts" | "strengths" | "wealth" | "excel";

const BasisPill: React.FC<{ basis: string }> = ({ basis }) => {
  const [open, setOpen] = useState(false);
  return (
    <div style={{ marginTop: 8 }}>
      <button
        type="button"
        className="badge badge-muted"
        style={{ cursor: "pointer", background: "var(--glass-bg-soft)" }}
        onClick={(e) => { e.stopPropagation(); setOpen((v) => !v); }}
      >
        Astrological Basis {open ? <ChevronUp size={11} /> : <ChevronDown size={11} />}
      </button>
      {open && (
        <div
          className="mono"
          style={{
            marginTop: 5, padding: "6px 9px", borderRadius: 9,
            background: "var(--gold-soft)", fontSize: "0.8125rem", color: "var(--text)",
            border: "1px solid color-mix(in srgb, var(--gold) 25%, transparent)",
          }}
        >
          Based on: {basis}
        </div>
      )}
    </div>
  );
};

const RingMeter: React.FC<{ score: number; label: string }> = ({ score, label }) => {
  const r = 34;
  const c = 2 * Math.PI * r;
  const offset = c * (1 - score / 100);
  const col = score >= 75 ? "var(--emerald)" : score >= 60 ? "var(--gold-bright)" : "var(--primary)";
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
      <svg width="84" height="84" viewBox="0 0 84 84" style={{ flexShrink: 0 }}>
        <circle cx="42" cy="42" r={r} fill="none" stroke="var(--glass-border-outer)" strokeWidth="7" />
        <circle
          cx="42" cy="42" r={r} fill="none" stroke={col} strokeWidth="7"
          strokeLinecap="round" strokeDasharray={c} strokeDashoffset={offset}
          transform="rotate(-90 42 42)"
          style={{ transition: "stroke-dashoffset 0.5s cubic-bezier(0.22,1,0.36,1)" }}
        />
        <text x="42" y="43" textAnchor="middle" dominantBaseline="middle" fontSize="18" fontWeight="800" fill="var(--text)" className="mono">
          {score}
        </text>
      </svg>
      <div>
        <div className="stat-label">Wealth Potential</div>
        <div style={{ fontWeight: 700, fontSize: "1.05rem", color: "var(--primary)" }}>{label}</div>
        <div className="stat-sub">Computed from H2/H5/H9/H11, D2 Hora & Yogas</div>
      </div>
    </div>
  );
};

export const PlaybookTab: React.FC<Props> = ({
  chart,
  birth,
  selectedDate,
  readingDepth,
  onJumpToDate,
}) => {
  const [filter, setFilter] = useState<FilterId>("all");
  const activeDasha = useMemo(() => getActiveDasha(chart, selectedDate), [chart, selectedDate]);
  const [fetchedPb, setFetchedPb] = useState<{ key: string; data: any } | null>(null);
  const [remTabs, setRemTabs] = useState<Record<string, "lifestyle" | "mantra" | "dana" | "gemstone">>({});

  // Action Tracker persisted per chart in localStorage
  const chartKey = `jyotishveda_tracker_${birth.name}_${birth.year}-${birth.month}-${birth.day}_${birth.hour}:${birth.minute}`;
  const [checkedMap, setCheckedMap] = useState<Record<string, Record<string, boolean>>>({});
  const checked = useMemo(() => {
    if (checkedMap[chartKey]) return checkedMap[chartKey];
    try {
      const raw = localStorage.getItem(chartKey);
      return raw ? JSON.parse(raw) : {};
    } catch {
      return {};
    }
  }, [checkedMap, chartKey]);

  const toggleCheck = (id: string) => {
    setCheckedMap((prev) => {
      const cur = prev[chartKey] ?? checked;
      const next = { ...cur, [id]: !cur[id] };
      try { localStorage.setItem(chartKey, JSON.stringify(next)); } catch {}
      return { ...prev, [chartKey]: next };
    });
  };

  // Keep playbook strictly synced to the exact active Dasha from getActiveDasha!
  const dashaMd = activeDasha?.md;
  const dashaAd = activeDasha?.ad;
  const dashaPd = activeDasha?.pd;
  const syncKey = `${birth.year}-${birth.month}-${birth.day}_${birth.hour}:${birth.minute}_${dashaMd}-${dashaAd}-${dashaPd}`;
  const playbook = fetchedPb?.key === syncKey ? fetchedPb.data : chart.playbook;

  useEffect(() => {
    if (!dashaMd || !dashaAd || !dashaPd || !chart.meta.birth_time_known) return;
    const baseActive = chart.playbook?.active_period;
    if (baseActive && baseActive.md === dashaMd && baseActive.ad === dashaAd && baseActive.pd === dashaPd) {
      return;
    }
    const ctrl = new AbortController();
    fetch(
      `${API_BASE}/api/playbook?md=${encodeURIComponent(dashaMd)}&ad=${encodeURIComponent(dashaAd)}&pd=${encodeURIComponent(dashaPd)}`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(birth),
        signal: ctrl.signal,
      },
    )
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (d?.available) setFetchedPb({ key: syncKey, data: d }); })
      .catch(() => {});
    return () => ctrl.abort();
  }, [chart.meta.birth_time_known, chart.playbook?.active_period, birth, dashaMd, dashaAd, dashaPd, syncKey]);

  if (!chart.meta.birth_time_known || !playbook?.available) {
    return (
      <div className="banner banner-warn">
        <AlertTriangle size={18} style={{ flexShrink: 0 }} />
        <div>
          <strong>Exact birth time required:</strong> Personalized Remedies, Do's & Don'ts, Wealth Blueprint, and Career Excellence require Lagna, houses, Shadbala, D2 Hora, and D10 Dasamsa.
        </div>
      </div>
    );
  }

  // Action tracker totals
  const trackableIds = [
    ...(playbook.dos || []).map((x: any) => x.id),
    ...(playbook.remedies || []).map((x: any) => x.id),
  ];
  const doneCount = trackableIds.filter((id) => checked[id]).length;
  const pct = trackableIds.length ? Math.round((doneCount / trackableIds.length) * 100) : 0;

  const show = (sec: FilterId) => filter === "all" || filter === sec;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Top Bar: Filter Chips + Action Tracker Progress */}
      <div className="card card-tight">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }} className="no-print">
            {([
              ["all", "All"],
              ["remedies", "Remedies"],
              ["dos_donts", "Do's & Don'ts"],
              ["strengths", "Strengths & Watch-Outs"],
              ["wealth", "Wealth"],
              ["excel", "Excel & Career"],
            ] as [FilterId, string][]).map(([id, lbl]) => (
              <button key={id} className={`btn btn-sm ${filter === id ? "btn-primary" : ""}`} onClick={() => setFilter(id)}>
                {lbl}
              </button>
            ))}
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 10, minWidth: 220 }}>
            <div style={{ flex: 1 }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.78rem", fontWeight: 700 }}>
                <span style={{ color: "var(--text-muted)" }}>MY ACTION TRACKER</span>
                <span className="mono" style={{ color: "var(--emerald)" }}>{doneCount}/{trackableIds.length} ({pct}%)</span>
              </div>
              <div className="bar-track" style={{ marginTop: 3 }}>
                <div className="bar-fill" style={{ width: `${pct}%`, background: "linear-gradient(90deg, var(--emerald), var(--gold-bright))" }} />
              </div>
            </div>
          </div>
        </div>
        {activeDasha && (
          <div style={{ marginTop: 8, fontSize: "0.8125rem", color: "var(--text-muted)" }}>
            Synced to <strong>{activeDasha.md}–{activeDasha.ad}–{activeDasha.pd}</strong> ({selectedDate}) · Depth: <strong>{readingDepth === "plain" ? "Plain English" : readingDepth === "scholar" ? "Jyotish Scholar" : "Balanced"}</strong>
          </div>
        )}
      </div>

      {/* A. PERSONALIZED REMEDIES (UPAYAS) */}
      {show("remedies") && (
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title"><Sparkles size={17} style={{ color: "var(--gold)" }} /> A. Personalized Remedies (Upayas)</h3>
                <p className="card-subtitle">Prioritized for your active Dasha, weakest Shadbala planet & uncancelled Dosha — 4 practical pillars each</p>
              </div>
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
              {playbook.remedies.map((rem: any) => {
                const subTab = remTabs[rem.id] || "lifestyle";
                const isDone = Boolean(checked[rem.id]);
                return (
                  <div
                    key={rem.id}
                    className="stat-tile"
                    style={{
                      padding: 15,
                      borderColor: isDone ? "var(--emerald)" : "color-mix(in srgb, var(--gold) 28%, var(--glass-border-outer))",
                    }}
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 10, flexWrap: "wrap", marginBottom: 10 }}>
                      <div>
                        <div style={{ display: "flex", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
                          <span className="badge badge-gold">{rem.priority}</span>
                          <span className="badge badge-muted">{rem.weekday}</span>
                          <span className="badge badge-primary" style={{ color: PLANET_COLOR[rem.planet] }}>{rem.placement_summary}</span>
                        </div>
                        <h4 style={{ margin: "6px 0 0", fontSize: "0.96rem", color: "var(--primary)" }}>{rem.title}</h4>
                      </div>
                      <button
                        type="button"
                        className={`btn btn-sm no-print ${isDone ? "btn-primary" : ""}`}
                        onClick={() => toggleCheck(rem.id)}
                      >
                        <Check size={13} /> {isDone ? "Practiced" : "Mark Done"}
                      </button>
                    </div>

                    {/* 4-Tab Pill Selector (stacks all 4 in print!) */}
                    <div className="seg no-print" style={{ marginBottom: 10, flexWrap: "wrap" }}>
                      {([
                        ["lifestyle", "1. Lifestyle"],
                        ["mantra", "2. Mantra & Prayer"],
                        ["dana", "3. Dana (Charity)"],
                        ["gemstone", "4. Gemstone Safety"],
                      ] as const).map(([k, lbl]) => (
                        <button key={k} className={subTab === k ? "active" : ""} onClick={() => setRemTabs((p) => ({ ...p, [rem.id]: k }))}>
                          {lbl}
                        </button>
                      ))}
                    </div>

                    <div className="grid-2" style={{ gap: 10 }}>
                      <div style={{ display: subTab === "lifestyle" ? "block" : "none" }} className="print-show">
                        <div className="stat-label" style={{ color: "var(--emerald)" }}>Practical / Lifestyle Upaya</div>
                        <div style={{ fontSize: "0.84rem", marginTop: 3 }}>{rem.lifestyle}</div>
                        <div style={{ fontSize: "0.8125rem", color: "var(--text-faint)", marginTop: 4 }}>Supportive Color: {rem.color}</div>
                      </div>
                      <div style={{ display: subTab === "mantra" ? "block" : "none" }} className="print-show">
                        <div className="stat-label" style={{ color: "var(--primary)" }}>Mantra & Prayer ({rem.mantra.timing})</div>
                        <div style={{ fontWeight: 700, fontSize: "0.88rem", marginTop: 3, color: "var(--gold)" }}>{rem.mantra.text}</div>
                        <div style={{ fontSize: "0.78rem", color: "var(--text-muted)", marginTop: 2 }}>{rem.mantra.meaning}</div>
                        <div className="num" style={{ fontSize: "0.78rem", color: "var(--text-faint)", marginTop: 3 }}>{rem.mantra.count}</div>
                      </div>
                      <div style={{ display: subTab === "dana" ? "block" : "none" }} className="print-show">
                        <div className="stat-label" style={{ color: "var(--gold)" }}>Dana (Charity & Seva)</div>
                        <div style={{ fontSize: "0.82rem", marginTop: 3 }}>{rem.dana}</div>
                      </div>
                      <div style={{ display: subTab === "gemstone" ? "block" : "none" }} className="print-show">
                        <div className="stat-label" style={{ color: rem.gemstone.status === "avoid" ? "var(--vermilion)" : "var(--emerald)" }}>
                          Gemstone & Metal Safety Check
                        </div>
                        <div style={{ fontWeight: 700, fontSize: "0.83rem", marginTop: 3 }}>
                          {rem.gemstone.gemstone} —{" "}
                          <span className={`badge ${rem.gemstone.status === "recommended" ? "badge-emerald" : rem.gemstone.status === "avoid" ? "badge-vermilion" : "badge-gold"}`}>
                            {rem.gemstone.label}
                          </span>
                        </div>
                        <div style={{ fontSize: "0.78rem", color: "var(--text-muted)", marginTop: 3 }}>{rem.gemstone.reason}</div>
                      </div>
                    </div>

                    <BasisPill basis={rem.basis} />
                  </div>
                );
              })}
            </div>
          </div>

          {/* Complete Gemstone Safety Matrix */}
          <div className="card">
            <h3 className="card-title" style={{ marginBottom: 10 }}><Gem size={16} /> Gemstone Safety Guide (Wear vs. Avoid)</h3>
            <div className="table-wrap">
              <table className="data">
                <thead><tr><th>Planet</th><th>Gemstone / Metal</th><th>Safety Verdict</th><th>Reason (Functional Lordship)</th></tr></thead>
                <tbody>
                  {playbook.gemstone_matrix.map((g: any) => (
                    <tr key={g.planet}>
                      <td style={{ fontWeight: 700, color: PLANET_COLOR[g.planet] }}>{g.planet}</td>
                      <td>{g.gemstone}</td>
                      <td>
                        <span className={`badge ${g.status === "recommended" ? "badge-emerald" : g.status === "avoid" ? "badge-vermilion" : "badge-gold"}`}>
                          {g.label}
                        </span>
                      </td>
                      <td style={{ fontSize: "0.76rem", color: "var(--text-muted)" }}>{g.reason}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* B & C. WHAT TO DO / WHAT NOT TO DO */}
      {show("dos_donts") && (
        <div className="grid-2">
          <div className="card" style={{ borderColor: "color-mix(in srgb, var(--emerald) 35%, var(--glass-border-outer))" }}>
            <div className="card-header">
              <div>
                <h3 className="card-title" style={{ color: "var(--emerald)" }}><CheckCircle2 size={17} /> B. What To Do (High-Leverage Do's)</h3>
                <p className="card-subtitle">Check items off to save your progress locally for this chart</p>
              </div>
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 9 }}>
              {playbook.dos.map((d: any) => {
                const isDone = Boolean(checked[d.id]);
                return (
                  <div
                    key={d.id}
                    onClick={() => toggleCheck(d.id)}
                    className="stat-tile"
                    style={{
                      cursor: "pointer",
                      borderColor: isDone ? "var(--emerald)" : undefined,
                      background: isDone ? "var(--emerald-soft)" : "var(--glass-bg-soft)",
                    }}
                  >
                    <div style={{ display: "flex", alignItems: "flex-start", gap: 9 }}>
                      <div
                        style={{
                          width: 20, height: 20, borderRadius: 6, flexShrink: 0, marginTop: 2,
                          display: "grid", placeItems: "center",
                          border: `1.5px solid ${isDone ? "var(--emerald)" : "var(--border-strong)"}`,
                          background: isDone ? "var(--emerald)" : "transparent", color: "#fff",
                        }}
                      >
                        {isDone && <Check size={13} />}
                      </div>
                      <div style={{ flex: 1 }}>
                        <div style={{ display: "flex", justifyContent: "space-between", gap: 6, flexWrap: "wrap" }}>
                          <strong style={{ fontSize: "0.84rem", textDecoration: isDone ? "line-through" : "none" }}>{d.title}</strong>
                          <span className="badge badge-emerald">{d.tag}</span>
                        </div>
                        <div style={{ fontSize: "0.77rem", color: "var(--text-muted)", marginTop: 3 }}>{d.detail}</div>
                        <BasisPill basis={d.basis} />
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="card" style={{ borderColor: "color-mix(in srgb, var(--vermilion) 32%, var(--glass-border-outer))" }}>
            <div className="card-header">
              <div>
                <h3 className="card-title" style={{ color: "var(--vermilion)" }}><XCircle size={17} /> C. What Not To Do (Pitfalls & Don'ts)</h3>
                <p className="card-subtitle">Practical blind spots & energy leaks — zero fear-mongering</p>
              </div>
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 9 }}>
              {playbook.donts.map((d: any) => (
                <div key={d.id} className="stat-tile" style={{ borderColor: "color-mix(in srgb, var(--vermilion) 24%, var(--glass-border-outer))" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", gap: 6, flexWrap: "wrap" }}>
                    <strong style={{ fontSize: "0.84rem" }}>✕ {d.title}</strong>
                    <span className="badge badge-vermilion">{d.tag}</span>
                  </div>
                  <div style={{ fontSize: "0.77rem", color: "var(--text-muted)", marginTop: 3 }}>{d.detail}</div>
                  <BasisPill basis={d.basis} />
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* D & E. GOOD THINGS / BAD THINGS */}
      {show("strengths") && (
        <div className="grid-2">
          <div className="card">
            <h3 className="card-title" style={{ color: "var(--emerald)", marginBottom: 12 }}>
              <Award size={17} /> D. Good Things (Strengths, Gifts & Tailwinds)
            </h3>
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              <div>
                <div className="stat-label" style={{ marginBottom: 5 }}>Strongest Planetary Allies</div>
                {playbook.strengths.allies.map((a: any) => (
                  <div key={a.planet} className="stat-tile" style={{ marginBottom: 6 }}>
                    <strong style={{ color: PLANET_COLOR[a.planet] }}>{a.summary}</strong>
                    <div className="stat-sub">{a.gift}</div>
                  </div>
                ))}
              </div>
              <div>
                <div className="stat-label" style={{ marginBottom: 5 }}>Power Houses (SAV ≥ 30)</div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                  {playbook.strengths.power_houses.length ? playbook.strengths.power_houses.map((h: any) => (
                    <span key={h.house} className="badge badge-emerald">H{h.house} {h.sign} · {h.bindus} SAV ({h.theme.split(",")[0]})</span>
                  )) : <span className="badge badge-muted">Balanced spread across houses</span>}
                </div>
              </div>
              <div>
                <div className="stat-label" style={{ marginBottom: 5 }}>Key Active Yogas ({playbook.strengths.yogas.length})</div>
                {playbook.strengths.yogas.slice(0, 5).map((y: any, i: number) => (
                  <div key={i} className="stat-tile" style={{ marginBottom: 6 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", gap: 6 }}>
                      <strong>{y.name}</strong>
                      <span className="badge badge-gold">{y.strength}</span>
                    </div>
                    <div className="stat-sub">{y.effect}</div>
                    <BasisPill basis={y.reason} />
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="card">
            <h3 className="card-title" style={{ color: "var(--amber)", marginBottom: 12 }}>
              <ShieldAlert size={17} /> E. Bad Things (Challenges, Friction & Watch-Outs)
            </h3>
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              <div>
                <div className="stat-label" style={{ marginBottom: 5 }}>Low-Stamina / Sensitive Planets</div>
                {playbook.challenges.low_stamina.length ? playbook.challenges.low_stamina.map((p: any) => (
                  <div key={p.planet} className="stat-tile" style={{ marginBottom: 6 }}>
                    <strong style={{ color: PLANET_COLOR[p.planet] }}>{p.planet} ({p.ratio}× Shadbala · {p.dignity}{p.combust ? " · Combust" : ""})</strong>
                    <div className="stat-sub">{p.note}</div>
                    <BasisPill basis={p.basis} />
                  </div>
                )) : <div className="banner banner-info">All 7 classical planets meet or exceed Shadbala baseline!</div>}
              </div>
              <div>
                <div className="stat-label" style={{ marginBottom: 5 }}>Sensitive Houses (SAV &lt; 25)</div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                  {playbook.challenges.sensitive_houses.length ? playbook.challenges.sensitive_houses.map((h: any) => (
                    <span key={h.house} className="badge badge-vermilion">H{h.house} {h.sign} · {h.bindus} SAV ({h.theme.split(",")[0]})</span>
                  )) : <span className="badge badge-emerald">No houses below 25 SAV bindus</span>}
                </div>
              </div>
              <div>
                <div className="stat-label" style={{ marginBottom: 5 }}>Doshas & Cancellation (Bhanga) Status</div>
                {playbook.challenges.doshas.length ? playbook.challenges.doshas.map((d: any, i: number) => (
                  <div key={i} className="stat-tile" style={{ marginBottom: 6, borderColor: d.is_cancelled ? "var(--emerald)" : "var(--vermilion)" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", gap: 6 }}>
                      <strong>{d.name}</strong>
                      <span className={`badge ${d.is_cancelled ? "badge-emerald" : "badge-vermilion"}`}>
                        {d.is_cancelled ? "Cancelled / Mitigated" : "Active"}
                      </span>
                    </div>
                    <div className="stat-sub">{d.is_cancelled ? d.cancellations.join("; ") : d.reason}</div>
                  </div>
                )) : <div className="badge badge-emerald">No major classical Doshas detected</div>}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* F. HOW TO GET WEALTH */}
      {show("wealth") && (
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title"><Coins size={17} style={{ color: "var(--gold)" }} /> F. How to Get Wealth (Dhana & Prosperity Blueprint)</h3>
              <p className="card-subtitle">Derived from 2nd/5th/9th/11th houses, D2 Hora ({playbook.wealth.hora_balance.sun_hora} Sun / {playbook.wealth.hora_balance.moon_hora} Moon), Indu Lagna ({playbook.wealth.indu_lagna || "—"}) & Dhana Yogas</p>
            </div>
          </div>
          <div className="grid-2" style={{ marginBottom: 14 }}>
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              <RingMeter score={playbook.wealth.score} label={playbook.wealth.rating} />
              <div>
                {playbook.wealth.formula_breakdown.map((f: any) => (
                  <div key={f.label} style={{ marginBottom: 6, fontSize: "0.78rem" }}>
                    <div style={{ display: "flex", justifyContent: "space-between" }}>
                      <strong>{f.label}</strong><span className="mono">{f.value}/100</span>
                    </div>
                    <div className="bar-track" style={{ marginTop: 2 }}><div className="bar-fill" style={{ width: `${f.value}%` }} /></div>
                  </div>
                ))}
              </div>
              <BasisPill basis={playbook.wealth.basis} />
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              <div className="stat-label">Best Income & Wealth Channels</div>
              {playbook.wealth.channels.map((ch: any) => (
                <div key={ch.name} className="stat-tile">
                  <strong style={{ color: "var(--primary)", fontSize: "0.86rem" }}>{ch.name}</strong>
                  <div className="stat-sub">{ch.reason}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="grid-3">
            <div className="stat-tile" style={{ borderColor: "var(--emerald)" }}>
              <div className="stat-label" style={{ color: "var(--emerald)" }}>Wealth Accelerators</div>
              <ul style={{ margin: "6px 0 0", paddingLeft: 17, fontSize: "0.78rem" }}>
                {playbook.wealth.accelerators.map((a: string, i: number) => <li key={i} style={{ marginBottom: 4 }}>{a}</li>)}
              </ul>
            </div>
            <div className="stat-tile" style={{ borderColor: "var(--vermilion)" }}>
              <div className="stat-label" style={{ color: "var(--vermilion)" }}>Wealth Leaks to Plug</div>
              <ul style={{ margin: "6px 0 0", paddingLeft: 17, fontSize: "0.78rem" }}>
                {playbook.wealth.leaks.map((l: string, i: number) => <li key={i} style={{ marginBottom: 4 }}>{l}</li>)}
              </ul>
            </div>
            <div className="stat-tile" style={{ borderColor: "var(--gold)" }}>
              <div className="stat-label" style={{ color: "var(--gold)" }}>Upcoming Prosperity Windows</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 6, marginTop: 6 }}>
                {playbook.wealth.prosperity_windows.map((w: any) => (
                  <button
                    key={w.start}
                    type="button"
                    className="btn btn-sm"
                    style={{ justifyContent: "space-between", width: "100%", borderRadius: 10, padding: "6px 9px", textAlign: "left" }}
                    onClick={() => onJumpToDate(w.start)}
                  >
                    <div>
                      <strong>{w.period}</strong>
                      <div className="num" style={{ fontSize: "0.78rem", color: "var(--text-faint)", whiteSpace: "nowrap" }}>{w.start} → {w.end}</div>
                    </div>
                    <span className="badge badge-gold">Jump</span>
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* G. HOW TO EXCEL (CAREER & MASTERY) */}
      {show("excel") && (
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title"><TrendingUp size={17} style={{ color: "var(--primary)" }} /> G. How to Excel (Career, Mastery & Peak Performance)</h3>
              <p className="card-subtitle">Built from 10th House, D10 Dasamsa, Jaimini Atmakaraka/Amatyakaraka & top Shadbala</p>
            </div>
          </div>

          <div className="stat-tile" style={{ borderColor: "var(--gold)", marginBottom: 14 }}>
            <div className="stat-label" style={{ color: "var(--gold)" }}>Your Unfair Advantage</div>
            <div style={{ fontFamily: "'Fraunces', Georgia, serif", fontSize: "1.1rem", fontWeight: 700, color: "var(--primary)", marginTop: 3 }}>
              {playbook.excel.unfair_advantage}
            </div>
            <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", marginTop: 4 }}>{playbook.excel.unfair_detail}</div>
            <BasisPill basis={playbook.excel.basis} />
          </div>

          <div className="grid-3">
            <div className="stat-tile">
              <div className="stat-label">Ideal Roles & Domains</div>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginTop: 7 }}>
                {playbook.excel.ideal_roles.map((r: string) => <span key={r} className="badge badge-primary">{r}</span>)}
              </div>
              <div className="stat-sub" style={{ marginTop: 8 }}><strong>Track:</strong> {playbook.excel.work_mode}</div>
            </div>
            <div className="stat-tile">
              <div className="stat-label" style={{ color: "var(--emerald)" }}>90-Day Strategy (Current AD)</div>
              <div style={{ fontSize: "0.8rem", marginTop: 6 }}>{playbook.excel.strategy_90_days}</div>
            </div>
            <div className="stat-tile">
              <div className="stat-label" style={{ color: "var(--gold)" }}>12-Month Mastery Roadmap</div>
              <div style={{ fontSize: "0.8rem", marginTop: 6 }}>{playbook.excel.strategy_12_months}</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
