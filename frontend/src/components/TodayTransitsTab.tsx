import React, { useEffect, useState } from "react";
import { AlertCircle, CheckCircle2, Compass, ShieldAlert, Sun } from "lucide-react";
import { API_BASE, type BirthInput, PLANET_COLOR } from "../types";
import { getTodayIso } from "../utils/dasha";
import { GlassDatePicker } from "./GlassPickers";

interface Props {
  birth: BirthInput;
  initialDate?: string;
}

const DailyRing: React.FC<{ score: number; size?: number }> = ({ score, size = 86 }) => {
  const r = size * 0.4;
  const c = 2 * Math.PI * r;
  const col = score >= 76 ? "var(--emerald)" : score >= 60 ? "var(--gold-bright)" : score >= 46 ? "var(--primary)" : "var(--vermilion)";
  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} style={{ flexShrink: 0 }}>
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--glass-border-outer)" strokeWidth="7" />
      <circle
        cx={size / 2} cy={size / 2} r={r} fill="none" stroke={col} strokeWidth="7"
        strokeLinecap="round" strokeDasharray={c} strokeDashoffset={c * (1 - score / 100)}
        transform={`rotate(-90 ${size / 2} ${size / 2})`}
        style={{ transition: "stroke-dashoffset 0.55s cubic-bezier(0.22,1,0.36,1)" }}
      />
      <text x={size / 2} y={size / 2 + 1} textAnchor="middle" dominantBaseline="middle" fontSize={size * 0.23} fontWeight="800" fill="var(--text)" className="mono">
        {score}
      </text>
    </svg>
  );
};

