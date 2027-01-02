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
  RotateCcw,
  ShieldAlert,
  Sparkles,
  TrendingUp,
  XCircle,
} from "lucide-react";
import { API_BASE, type BirthInput, PLANET_COLOR, type ReadingDepth } from "../types";
import { getActiveDasha, getTodayIso } from "../utils/dasha";

interface Props {
  chart: any;
  birth: BirthInput;
  selectedDate: string;
  readingDepth: ReadingDepth;
  onJumpToDate: (iso: string) => void;
  onResetToday?: () => void;
}

type FilterId = "all" | "remedies" | "dos_donts" | "strengths" | "wealth" | "excel";

function expandHouseShort(text: string): string {
  return text.replace(/\bH(\d{1,2})\b/g, "House $1");
}

const BasisPill: React.FC<{ basis: string; plainMode?: boolean }> = ({ basis, plainMode }) => {
  const [open, setOpen] = useState(false);
  return (
    <div style={{ marginTop: 10 }}>
      <button
        type="button"
        className="btn btn-sm"
        aria-expanded={open}
        style={{
          minHeight: 30,
          padding: "3px 10px",
          fontSize: "0.75rem",
          background: open ? "var(--gold-soft)" : "var(--glass-bg-soft)",
          borderColor: open ? "color-mix(in srgb, var(--gold) 36%, transparent)" : "var(--glass-border-outer)",
          color: open ? "var(--gold)" : "var(--text-muted)",
        }}
        onClick={(e) => { e.stopPropagation(); setOpen((v) => !v); }}
      >
        {plainMode ? "Why am I seeing this?" : "Astrological basis"}{" "}
        {open ? <ChevronUp size={12} aria-hidden="true" /> : <ChevronDown size={12} aria-hidden="true" />}
      </button>
      {open && (
        <div
          className="num"
          style={{
            marginTop: 6,
            padding: "8px 12px",
            borderRadius: 10,
            background: "var(--gold-soft)",
            fontSize: "0.8125rem",
            lineHeight: 1.5,
            color: "var(--text)",
            border: "1px solid color-mix(in srgb, var(--gold) 24%, transparent)",
          }}
        >
          <strong>Based on:</strong> {plainMode ? expandHouseShort(basis) : basis}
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
    <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
      <svg width="84" height="84" viewBox="0 0 84 84" style={{ flexShrink: 0 }} aria-hidden="true">
        <circle cx="42" cy="42" r={r} fill="none" stroke="var(--glass-border-outer)" strokeWidth="7" />
        <circle
          cx="42" cy="42" r={r} fill="none" stroke={col} strokeWidth="7"
          strokeLinecap="round" strokeDasharray={c} strokeDashoffset={offset}
          transform="rotate(-90 42 42)"
          style={{ transition: "stroke-dashoffset 0.5s cubic-bezier(0.22,1,0.36,1)" }}
        />
        <text x="42" y="43" textAnchor="middle" dominantBaseline="middle" fontSize="18" fontWeight="800" fill="var(--text)" className="num">
          {score}
        </text>
      </svg>
      <div>
        <div className="stat-label">Wealth potential</div>
        <div style={{ fontWeight: 700, fontSize: "1.08rem", color: "var(--primary)" }}>{label}</div>
        <div className="stat-sub">Derived from income, savings, fortune &amp; investment houses</div>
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
  onResetToday,
}) => {
  const [filter, setFilter] = useState<FilterId>("all");
  const isPlain = readingDepth === "plain";
  const todayIso = getTodayIso();
  const isPastOrFuture = selectedDate !== todayIso;
  const activeDasha = useMemo(() => getActiveDasha(chart, selectedDate), [chart, selectedDate]);
  const [fetchedPb, setFetchedPb] = useState<{ key: string; data: any } | null>(null);
  const [remTabs, setRemTabs] = useState<Record<string, "lifestyle" | "mantra" | "dana" | "gemstone">>({});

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
        <AlertTriangle size={18} style={{ flexShrink: 0 }} aria-hidden="true" />
        <div>
          <strong>Exact birth time required:</strong> Personalized remedies, action checklists, wealth blueprints, and career insights depend on Ascendant, houses, Shadbala, D2 Hora, and D10 Dasamsa.
        </div>
      </div>
    );
  }

  const trackableIds = [
    ...(playbook.dos || []).map((x: any) => x.id),
    ...(playbook.remedies || []).map((x: any) => x.id),
  ];
  const doneCount = trackableIds.filter((id) => checked[id]).length;
  const pct = trackableIds.length ? Math.round((doneCount / trackableIds.length) * 100) : 0;

  const show = (sec: FilterId) => filter === "all" || filter === sec;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Filter Toolbar + Action Tracker */}
      <div className="card card-tight">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 14, flexWrap: "wrap" }}>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }} className="no-print" role="group" aria-label="Playbook sections">
            {([
              ["all", "All sections"],
              ["remedies", "Remedies"],
              ["dos_donts", "Do's & Don'ts"],
              ["strengths", "Strengths & Watch-outs"],
              ["wealth", "Wealth"],
              ["excel", "Career"],
            ] as [FilterId, string][]).map(([id, lbl]) => (
              <button
                key={id}
                type="button"
                aria-pressed={filter === id}
                className={`btn btn-sm ${filter === id ? "btn-primary" : ""}`}
                onClick={() => setFilter(id)}
              >
                {lbl}
              </button>
            ))}
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 12, minWidth: 210 }}>
            <div style={{ flex: 1 }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.78rem", fontWeight: 600 }}>
                <span style={{ color: "var(--text-muted)" }}>Action tracker</span>
                <span className="num" style={{ color: doneCount > 0 ? "var(--emerald)" : "var(--text-faint)" }}>
                  {doneCount} of {trackableIds.length} done
                </span>
              </div>
              <div className="bar-track" style={{ marginTop: 4 }} role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100} aria-label="Action tracker progress">
                <div className="bar-fill" style={{ width: `${pct}%`, background: "linear-gradient(90deg, var(--emerald), var(--gold-bright))" }} />
              </div>
            </div>
          </div>
        </div>

        {activeDasha && (
          <div style={{ marginTop: 10, paddingTop: 9, borderTop: "1px solid var(--glass-border-outer)", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8, fontSize: "0.8125rem", color: "var(--text-muted)" }}>
            <span>
              Synced to <strong style={{ color: "var(--text)" }}>{activeDasha.md}–{activeDasha.ad}–{activeDasha.pd}</strong>{" "}
              <span className="num" style={{ whiteSpace: "nowrap" }}>({selectedDate})</span>
              <span className="meta-sep" style={{ margin: "0 7px" }}>·</span>
              Reading depth: <strong style={{ color: "var(--text)" }}>{readingDepth === "plain" ? "Plain English" : readingDepth === "scholar" ? "Jyotish Scholar" : "Balanced"}</strong>
            </span>
            {isPastOrFuture && onResetToday && (
              <button type="button" className="btn btn-sm no-print" onClick={onResetToday}>
                <RotateCcw size={12} aria-hidden="true" /> Jump to Today ({todayIso})
              </button>
            )}
          </div>
        )}
      </div>

      {/* Personalized Remedies */}
      {show("remedies") && (
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <section className="card">
            <div className="card-header">
              <div>
                <h2 className="card-title">
                  <Sparkles size={17} style={{ color: "var(--gold)" }} aria-hidden="true" />{" "}
                  {isPlain ? "Personalized Remedies" : "Personalized Remedies (Upayas)"}
                </h2>
                <p className="card-subtitle">
                  {isPlain
                    ? "Practical daily habits, optional prayers, service ideas, and gemstone safety checks tailored to your active planetary period"
                    : "Prioritized for your active Dasha, lowest-ratio Shadbala planet & uncancelled Dosha — four pillars each"}
                </p>
              </div>
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
              {playbook.remedies.map((rem: any) => {
                const subTab = remTabs[rem.id] || "lifestyle";
                const isDone = Boolean(checked[rem.id]);
                const cleanPlacement = isPlain ? expandHouseShort(rem.placement_summary) : rem.placement_summary;
                return (
                  <article
                    key={rem.id}
                    className="stat-tile"
                    style={{
                      padding: "18px 20px",
                      borderColor: isDone ? "var(--emerald)" : "color-mix(in srgb, var(--gold) 24%, var(--glass-border-outer))",
                    }}
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 12, flexWrap: "wrap", marginBottom: 12 }}>
                      <div style={{ minWidth: 0 }}>
                        <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap", fontSize: "0.8125rem", color: "var(--text-muted)" }}>
                          <span className="badge badge-gold">{rem.priority}</span>
                          <span>{rem.weekday}</span>
                          <span className="meta-sep" aria-hidden="true">·</span>
                          <span style={{ color: PLANET_COLOR[rem.planet], fontWeight: 600 }}>{cleanPlacement}</span>
                        </div>
                        <h3 style={{ margin: "7px 0 0", fontSize: "1.06rem", color: "var(--primary)", fontWeight: 650 }}>
                          {rem.title}
                        </h3>
                      </div>
                      <button
                        type="button"
                        aria-pressed={isDone}
                        className={`btn btn-sm no-print ${isDone ? "btn-primary" : ""}`}
                        onClick={() => toggleCheck(rem.id)}
                      >
                        <Check size={13} aria-hidden="true" /> {isDone ? "Practiced" : "Mark done"}
                      </button>
                    </div>

                    {/* Crisp Full-Width Segmented Pillar Selector */}
                    <div className="seg no-print" style={{ marginBottom: 14, flexWrap: "wrap" }} role="tablist" aria-label={`Remedy pillars for ${rem.planet}`}>
                      {([
                        ["lifestyle", "Lifestyle"],
                        ["mantra", isPlain ? "Prayer & Mantra" : "Mantra & Prayer"],
                        ["dana", isPlain ? "Giving & Service" : "Dana (Charity)"],
                        ["gemstone", "Gemstone Safety"],
                      ] as const).map(([k, lbl]) => (
                        <button
                          key={k}
                          type="button"
                          role="tab"
                          aria-selected={subTab === k}
                          className={subTab === k ? "active" : ""}
                          onClick={() => setRemTabs((p) => ({ ...p, [rem.id]: k }))}
                        >
                          {lbl}
                        </button>
                      ))}
                    </div>

                    {/* Full-width reading panel on screen (zero dead half-card whitespace!); 2x2 grid in print */}
                    <div className="remedy-pillars-body">
                      <div className={subTab === "lifestyle" ? "remedy-pane active" : "remedy-pane print-show"}>
                        <div className="stat-label" style={{ color: "var(--emerald)", marginBottom: 4 }}>
                          {isPlain ? "Everyday habit alignment" : "Practical / Lifestyle Upaya"}
                        </div>
                        <p style={{ margin: 0, fontSize: "0.9375rem", lineHeight: 1.62, maxWidth: "74ch", color: "var(--text)" }}>
                          {rem.lifestyle}
                        </p>
                        <div style={{ fontSize: "0.8125rem", color: "var(--text-muted)", marginTop: 8 }}>
                          Supportive color: <strong style={{ color: "var(--text)" }}>{rem.color}</strong>
                        </div>
                      </div>

                      <div className={subTab === "mantra" ? "remedy-pane active" : "remedy-pane print-show"}>
                        <div className="stat-label" style={{ color: "var(--primary)", marginBottom: 4 }}>
                          Mantra &amp; Prayer · {rem.mantra.timing}
                        </div>
                        <div style={{ fontWeight: 700, fontSize: "1rem", color: "var(--gold)", lineHeight: 1.45 }}>
                          {rem.mantra.text}
                        </div>
                        <p style={{ margin: "4px 0 0", fontSize: "0.875rem", color: "var(--text-muted)", lineHeight: 1.55, maxWidth: "74ch" }}>
                          {rem.mantra.meaning}
                        </p>
                        <div className="num" style={{ fontSize: "0.8125rem", color: "var(--text-faint)", marginTop: 6 }}>
                          Traditional count: {rem.mantra.count}
                        </div>
                      </div>

                      <div className={subTab === "dana" ? "remedy-pane active" : "remedy-pane print-show"}>
                        <div className="stat-label" style={{ color: "var(--gold)", marginBottom: 4 }}>
                          {isPlain ? "Giving & Service (Dana)" : "Dana (Charity & Seva)"}
                        </div>
                        <p style={{ margin: 0, fontSize: "0.9375rem", lineHeight: 1.62, maxWidth: "74ch", color: "var(--text)" }}>
                          {rem.dana}
                        </p>
                      </div>

                      <div className={subTab === "gemstone" ? "remedy-pane active" : "remedy-pane print-show"}>
                        <div className="stat-label" style={{ color: rem.gemstone.status === "avoid" ? "var(--vermilion)" : "var(--emerald)", marginBottom: 4 }}>
                          Gemstone &amp; Metal Safety Check
                        </div>
                        <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap", fontWeight: 700, fontSize: "0.95rem" }}>
                          <span>{rem.gemstone.gemstone}</span>
                          <span className={`badge ${rem.gemstone.status === "recommended" ? "badge-emerald" : rem.gemstone.status === "avoid" ? "badge-vermilion" : "badge-gold"}`}>
                            {rem.gemstone.label}
                          </span>
                        </div>
                        <p style={{ margin: "6px 0 0", fontSize: "0.875rem", color: "var(--text-muted)", lineHeight: 1.58, maxWidth: "74ch" }}>
                          {isPlain ? expandHouseShort(rem.gemstone.reason) : rem.gemstone.reason}
                        </p>
                      </div>
                    </div>

                    <BasisPill basis={rem.basis} plainMode={isPlain} />
                  </article>
                );
              })}
            </div>
          </section>

          <section className="card">
            <h2 className="card-title" style={{ marginBottom: 12 }}>
              <Gem size={16} aria-hidden="true" /> Gemstone Safety Guide (Wear vs. Avoid)
            </h2>
            <div className="table-wrap">
              <table className="data">
                <thead>
                  <tr><th>Planet</th><th>Gemstone / Metal</th><th>Safety Verdict</th><th>Reason</th></tr>
                </thead>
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
                      <td style={{ fontSize: "0.84rem", color: "var(--text-muted)" }}>
                        {isPlain ? expandHouseShort(g.reason) : g.reason}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      )}

      {/* What To Do / What To Avoid */}
      {show("dos_donts") && (
        <div className="grid-2">
          <section className="card insight-accent-sage">
            <div className="card-header">
              <div>
                <h2 className="card-title" style={{ color: "var(--emerald)" }}>
                  <CheckCircle2 size={17} aria-hidden="true" /> What To Do
                </h2>
                <p className="card-subtitle">Click any action to mark it done — saved privately on this device</p>
              </div>
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              {playbook.dos.map((d: any) => {
                const isDone = Boolean(checked[d.id]);
                return (
                  <div
                    key={d.id}
                    className="stat-tile"
                    style={{
                      borderColor: isDone ? "var(--emerald)" : undefined,
                      background: isDone ? "var(--emerald-soft)" : "var(--glass-bg-soft)",
                    }}
                  >
                    <div style={{ display: "flex", alignItems: "flex-start", gap: 10 }}>
                      <button
                        type="button"
                        aria-pressed={isDone}
                        aria-label={`Mark "${d.title}" as ${isDone ? "not done" : "done"}`}
                        onClick={() => toggleCheck(d.id)}
                        style={{
                          width: 24, height: 24, borderRadius: 7, flexShrink: 0, marginTop: 1,
                          display: "grid", placeItems: "center", cursor: "pointer",
                          border: `1.5px solid ${isDone ? "var(--emerald)" : "var(--border-strong)"}`,
                          background: isDone ? "var(--emerald)" : "var(--glass-bg-strong)", color: "#fff",
                        }}
                      >
                        {isDone && <Check size={14} aria-hidden="true" />}
                      </button>
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <div style={{ display: "flex", justifyContent: "space-between", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
                          <strong style={{ fontSize: "0.91rem", textDecoration: isDone ? "line-through" : "none" }}>{d.title}</strong>
                          <span className="badge badge-emerald">{d.tag}</span>
                        </div>
                        <div style={{ fontSize: "0.84rem", color: "var(--text-muted)", marginTop: 4, lineHeight: 1.55 }}>{d.detail}</div>
                        <BasisPill basis={d.basis} plainMode={isPlain} />
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </section>

          <section className="card insight-accent-amber">
            <div className="card-header">
              <div>
                <h2 className="card-title" style={{ color: "var(--vermilion)" }}>
                  <XCircle size={17} aria-hidden="true" /> What To Avoid
                </h2>
                <p className="card-subtitle">Constructive blind spots and energy leaks — zero fear-mongering</p>
              </div>
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              {playbook.donts.map((d: any) => (
                <div key={d.id} className="stat-tile" style={{ borderColor: "color-mix(in srgb, var(--vermilion) 22%, var(--glass-border-outer))" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
                    <strong style={{ fontSize: "0.91rem" }}>{d.title}</strong>
                    <span className="badge badge-vermilion">{d.tag}</span>
                  </div>
                  <div style={{ fontSize: "0.84rem", color: "var(--text-muted)", marginTop: 4, lineHeight: 1.55 }}>{d.detail}</div>
                  <BasisPill basis={d.basis} plainMode={isPlain} />
                </div>
              ))}
            </div>
          </section>
        </div>
      )}

      {/* Strengths & Watch-Outs */}
      {show("strengths") && (
        <div className="grid-2">
          <section className="card">
            <h2 className="card-title" style={{ color: "var(--emerald)", marginBottom: 14 }}>
              <Award size={17} aria-hidden="true" /> Your Natural Strengths
            </h2>
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              <div>
                <div className="stat-label" style={{ marginBottom: 6 }}>Strongest planetary allies</div>
                {playbook.strengths.allies.map((a: any) => (
                  <div key={a.planet} className="stat-tile" style={{ marginBottom: 8 }}>
                    <strong style={{ color: PLANET_COLOR[a.planet] }}>{a.summary}</strong>
                    <div className="stat-sub" style={{ fontSize: "0.84rem", lineHeight: 1.5 }}>{a.gift}</div>
                  </div>
                ))}
              </div>
              <div>
                <div className="stat-label" style={{ marginBottom: 6 }}>High-support houses (30+ Ashtakavarga points)</div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                  {playbook.strengths.power_houses.length ? playbook.strengths.power_houses.map((h: any) => (
                    <span key={h.house} className="badge badge-emerald">House {h.house} · {h.sign} · {h.bindus} pts ({h.theme.split(",")[0]})</span>
                  )) : <span className="badge badge-muted">Balanced spread across houses</span>}
                </div>
              </div>
              <div>
                <div className="stat-label" style={{ marginBottom: 6 }}>Active supportive combinations ({playbook.strengths.yogas.length})</div>
                {playbook.strengths.yogas.slice(0, 5).map((y: any, i: number) => (
                  <div key={i} className="stat-tile" style={{ marginBottom: 8 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", gap: 6 }}>
                      <strong>{y.name}</strong>
                      <span className="badge badge-gold">{y.strength}</span>
                    </div>
                    <div className="stat-sub" style={{ fontSize: "0.84rem" }}>{y.effect}</div>
                    <BasisPill basis={y.reason} plainMode={isPlain} />
                  </div>
                ))}
              </div>
            </div>
          </section>

          <section className="card">
            <h2 className="card-title" style={{ color: "var(--amber)", marginBottom: 14 }}>
              <ShieldAlert size={17} aria-hidden="true" /> Watch-Outs &amp; Balance
            </h2>
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              <div>
                <div className="stat-label" style={{ marginBottom: 6 }}>Planets needing extra pacing</div>
                {playbook.challenges.low_stamina.length ? playbook.challenges.low_stamina.map((p: any) => (
                  <div key={p.planet} className="stat-tile" style={{ marginBottom: 8 }}>
                    <strong style={{ color: PLANET_COLOR[p.planet] }}>{p.planet} ({p.ratio}× Shadbala · {p.dignity}{p.combust ? " · Combust" : ""})</strong>
                    <div className="stat-sub" style={{ fontSize: "0.84rem" }}>{p.note}</div>
                    <BasisPill basis={p.basis} plainMode={isPlain} />
                  </div>
                )) : <div className="banner banner-info">All 7 classical planets meet or exceed their minimum Shadbala baseline.</div>}
              </div>
              <div>
                <div className="stat-label" style={{ marginBottom: 6 }}>Lower-support houses (below 25 points)</div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                  {playbook.challenges.sensitive_houses.length ? playbook.challenges.sensitive_houses.map((h: any) => (
                    <span key={h.house} className="badge badge-vermilion">House {h.house} · {h.sign} · {h.bindus} pts ({h.theme.split(",")[0]})</span>
                  )) : <span className="badge badge-emerald">No houses below 25 points</span>}
                </div>
              </div>
              <div>
                <div className="stat-label" style={{ marginBottom: 6 }}>Doshas &amp; cancellations</div>
                {playbook.challenges.doshas.length ? playbook.challenges.doshas.map((d: any, i: number) => (
                  <div key={i} className="stat-tile" style={{ marginBottom: 8, borderColor: d.is_cancelled ? "var(--emerald)" : "var(--vermilion)" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", gap: 6, flexWrap: "wrap" }}>
                      <strong>{d.name}</strong>
                      <span className={`badge ${d.is_cancelled ? "badge-emerald" : "badge-vermilion"}`}>
                        {d.is_cancelled ? "Cancelled / Mitigated" : "Active"}
                      </span>
                    </div>
                    <div className="stat-sub" style={{ fontSize: "0.84rem" }}>{d.is_cancelled ? d.cancellations.join("; ") : d.reason}</div>
                  </div>
                )) : <div className="badge badge-emerald">No major classical Doshas detected</div>}
              </div>
            </div>
          </section>
        </div>
      )}

      {/* Wealth Blueprint */}
      {show("wealth") && (
        <section className="card">
          <div className="card-header">
            <div>
              <h2 className="card-title">
                <Coins size={17} style={{ color: "var(--gold)" }} aria-hidden="true" />{" "}
                {isPlain ? "Wealth & Prosperity Blueprint" : "Wealth Blueprint (Dhana & D2 Hora)"}
              </h2>
              <p className="card-subtitle">
                From houses 2, 5, 9 &amp; 11 · D2 Hora balance ({playbook.wealth.hora_balance.sun_hora} Sun / {playbook.wealth.hora_balance.moon_hora} Moon) · Indu Lagna ({playbook.wealth.indu_lagna || "—"})
              </p>
            </div>
          </div>
          <div className="grid-2" style={{ marginBottom: 16 }}>
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              <RingMeter score={playbook.wealth.score} label={playbook.wealth.rating} />
              <div>
                {playbook.wealth.formula_breakdown.map((f: any) => (
                  <div key={f.label} style={{ marginBottom: 8, fontSize: "0.82rem" }}>
                    <div style={{ display: "flex", justifyContent: "space-between" }}>
                      <strong>{f.label}</strong><span className="num">{f.value}/100</span>
                    </div>
                    <div className="bar-track" style={{ marginTop: 3 }}><div className="bar-fill" style={{ width: `${f.value}%` }} /></div>
                  </div>
                ))}
              </div>
              <BasisPill basis={playbook.wealth.basis} plainMode={isPlain} />
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              <div className="stat-label">Best income &amp; wealth channels</div>
              {playbook.wealth.channels.map((ch: any) => (
                <div key={ch.name} className="stat-tile">
                  <strong style={{ color: "var(--primary)", fontSize: "0.91rem" }}>{ch.name}</strong>
                  <div className="stat-sub" style={{ fontSize: "0.84rem" }}>{isPlain ? expandHouseShort(ch.reason) : ch.reason}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="grid-3">
            <div className="stat-tile" style={{ borderColor: "var(--emerald)" }}>
              <div className="stat-label" style={{ color: "var(--emerald)" }}>Wealth accelerators</div>
              <ul style={{ margin: "6px 0 0", paddingLeft: 18, fontSize: "0.84rem", lineHeight: 1.55 }}>
                {playbook.wealth.accelerators.map((a: string, i: number) => <li key={i} style={{ marginBottom: 4 }}>{a}</li>)}
              </ul>
            </div>
            <div className="stat-tile" style={{ borderColor: "var(--vermilion)" }}>
              <div className="stat-label" style={{ color: "var(--vermilion)" }}>Wealth leaks to plug</div>
              <ul style={{ margin: "6px 0 0", paddingLeft: 18, fontSize: "0.84rem", lineHeight: 1.55 }}>
                {playbook.wealth.leaks.map((l: string, i: number) => <li key={i} style={{ marginBottom: 4 }}>{l}</li>)}
              </ul>
            </div>
            <div className="stat-tile" style={{ borderColor: "var(--gold)" }}>
              <div className="stat-label" style={{ color: "var(--gold)" }}>Upcoming prosperity windows</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 7, marginTop: 8 }}>
                {playbook.wealth.prosperity_windows.map((w: any) => (
                  <button
                    key={w.start}
                    type="button"
                    className="btn btn-sm"
                    style={{ justifyContent: "space-between", width: "100%", borderRadius: 11, padding: "8px 10px", textAlign: "left" }}
                    onClick={() => onJumpToDate(w.start)}
                  >
                    <div>
                      <strong>{w.period}</strong>
                      <div className="num" style={{ fontSize: "0.75rem", color: "var(--text-faint)", whiteSpace: "nowrap" }}>{w.start} → {w.end}</div>
                    </div>
                    <span className="badge badge-gold">Open</span>
                  </button>
                ))}
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Career & Mastery */}
      {show("excel") && (
        <section className="card">
          <div className="card-header">
            <div>
              <h2 className="card-title">
                <TrendingUp size={17} style={{ color: "var(--primary)" }} aria-hidden="true" />{" "}
                Career &amp; Mastery Blueprint
              </h2>
              <p className="card-subtitle">Built from your 10th house, D10 career chart, Jaimini Karakas &amp; strongest planetary ratio</p>
            </div>
          </div>

          <div className="stat-tile" style={{ borderColor: "var(--gold)", marginBottom: 14, padding: 18 }}>
            <div className="stat-label" style={{ color: "var(--gold)" }}>Your standout edge</div>
            <div style={{ fontFamily: "'Fraunces', Georgia, serif", fontSize: "1.18rem", fontWeight: 650, color: "var(--primary)", marginTop: 4 }}>
              {playbook.excel.unfair_advantage}
            </div>
            <div style={{ fontSize: "0.9rem", color: "var(--text-muted)", marginTop: 6, lineHeight: 1.58, maxWidth: "74ch" }}>
              {playbook.excel.unfair_detail}
            </div>
            <BasisPill basis={playbook.excel.basis} plainMode={isPlain} />
          </div>

          <div className="grid-3">
            <div className="stat-tile">
              <div className="stat-label">Ideal roles &amp; domains</div>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginTop: 8 }}>
                {playbook.excel.ideal_roles.map((r: string) => <span key={r} className="badge badge-primary">{r}</span>)}
              </div>
              <div className="stat-sub" style={{ marginTop: 9, fontSize: "0.84rem" }}><strong>Track:</strong> {playbook.excel.work_mode}</div>
            </div>
            <div className="stat-tile">
              <div className="stat-label" style={{ color: "var(--emerald)" }}>90-day focus (current sub-period)</div>
              <div style={{ fontSize: "0.875rem", marginTop: 6, lineHeight: 1.58 }}>{playbook.excel.strategy_90_days}</div>
            </div>
            <div className="stat-tile">
              <div className="stat-label" style={{ color: "var(--gold)" }}>12-month mastery roadmap</div>
              <div style={{ fontSize: "0.875rem", marginTop: 6, lineHeight: 1.58 }}>{playbook.excel.strategy_12_months}</div>
            </div>
          </div>
        </section>
      )}
    </div>
  );
};
