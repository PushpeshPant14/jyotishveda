import React, { useState } from "react";
import { ShieldAlert, Sparkles } from "lucide-react";

export const YogasTab: React.FC<{ chart: any }> = ({ chart }) => {
  const [filter, setFilter] = useState("All");
  if (!chart.meta.birth_time_known || !chart.yogas) {
    return (
      <div className="banner banner-warn">
        House-based Yogas & Doshas require an exact birth time to determine the Ascendant.
      </div>
    );
  }

  const { yogas, doshas, summary } = chart.yogas;
  const categories = ["All", ...Array.from(new Set(yogas.map((y: any) => y.category))) as string[]];
  const visibleYogas = filter === "All" ? yogas : yogas.filter((y: any) => y.category === filter);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
      <div className="grid-3">
        <div className="stat-tile">
          <div className="stat-label">Classical Yogas Found</div>
          <div className="stat-val" style={{ color: "var(--emerald)" }}>{summary.total_yogas}</div>
          <div className="stat-sub">Every rule cites exact planets & text</div>
        </div>
        <div className="stat-tile">
          <div className="stat-label">Doshas Checked</div>
          <div className="stat-val">{summary.total_doshas}</div>
          <div className="stat-sub">{summary.active_doshas} uncancelled / active</div>
        </div>
        <div className="stat-tile">
          <div className="stat-label">Transparency Standard</div>
          <div className="stat-val" style={{ fontSize: "0.88rem" }}>Source-Cited Rules</div>
          <div className="stat-sub">Later compilations flagged explicitly</div>
        </div>
      </div>

      {/* Yogas */}
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title"><Sparkles size={18} /> Auspicious & Notable Classical Yogas</h3>
            <p className="card-subtitle">Filter by category — each yoga lists the exact computed trigger and classical text</p>
          </div>
          <div style={{ display: "flex", gap: 5, flexWrap: "wrap" }}>
            {categories.map((c) => (
              <button key={c} className={`btn btn-sm ${filter === c ? "btn-primary" : ""}`} onClick={() => setFilter(c)}>
                {c}
              </button>
            ))}
          </div>
        </div>
        {visibleYogas.length === 0 ? (
          <div className="banner banner-info">No yogas in this category for the selected chart.</div>
        ) : (
          <div className="grid-2">
            {visibleYogas.map((y: any, idx: number) => (
              <div key={idx} style={{ background: "var(--bg-soft)", border: "1px solid var(--border)", borderRadius: 10, padding: 13 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, marginBottom: 6 }}>
                  <strong style={{ color: "var(--primary)", fontSize: "0.92rem" }}>{y.name}</strong>
                  <span className={`badge ${y.strength.includes("Very Strong") ? "badge-emerald" : "badge-gold"}`}>{y.strength}</span>
                </div>
                <div style={{ fontSize: "0.81rem", marginBottom: 5 }}>{y.effect}</div>
                <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>
                  <strong>Trigger:</strong> {y.reason}
                </div>
                <div style={{ display: "flex", justifyContent: "space-between", marginTop: 6, fontSize: "0.78rem", color: "var(--text-faint)" }}>
                  <span>Planets: {y.planets.join(", ")}</span>
                  <span>{y.source}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Doshas */}
      <div className="card">
        <h3 className="card-title" style={{ marginBottom: 12 }}><ShieldAlert size={18} /> Doshas & Classical Cancellation Rules</h3>
        {doshas.length === 0 ? (
          <div className="banner banner-info">No major classical Doshas triggered in this chart.</div>
        ) : (
          <div className="grid-2">
            {doshas.map((d: any, idx: number) => (
              <div key={idx} style={{ background: "var(--bg-soft)", border: `1px solid ${d.is_cancelled ? "var(--emerald)" : "var(--vermilion)"}`, borderRadius: 10, padding: 13 }}>
                <div style={{ display: "flex", justifyContent: "space-between", gap: 8, marginBottom: 6 }}>
                  <strong style={{ fontSize: "0.92rem" }}>{d.name}</strong>
                  <span className={`badge ${d.is_cancelled ? "badge-emerald" : "badge-vermilion"}`}>
                    {d.is_cancelled ? "Cancelled / Mitigated" : d.severity}
                  </span>
                </div>
                <div style={{ fontSize: "0.8rem", marginBottom: 5 }}><strong>Condition:</strong> {d.reason}</div>
                {d.cancellations.length > 0 && (
                  <div style={{ fontSize: "0.78rem", color: "var(--emerald)", marginBottom: 5 }}>
                    <strong>Cancellation(s):</strong> {d.cancellations.join("; ")}
                  </div>
                )}
                <div style={{ fontSize: "0.78rem", color: "var(--text-faint)" }}>Source: {d.source}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
