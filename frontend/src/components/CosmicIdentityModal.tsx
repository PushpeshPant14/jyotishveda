import React, { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Download, EyeOff, X } from "lucide-react";
import { PLANET_ABBR, PLANET_COLOR, SIGN_ABBR } from "../types";
import { getActiveDasha } from "../utils/dasha";

interface Props {
  open: boolean;
  onClose: () => void;
  chart: any;
  selectedDate: string;
  theme: "light" | "dark";
}

export const CosmicIdentityModal: React.FC<Props> = ({ open, onClose, chart, selectedDate, theme }) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [format, setFormat] = useState<"portrait" | "landscape">("portrait");
  const [privacy, setPrivacy] = useState(true);

  useEffect(() => {
    if (!open || !chart || !canvasRef.current) return;
    const canvas = canvasRef.current;
    const W = format === "portrait" ? 1080 : 1200;
    const H = format === "portrait" ? 1350 : 630;
    canvas.width = W;
    canvas.height = H;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const isDark = theme === "dark";
    // Gradient cosmic background
    const bg = ctx.createLinearGradient(0, 0, W, H);
    if (isDark) {
      bg.addColorStop(0, "#080c1b");
      bg.addColorStop(0.55, "#111936");
      bg.addColorStop(1, "#1e1635");
    } else {
      bg.addColorStop(0, "#faf4ea");
      bg.addColorStop(0.55, "#f3e8d6");
      bg.addColorStop(1, "#e8edf8");
    }
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Aurora glow orbs
    const g1 = ctx.createRadialGradient(W * 0.2, H * 0.2, 20, W * 0.2, H * 0.2, W * 0.55);
    g1.addColorStop(0, isDark ? "rgba(79,70,229,0.28)" : "rgba(253,198,137,0.45)");
    g1.addColorStop(1, "transparent");
    ctx.fillStyle = g1;
    ctx.fillRect(0, 0, W, H);

    const g2 = ctx.createRadialGradient(W * 0.85, H * 0.85, 20, W * 0.85, H * 0.85, W * 0.5);
    g2.addColorStop(0, isDark ? "rgba(224,179,84,0.22)" : "rgba(173,198,255,0.42)");
    g2.addColorStop(1, "transparent");
    ctx.fillStyle = g2;
    ctx.fillRect(0, 0, W, H);

    // Glass Frame Card
    const pad = format === "portrait" ? 64 : 44;
    ctx.fillStyle = isDark ? "rgba(18,23,42,0.62)" : "rgba(255,253,248,0.68)";
    ctx.strokeStyle = isDark ? "rgba(230,186,94,0.42)" : "rgba(166,105,10,0.34)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.roundRect(pad, pad, W - pad * 2, H - pad * 2, 36);
    ctx.fill();
    ctx.stroke();

    const textPrimary = isDark ? "#f4efe4" : "#1c2c5b";
    const textMuted = isDark ? "#b8c1d9" : "#4b5268";
    const gold = isDark ? "#e6ba5e" : "#a6690a";

    const asc = chart.houses?.ascendant;
    const moon = chart.planets.Moon;
    const topYoga = chart.yogas?.yogas?.[0]?.name || "Balanced Chart";
    const dasha = getActiveDasha(chart, selectedDate);
    const nameLabel = privacy ? "Cosmic Identity Card" : chart.meta.name;

    // Mini Orrery Drawing
    const ocx = format === "portrait" ? W / 2 : W - 280;
    const ocy = format === "portrait" ? 560 : H / 2;
    const orR = format === "portrait" ? 210 : 175;
    ctx.strokeStyle = isDark ? "rgba(230,186,94,0.35)" : "rgba(166,105,10,0.35)";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.arc(ocx, ocy, orR, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(ocx, ocy, orR * 0.72, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(ocx, ocy, orR * 0.44, 0, Math.PI * 2);
    ctx.stroke();

    // Sign ticks & planets
    SIGN_ABBR.forEach((s, i) => {
      const ang = ((i * 30 + 15 - 90) * Math.PI) / 180;
      ctx.fillStyle = textMuted;
      ctx.font = "600 13px 'Plus Jakarta Sans', sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(s, ocx + (orR + 18) * Math.cos(ang), ocy + (orR + 18) * Math.sin(ang));
    });
    const pKeys = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"];
    pKeys.forEach((p, i) => {
      const pd = chart.planets[p];
      if (!pd) return;
      const rad = orR * (0.34 + (i / 9) * 0.6);
      const ang = ((pd.longitude - 90) * Math.PI) / 180;
      const px = ocx + rad * Math.cos(ang);
      const py = ocy + rad * Math.sin(ang);
      ctx.fillStyle = PLANET_COLOR[p];
      ctx.beginPath();
      ctx.arc(px, py, 13, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#fff";
      ctx.font = "700 11px 'Plus Jakarta Sans', sans-serif";
      ctx.fillText(PLANET_ABBR[p], px, py + 0.5);
    });

    // Typography Block
    const tx = format === "portrait" ? W / 2 : pad + 56;
    ctx.textAlign = format === "portrait" ? "center" : "left";
    ctx.fillStyle = gold;
    ctx.font = "700 18px 'Plus Jakarta Sans', sans-serif";
    ctx.fillText("JYOTISHVEDA · DE441 VERIFIED", tx, format === "portrait" ? 132 : 122);

    ctx.fillStyle = textPrimary;
    ctx.font = `700 ${format === "portrait" ? 50 : 42}px Georgia, serif`;
    ctx.fillText(nameLabel, tx, format === "portrait" ? 196 : 178);

    ctx.fillStyle = textMuted;
    ctx.font = "500 20px 'Plus Jakarta Sans', sans-serif";
    ctx.fillText(
      privacy ? "Birth details hidden (Privacy Mode)" : `${chart.meta.input_local} · ${chart.meta.location}`,
      tx,
      format === "portrait" ? 240 : 218,
    );

    // Key Stats Rows
    const items = [
      ["LAGNA (ASCENDANT)", asc ? `${asc.sign} · ${asc.nakshatra}` : "Time Unknown"],
      ["MOON & NAKSHATRA", `${moon.sign} · ${moon.nakshatra} P${moon.pada}`],
      ["TOP STRENGTH YOGA", topYoga],
      ["ACTIVE CHAPTER", dasha ? `${dasha.md} – ${dasha.ad} (${dasha.pd})` : "—"],
    ];

    if (format === "portrait") {
      items.forEach(([lbl, val], idx) => {
        const y = 890 + idx * 92;
        ctx.fillStyle = gold;
        ctx.font = "700 15px 'Plus Jakarta Sans', sans-serif";
        ctx.fillText(lbl, tx, y);
        ctx.fillStyle = textPrimary;
        ctx.font = "700 30px Georgia, serif";
        ctx.fillText(val, tx, y + 36);
      });
    } else {
      items.forEach(([lbl, val], idx) => {
        const y = 290 + idx * 68;
        ctx.fillStyle = gold;
        ctx.font = "700 13px 'Plus Jakarta Sans', sans-serif";
        ctx.fillText(lbl, tx, y);
        ctx.fillStyle = textPrimary;
        ctx.font = "700 24px Georgia, serif";
        ctx.fillText(val, tx, y + 28);
      });
    }

    // Footer badge
    ctx.fillStyle = textMuted;
    ctx.font = "500 14px 'Plus Jakarta Sans', sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(
      `Ayanamsa: ${chart.meta.ayanamsa} ${chart.audit?.ayanamsa_dms || ""} · SAV ${chart.ashtakavarga?.sav_total || "—"}/337`,
      W / 2,
      H - pad - 28,
    );
  }, [open, chart, format, privacy, theme, selectedDate]);

  if (!open) return null;

  const download = () => {
    const c = canvasRef.current;
    if (!c) return;
    const link = document.createElement("a");
    link.download = `jyotishveda-card-${format}.png`;
    link.href = c.toDataURL("image/png");
    link.click();
  };

  return createPortal(
    <div className="drawer-backdrop" onClick={onClose} style={{ display: "grid", placeItems: "center", padding: 16 }}>
      <div
        className="glass-picker-sheet"
        style={{ width: "min(620px, 96vw)", maxHeight: "92vh", overflowY: "auto" }}
        onClick={(e) => e.stopPropagation()}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
          <h3 style={{ fontSize: "1rem", color: "var(--primary)" }}>Export Cosmic Identity Card</h3>
          <button className="btn btn-sm" style={{ padding: 4 }} aria-label="Close export card modal" onClick={onClose}><X size={14} /></button>
        </div>

        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8, marginBottom: 12 }}>
          <div className="seg">
            <button className={format === "portrait" ? "active" : ""} onClick={() => setFormat("portrait")}>Portrait (1080×1350)</button>
            <button className={format === "landscape" ? "active" : ""} onClick={() => setFormat("landscape")}>Landscape (1200×630)</button>
          </div>
          <label style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.78rem", cursor: "pointer" }}>
            <input type="checkbox" checked={privacy} onChange={(e) => setPrivacy(e.target.checked)} />
            <EyeOff size={13} /> Privacy Mode (Hide date/time/city)
          </label>
        </div>

        <canvas
          ref={canvasRef}
          style={{
            width: "100%",
            maxHeight: "56vh",
            objectFit: "contain",
            borderRadius: 16,
            border: "1px solid var(--glass-border-outer)",
            display: "block",
            background: "var(--bg-base)",
          }}
        />

        <div style={{ display: "flex", justifyContent: "flex-end", gap: 8, marginTop: 12 }}>
          <button className="btn" onClick={onClose}>Cancel</button>
          <button className="btn btn-primary" onClick={download}><Download size={14} /> Download High-Res PNG</button>
        </div>
      </div>
    </div>,
    document.body,
  );
};