export const TodayTransitsTab: React.FC<Props> = ({ birth, initialDate }) => {
  const [dateIso, setDateIso] = useState(initialDate || getTodayIso());
  const reqKey = `${birth.year}-${birth.month}-${birth.day}_${birth.hour}:${birth.minute}_${dateIso}`;
  const [result, setResult] = useState<{ key: string; data: any } | null>(null);
  const data = result?.key === reqKey ? result.data : (result?.data ?? null);
  const loading = result?.key !== reqKey;

  useEffect(() => {
    const ctrl = new AbortController();
    fetch(`${API_BASE}/api/daily_weather`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ birth, date_iso: dateIso }),
      signal: ctrl.signal,
    })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (d) setResult({ key: reqKey, data: d }); })
      .catch(() => {});
    return () => ctrl.abort();
  }, [birth, dateIso, reqKey]);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Hero Personal Daily Score */}
      <div className="card">
        <div className="card-header">
          <div>
            <h2 className="card-title"><Sun size={18} style={{ color: "var(--gold)" }} aria-hidden="true" /> Personal Cosmic Weather</h2>
            <p className="card-subtitle">Daily energy score from Chandrabala, Tarabala, Moon Transit BAV (out of 8) &amp; active sub-period</p>
          </div>
          <div className="toolbar-group" style={{ width: "auto" }}>
            <GlassDatePicker value={dateIso} onChange={setDateIso} compact ariaLabel="Daily Weather Date" />
            <button type="button" className="btn btn-sm" onClick={() => setDateIso(getTodayIso())}>Today</button>
          </div>
        </div>

        {loading && !data ? (
          <div style={{ textAlign: "center", padding: 30 }}><span className="loading-pulse" /></div>
        ) : data && (
          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <div className="bento-hero" style={{ alignItems: "center" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                <DailyRing score={data.daily_score} size={96} />
                <div>
                  <span className={`badge ${data.daily_score >= 76 ? "badge-emerald" : data.daily_score >= 60 ? "badge-gold" : data.daily_score >= 46 ? "badge-primary" : "badge-vermilion"}`}>
                    {data.rating} · {data.date_iso}
                  </span>
                  <div style={{ fontWeight: 700, fontSize: "1rem", marginTop: 5, color: "var(--primary)" }}>{data.headline}</div>
                  <div className="num" style={{ fontSize: "0.78rem", color: "var(--text-faint)", marginTop: 4 }}>{data.basis}</div>
                </div>
              </div>

              <div className="grid-2" style={{ gap: 8 }}>
                {data.factors.map((f: any) => (
                  <div key={f.label} className="stat-tile" style={{ padding: "8px 11px" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.78rem" }}>
                      <strong>{f.label}</strong>
                      <span className="num">{f.score}</span>
                    </div>
                    <div className="bar-track" style={{ margin: "4px 0" }}><div className="bar-fill" style={{ width: `${f.score}%` }} /></div>
                    <div style={{ fontSize: "0.75rem", color: "var(--text-faint)" }}>{f.detail}</div>
                  </div>
                ))}
              </div>
            </div>

            <div style={{ display: "flex", flexWrap: "wrap", gap: 7 }}>
              <span className="badge badge-muted">{data.panchanga_mini.vara}</span>
              <span className="badge badge-muted">Tithi: {data.panchanga_mini.tithi}</span>
              <span className="badge badge-muted">Nakshatra: {data.panchanga_mini.nakshatra}</span>
              <span className="badge badge-muted">Yoga: {data.panchanga_mini.yoga}</span>
              <span className="badge badge-gold mono">Rise {data.panchanga_mini.sunrise} · Set {data.panchanga_mini.sunset}</span>
            </div>
          </div>
        )}
      </div>

      {/* Smart Muhurta Windows */}
      {data && (
        <div className="card">
          <div className="card-header">
            <div>
              <h2 className="card-title"><Compass size={17} aria-hidden="true" /> Smart Muhurta Windows ({data.date_iso})</h2>
              <p className="card-subtitle">Color-coded Peak, Neutral &amp; Avoid blocks combining Abhijit, Choghadiya, Rahu Kaal, Yamaganda &amp; Gulika</p>
            </div>
            <div style={{ display: "flex", gap: 5, flexWrap: "wrap" }}>
              {data.avoid_windows.map((a: any) => (
                <span key={a.name} className="badge badge-vermilion mono">{a.name}: {a.start}–{a.end}</span>
              ))}
            </div>
          </div>

          <div className="grid-3">
            {data.muhurta_blocks.map((b: any, i: number) => {
              const isPeak = b.tier === "Peak";
              const isAvoid = b.tier === "Avoid";
              return (
                <div
                  key={`${b.label}-${i}`}
                  className="stat-tile"
                  style={{
                    borderColor: isPeak ? "var(--emerald)" : isAvoid ? "var(--vermilion)" : "var(--glass-border-outer)",
                    background: isPeak ? "var(--emerald-soft)" : isAvoid ? "var(--vermilion-soft)" : "var(--glass-bg-soft)",
                  }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
                    <strong style={{ fontSize: "0.84rem" }}>{b.label}</strong>
                    <span className={`badge ${isPeak ? "badge-emerald" : isAvoid ? "badge-vermilion" : "badge-muted"}`}>
                      {isPeak ? <CheckCircle2 size={11} /> : isAvoid ? <AlertCircle size={11} /> : null}
                      {b.tier}
                    </span>
                  </div>
                  <div className="mono" style={{ fontSize: "0.82rem", fontWeight: 700, margin: "4px 0" }}>{b.start} – {b.end}</div>
                  <div style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{b.use}</div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Slow-Moving Transit & Sade Sati Progress Bars */}
      {data && (
        <div className="card">
          <div className="card-header">
            <div>
              <h2 className="card-title"><ShieldAlert size={17} aria-hidden="true" /> Major Slow-Moving Transits &amp; Sade Sati Tracker</h2>
              <p className="card-subtitle">Exact Swiss Ephemeris sign entry &amp; exit dates with live progression bars</p>
            </div>
          </div>
          <div className="grid-2">
            {data.slow_transits.map((st: any) => (
              <div key={st.planet} className="stat-tile" style={{ borderColor: st.special_badge ? "var(--vermilion)" : undefined }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 6 }}>
                  <strong style={{ fontSize: "0.95rem", color: PLANET_COLOR[st.planet] }}>
                    {st.planet} in {st.sign} {st.is_rx ? "ᴿ" : ""}
                  </strong>
                  <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
                    <span className="badge badge-muted mono">H{st.house_from_moon} Moon{st.house_from_lagna ? ` · H${st.house_from_lagna} Lagna` : ""}</span>
                    {st.special_badge && <span className="badge badge-vermilion">{st.special_badge}</span>}
                  </div>
                </div>
                <div className="num" style={{ fontSize: "0.78rem", color: "var(--text-muted)", marginTop: 4, whiteSpace: "nowrap" }}>
                  {st.dms} · {st.entry_date || "—"} → {st.exit_date || "—"} ({st.progress_pct}%)
                </div>
                <div className="bar-track" style={{ margin: "7px 0" }}>
                  <div className="bar-fill" style={{ width: `${st.progress_pct}%`, background: st.special_badge ? "var(--vermilion)" : `linear-gradient(90deg, ${PLANET_COLOR[st.planet]}, var(--gold-bright))` }} />
                </div>
                <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{st.theme}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
