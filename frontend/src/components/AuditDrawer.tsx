import React, { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { Check, CheckCircle2, Copy, ShieldCheck, X, XCircle } from "lucide-react";

interface Props {
  open: boolean;
  onClose: () => void;
  chart: any;
  onCopySuccess?: () => void;
}

export const AuditDrawer: React.FC<Props> = ({ open, onClose, chart, onCopySuccess }) => {
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open || !chart) return null;
  const audit = chart.audit || {};
  const checks = audit.checks || [];
  const passedCount = checks.filter((c: any) => c.passed).length;

  const copySummary = () => {
    const lines = [
      `JyotishVeda Astronomical Audit — ${chart.meta.name}`,
      `Date/Time: ${chart.meta.input_local} (${chart.meta.timezone}) | ${chart.meta.location}`,
      `Engine: ${audit.ephemeris_engine} v${audit.ephemeris_version}`,
      `JD UT: ${audit.julian_day_ut} | JD ET: ${audit.julian_day_et} | Delta-T: ${audit.delta_t_seconds} s | LST: ${audit.lst_hms}`,
      `Ayanamsa (${chart.meta.ayanamsa}): ${audit.ayanamsa_dms} (w/ nutation: ${audit.ayanamsa_with_nutation_dms})`,
      `Sunrise/Set: ${chart.panchanga.sun_times.sunrise?.slice(11, 19)} / ${chart.panchanga.sun_times.sunset?.slice(11, 19)} (elev ${audit.elevation_m} m)`,
      `Checks: ${passedCount}/${checks.length} PASSED` + (chart.ashtakavarga ? ` | SAV ${chart.ashtakavarga.sav_total}/337` : ""),
    ];
    navigator.clipboard?.writeText(lines.join("\n")).then(() => {
      setCopied(true);
      onCopySuccess?.();
      window.setTimeout(() => setCopied(false), 2000);
    }).catch(() => {});
  };

  return createPortal(
    <div style={{ position: "fixed", inset: 0, zIndex: 2200 }}>
      <div className="drawer-backdrop no-print" onClick={onClose} />
      <aside className="drawer-panel no-print" role="dialog" aria-modal="true" aria-label="Calculation Verification Audit">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <ShieldCheck size={20} style={{ color: "var(--emerald)" }} />
            <h3 style={{ fontSize: "1.02rem", color: "var(--primary)" }}>Calculation Audit</h3>
          </div>
          <div style={{ display: "flex", gap: 6 }}>
            <button className="btn btn-sm" onClick={copySummary} title="Copy verification summary for consultations">
              {copied ? <Check size={13} /> : <Copy size={13} />} {copied ? "Copied" : "Copy Audit"}
            </button>
            <button className="btn btn-sm" onClick={onClose} aria-label="Close Audit Drawer">
              <X size={14} />
            </button>
          </div>
        </div>

        <div className="banner banner-info" style={{ fontSize: "0.78rem" }}>
          All positions are computed deterministically with <strong>zero LLM math</strong>. Cross-check every astronomical parameter below against Jagannatha Hora or astro.com.
        </div>

        {/* Engine Telemetry */}
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
          <div className="stat-tile">
            <div className="stat-label">Ephemeris Engine</div>
            <div style={{ fontWeight: 700, fontSize: "0.8rem", marginTop: 2 }}>Swiss Eph 3 (DE441)</div>
            <div className="stat-sub mono">v{audit.ephemeris_version || "3.02"}</div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">Julian Day (UT / ET)</div>
            <div className="mono" style={{ fontWeight: 700, fontSize: "0.78rem", marginTop: 2 }}>{audit.julian_day_ut}</div>
            <div className="stat-sub mono">ET {audit.julian_day_et}</div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">Sidereal Time (LST)</div>
            <div className="mono" style={{ fontWeight: 700, fontSize: "0.82rem", marginTop: 2 }}>{audit.lst_hms}</div>
            <div className="stat-sub mono">GMST {audit.gmst_hms}</div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">Delta-T (ΔT)</div>
            <div className="mono" style={{ fontWeight: 700, fontSize: "0.82rem", marginTop: 2 }}>{audit.delta_t_seconds} s</div>
            <div className="stat-sub">TT − UT1 correction</div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">Ayanamsa ({chart.meta.ayanamsa})</div>
            <div className="mono" style={{ fontWeight: 700, fontSize: "0.8rem", marginTop: 2 }}>{audit.ayanamsa_dms}</div>
            <div className="stat-sub mono">w/ nut: {audit.ayanamsa_with_nutation_dms}</div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">Dasha Year Length</div>
            <div className="mono" style={{ fontWeight: 700, fontSize: "0.82rem", marginTop: 2 }}>{chart.meta.dasha_year_days} d</div>
            <div className="stat-sub">{chart.meta.dasha_year_days === 360 ? "Savana Year" : "Gregorian/Julian"}</div>
          </div>
        </div>

        <div className="stat-tile">
          <div className="stat-label">Sunrise / Sunset Formula</div>
          <div style={{ fontSize: "0.79rem", fontWeight: 600, marginTop: 2 }}>{audit.sunrise_formula}</div>
          <div className="stat-sub mono">
            {audit.coordinates} · Elevation {audit.elevation_m} m · {audit.node_type}
          </div>
        </div>

        {/* Sanity Checks */}
        <div>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
            <strong style={{ fontSize: "0.83rem" }}>Automated Integrity Checks</strong>
            <span className="badge badge-emerald mono">{passedCount}/{checks.length} Passed</span>
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
            {checks.map((ch: any) => (
              <div
                key={ch.id}
                style={{
                  display: "flex", alignItems: "flex-start", gap: 9,
                  padding: "9px 11px", borderRadius: 12,
                  background: "var(--glass-bg-soft)",
                  border: `1px solid ${ch.passed ? "color-mix(in srgb, var(--emerald) 30%, transparent)" : "var(--vermilion)"}`,
                }}
              >
                {ch.passed ? (
                  <CheckCircle2 size={16} style={{ color: "var(--emerald)", flexShrink: 0, marginTop: 2 }} />
                ) : (
                  <XCircle size={16} style={{ color: "var(--vermilion)", flexShrink: 0, marginTop: 2 }} />
                )}
                <div>
                  <div style={{ fontWeight: 700, fontSize: "0.8rem" }}>{ch.label}</div>
                  <div className="num" style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{ch.detail}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </aside>
    </div>,
    document.body,
  );
};
