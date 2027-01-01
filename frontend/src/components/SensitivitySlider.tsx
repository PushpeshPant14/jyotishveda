import React, { useEffect, useState } from "react";
import { Sliders } from "lucide-react";
import { API_BASE, type BirthInput } from "../types";

interface Props {
  birth: BirthInput;
  visible: boolean;
}

export const SensitivitySlider: React.FC<Props> = ({ birth, visible }) => {
  const [data, setData] = useState<any>(null);
  const [selectedOffset, setSelectedOffset] = useState(0);

  useEffect(() => {
    if (!visible || !birth.birth_time_known) return;
    let active = true;
    fetch(`${API_BASE}/api/sensitivity`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(birth),
    })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (active) setData(d); })
      .catch(() => {});
    return () => { active = false; };
  }, [birth, visible]);

  if (!visible || !birth.birth_time_known) return null;
  if (!data) return <div className="stat-tile" style={{ fontSize: "0.78rem" }}>Computing ±15 min sensitivity across D1, D9, D10 & D60…</div>;

  const nearest = data.samples.reduce((best: any, cur: any) =>
    Math.abs(cur.offset_min - selectedOffset) < Math.abs(best.offset_min - selectedOffset) ? cur : best,
  );

  return (
    <div className="card card-tight">
      <div className="card-header" style={{ marginBottom: 10 }}>
        <div>
          <h4 className="card-title" style={{ fontSize: "0.9rem" }}>
            <Sliders size={15} /> Birth Time Sensitivity (±15 min Rectification Check)
          </h4>
          <p className="card-subtitle">Scrub to inspect which charts stay stable vs. flip if your birth time is slightly off.</p>
        </div>
        <div style={{ display: "flex", gap: 5, flexWrap: "wrap" }}>
          {(["d1", "d9", "d10", "d60"] as const).map((k) => {
            const stable = data.stability[`${k}_stable`];
            return (
              <span key={k} className={`badge ${stable ? "badge-emerald" : "badge-vermilion"}`}>
                {k.toUpperCase()}: {stable ? "Stable" : "Shifts"}
              </span>
            );
          })}
        </div>
      </div>

      <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 10 }}>
        <span className="num" style={{ fontSize: "0.78rem", minWidth: 40 }}>−15m</span>
        <input
          className="glass-range"
          type="range"
          min={-15}
          max={15}
          step={1}
          value={selectedOffset}
          onChange={(e) => setSelectedOffset(Number(e.target.value))}
        />
        <span className="num" style={{ fontSize: "0.78rem", minWidth: 40 }}>+15m</span>
      </div>

      <div className="grid-5">
        <div className="stat-tile">
          <div className="stat-label">Offset / Time</div>
          <div className="stat-val mono">{nearest.offset_min >= 0 ? `+${nearest.offset_min}` : nearest.offset_min}m · {nearest.local_time}</div>
          <div className="stat-sub">Nearest sampled point</div>
        </div>
        <div className="stat-tile" style={{ borderColor: nearest.d1_changed ? "var(--vermilion)" : undefined }}>
          <div className="stat-label">D1 Lagna</div>
          <div className="stat-val">{nearest.d1}</div>
          <div className="stat-sub mono">{nearest.d1_dms}</div>
        </div>
        <div className="stat-tile" style={{ borderColor: nearest.d9_changed ? "var(--vermilion)" : undefined }}>
          <div className="stat-label">D9 Navamsa</div>
          <div className="stat-val">{nearest.d9}</div>
          <div className="stat-sub">{nearest.d9_changed ? "Changed!" : "Same as birth"}</div>
        </div>
        <div className="stat-tile" style={{ borderColor: nearest.d10_changed ? "var(--vermilion)" : undefined }}>
          <div className="stat-label">D10 Dasamsa</div>
          <div className="stat-val">{nearest.d10}</div>
          <div className="stat-sub">{nearest.d10_changed ? "Changed!" : "Same as birth"}</div>
        </div>
        <div className="stat-tile" style={{ borderColor: nearest.d60_changed ? "var(--vermilion)" : undefined }}>
          <div className="stat-label">D60 Shashtiamsa</div>
          <div className="stat-val" style={{ fontSize: "0.88rem" }}>{nearest.d60}</div>
          <div className="stat-sub">{nearest.d60_deity} {nearest.d60_changed ? "(Shifts)" : ""}</div>
        </div>
      </div>
    </div>
  );
};
