import React, { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { Compass, Sparkles, X } from "lucide-react";
import { AnimatePresence, motion } from "framer-motion";
import { PLANET_COLOR, type ReadingDepth } from "../types";

interface Props {
  planet: string | null;
  onClose: () => void;
  chart: any;
  readingDepth: ReadingDepth;
  onOpenPlaybook: () => void;
  onOpenVargas: () => void;
}

const PLAIN_DOMAINS: Record<string, string> = {
  Sun: "Vitality, confidence, leadership, father/mentors, and sense of purpose.",
  Moon: "Emotional rhythm, intuition, sleep, home comfort, and mother/caregivers.",
  Mars: "Drive, physical energy, courage, decisive action, and healthy boundaries.",
  Mercury: "Thinking speed, speech, writing, software/analytics, trade, and learning.",
  Jupiter: "Wisdom, mentors, ethics, expansion, optimism, teaching, and compounding luck.",
  Venus: "Relationships, aesthetics, creativity, comfort, diplomacy, and pleasure.",
  Saturn: "Patience, discipline, long-term systems, accountability, and earned mastery.",
  Rahu: "Ambition, novelty, technology, global/foreign reach, and unconventional leaps.",
  Ketu: "Deep precision, detachment, intuition, research, and spiritual focus.",
};

export const PlanetInspectorDrawer: React.FC<Props> = ({
  planet,
  onClose,
  chart,
  readingDepth,
  onOpenPlaybook,
  onOpenVargas,
}) => {
  const lensKey = `${planet || ""}_${readingDepth}`;
  const [lensOverride, setLensOverride] = useState<{ key: string; val: "plain" | "scholar" } | null>(null);
  const lens: "plain" | "scholar" = lensOverride?.key === lensKey ? lensOverride.val : (readingDepth === "scholar" ? "scholar" : "plain");
  const setLens = (val: "plain" | "scholar") => setLensOverride({ key: lensKey, val });

  useEffect(() => {
    if (!planet) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [planet, onClose]);
  const pd = planet ? chart?.planets?.[planet] : null;
  const st = planet ? chart?.states?.[planet] : null;
  const sb = planet ? chart?.shadbala?.shadbala?.[planet] : null;
  const sf = planet ? chart?.vargas?.special_flags?.[planet] : null;
  const kp = planet ? chart?.kp?.planets?.find((x: any) => x.planet === planet) : null;
  const vm = planet ? chart?.vargas?.vimshopaka?.[planet] : null;
  const outAspects = planet ? chart?.aspects?.outgoing?.[planet] || [] : [];
  const inAspects = planet ? chart?.aspects?.incoming?.[planet] || [] : [];

  return createPortal(
    <AnimatePresence>
      {planet && pd && (
        <div style={{ position: "fixed", inset: 0, zIndex: 2220 }} className="no-print">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="drawer-backdrop"
            style={{ zIndex: 2220 }}
            onClick={onClose}
          />
          <motion.aside
            initial={{ x: 48, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: 48, opacity: 0 }}
            transition={{ type: "spring", stiffness: 360, damping: 32 }}
            className="drawer-panel"
            style={{ zIndex: 2230, width: "min(490px, calc(100vw - 24px))" }}
            role="dialog"
            aria-modal="true"
            aria-label={`${planet} Inspector`}
          >
            {/* Header */}
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 10 }}>
              <div>
                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <span
                    style={{
                      width: 14, height: 14, borderRadius: "50%",
                      background: PLANET_COLOR[planet] || "var(--gold)",
                      boxShadow: `0 0 14px ${PLANET_COLOR[planet] || "var(--gold)"}`,
                    }}
                  />
                  <h3 style={{ fontSize: "1.22rem", color: "var(--primary)" }}>{planet}</h3>
                  {st?.dignity && (
                    <span className={`badge ${st.dignity === "Exalted" || st.dignity === "Own Sign" || st.dignity === "Moolatrikona" ? "badge-emerald" : st.dignity === "Debilitated" ? "badge-vermilion" : "badge-muted"}`}>
                      {st.dignity}
                    </span>
                  )}
                </div>
                <div className="mono" style={{ fontSize: "0.75rem", color: "var(--text-muted)", marginTop: 4 }}>
                  {pd.sign} {pd.dms} · {pd.nakshatra} P{pd.pada} ({pd.nakshatra_lord})
                  {pd.house ? ` · H${pd.house}` : ""}
                </div>
              </div>
              <button className="btn btn-sm" aria-label="Close planet inspector" onClick={onClose}>
                <X size={14} />
              </button>
            </div>

            {/* Dual-Audience Lens Switch */}
            <div className="seg seg-spring" style={{ alignSelf: "flex-start" }}>
              <button className={lens === "plain" ? "active" : ""} onClick={() => setLens("plain")}>
                {lens === "plain" && (
                  <motion.span
                    layoutId="inspectorLensPill"
                    className="seg-active-bg"
                    transition={{ type: "spring", stiffness: 400, damping: 34 }}
                  />
                )}
                Plain English View
              </button>
              <button className={lens === "scholar" ? "active" : ""} onClick={() => setLens("scholar")}>
                {lens === "scholar" && (
                  <motion.span
                    layoutId="inspectorLensPill"
                    className="seg-active-bg"
                    transition={{ type: "spring", stiffness: 400, damping: 34 }}
                  />
                )}
                Master Astrologer Data
              </button>
            </div>

            {/* Quick Status Badges */}
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
              {pd.show_retro_badge && <span className="badge badge-primary">Retrograde ({pd.speed_lon}°/d)</span>}
              {pd.is_mean_node && <span className="badge badge-muted">Mean Node</span>}
              {st?.is_combust && <span className="badge badge-vermilion">Combust ({st.sun_separation_deg}° from Sun)</span>}
              {sf?.vargottama && <span className="badge badge-gold">Vargottama (D1=D9)</span>}
              {sf?.pushkara_navamsa && <span className="badge badge-emerald">Pushkara Navamsa</span>}
              {pd.chalit_shifted && <span className="badge badge-gold">Chalit Shift → H{pd.chalit_house}</span>}
              {pd.owned_houses?.length > 0 && <span className="badge badge-muted">Rules {pd.owned_houses.map((x: number) => `H${x}`).join(", ")}</span>}
            </div>

            {lens === "plain" ? (
              <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                <div className="stat-tile">
                  <div className="stat-label" style={{ color: "var(--gold)" }}>What {planet} represents for you</div>
                  <div style={{ fontSize: "0.86rem", marginTop: 4, lineHeight: 1.55 }}>{PLAIN_DOMAINS[planet]}</div>
                </div>

                {sb ? (
                  <div className="stat-tile">
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <span className="stat-label">Stamina Score (Shadbala)</span>
                      <span className={`badge ${sb.is_strong ? "badge-emerald" : "badge-vermilion"} mono`}>
                        {sb.total_rupas} Rupas ({sb.ratio}× baseline · #{sb.rank}/7)
                      </span>
                    </div>
                    <div className="bar-track" style={{ marginTop: 8 }}>
                      <div className="bar-fill" style={{ width: `${Math.min(100, sb.ratio * 65)}%` }} />
                    </div>
                    <div className="stat-sub" style={{ marginTop: 6 }}>
                      {sb.is_strong
                        ? `${planet} delivers steady, dependable results — a reliable strength to lean on.`
                        : `${planet} prefers gentle pacing, clear checklists, and extra rest before big leaps.`}
                    </div>
                  </div>
                ) : (
                  <div className="stat-tile">
                    <div className="stat-label">Lunar Node Mechanism (Shadow Planet)</div>
                    <div className="stat-sub" style={{ marginTop: 5, lineHeight: 1.5 }}>
                      {planet} has no physical mass, so classical Jyotisha reads its strength through its sign lord{" "}
                      <strong>{pd.sign_lord}</strong>{pd.house ? ` (operating in H${pd.house})` : ""} and any planet tightly conjunct or aspecting it.
                    </div>
                  </div>
                )}

                <div className="grid-2" style={{ gap: 8 }}>
                  <div className="stat-tile">
                    <div className="stat-label">Planets it influences</div>
                    <div style={{ fontSize: "0.8rem", marginTop: 4 }}>
                      {outAspects.length
                        ? outAspects.map((a: any) => `${a.target} (H${a.house_offset})`).join(", ")
                        : "None occupied"}
                    </div>
                  </div>
                  <div className="stat-tile">
                    <div className="stat-label">Influenced by</div>
                    <div style={{ fontSize: "0.8rem", marginTop: 4 }}>
                      {inAspects.length ? inAspects.join(", ") : "Unaspected"}
                    </div>
                  </div>
                </div>

                <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                  <button className="btn btn-primary btn-sm" onClick={() => { onOpenPlaybook(); onClose(); }}>
                    <Sparkles size={13} /> Open Remedies & Playbook
                  </button>
                  <button className="btn btn-sm" onClick={() => { onOpenVargas(); onClose(); }}>
                    <Compass size={13} /> Inspect D1–D60 Vargas
                  </button>
                </div>
              </div>
            ) : (
              <div style={{ display: "flex", flexDirection: "column", gap: 11 }}>
                {/* Astronomical Coordinates */}
                <div className="stat-tile">
                  <div className="stat-label" style={{ marginBottom: 6 }}>Astronomical Coordinates (DE441)</div>
                  <div className="num" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6, fontSize: "0.8125rem" }}>
                    <div>Sidereal: <strong>{pd.longitude?.toFixed(4)}°</strong></div>
                    <div>Tropical: <strong>{pd.tropical_longitude?.toFixed(4)}°</strong></div>
                    <div>Speed: <strong>{pd.speed_lon?.toFixed(4)}°/d</strong></div>
                    <div>Declination: <strong>{pd.declination?.toFixed(3)}°</strong></div>
                    <div>Latitude: <strong>{pd.latitude?.toFixed(3)}°</strong></div>
                    <div>Avastha: <strong>{st?.avasthas?.baladi?.split(" ")[0] || "—"} / {st?.avasthas?.jagradadi?.split(" ")[0] || "—"}</strong></div>
                  </div>
                </div>

                {/* Key Divisional Placements */}
                {chart.vargas?.vargas && (
                  <div className="stat-tile">
                    <div className="stat-label" style={{ marginBottom: 6 }}>Key Divisional Charts</div>
                    <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 6, fontSize: "0.8125rem" }}>
                      {["D1", "D2", "D9", "D10"].map((vid) => {
                        const vp = chart.vargas.vargas[vid]?.placements?.[planet];
                        return (
                          <div key={vid} style={{ padding: 6, borderRadius: 8, background: "var(--glass-bg)", border: "1px solid var(--glass-border-outer)" }}>
                            <div style={{ fontWeight: 700, color: "var(--gold)" }}>{vid}</div>
                            <div>{vp?.sign || "—"}</div>
                            <div style={{ fontSize: "0.75rem", color: "var(--text-faint)" }}>{vp?.dignity || ""}</div>
                          </div>
                        );
                      })}
                    </div>
                    {chart.vargas.vargas.D60?.placements?.[planet] && (
                      <div className="num" style={{ fontSize: "0.78rem", marginTop: 6, color: "var(--text-muted)" }}>
                        D60: {chart.vargas.vargas.D60.placements[planet].sign} · Deity: <strong>{chart.vargas.vargas.D60.placements[planet].deity}</strong>
                      </div>
                    )}
                  </div>
                )}

                {/* Full Shadbala Breakdown */}
                {sb && (
                  <div className="stat-tile">
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                      <span className="stat-label">Shadbala 6-Fold Breakdown</span>
                      <span className="num" style={{ fontSize: "0.78rem", fontWeight: 700 }}>
                        {sb.total_rupas}R ({sb.ratio}× req) · Ishta {sb.ishta_phala} / Kashta {sb.kashta_phala}
                      </span>
                    </div>
                    <div className="num" style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 5, fontSize: "0.78rem" }}>
                      <div>Sthana: {sb.sthana}</div>
                      <div>Dig: {sb.dig}</div>
                      <div>Kala: {sb.kala}</div>
                      <div>Chesta: {sb.chesta}</div>
                      <div>Naisargika: {sb.naisargika}</div>
                      <div>Drik: {sb.drik}</div>
                    </div>
                    {sb.sthana_breakdown && (
                      <div className="num" style={{ fontSize: "0.75rem", color: "var(--text-faint)", marginTop: 5 }}>
                        Sthana: Uchcha {sb.sthana_breakdown.uchcha} · Sapta {sb.sthana_breakdown.saptavargaja} · Ojha {sb.sthana_breakdown.ojhayugma} · Kendra {sb.sthana_breakdown.kendradi} · Drek {sb.sthana_breakdown.drekkana}
                      </div>
                    )}
                  </div>
                )}

                {/* Vimshopaka & KP */}
                <div className="grid-2" style={{ gap: 8 }}>
                  {vm && (
                    <div className="stat-tile">
                      <div className="stat-label" style={{ marginBottom: 4 }}>Vimshopaka (/20)</div>
                      <div className="num" style={{ fontSize: "0.78rem" }}>
                        Shad: {vm.Shadvarga} · Sapta: {vm.Saptavarga}<br />
                        Dasha: {vm.Dashavarga} · Shodash: <strong>{vm.Shodashvarga}</strong>
                      </div>
                    </div>
                  )}
                  {kp && (
                    <div className="stat-tile">
                      <div className="stat-label" style={{ marginBottom: 4 }}>KP Stellar Chain</div>
                      <div className="num" style={{ fontSize: "0.78rem" }}>
                        Sign: {kp.sign_lord} · Star: {kp.star_lord}<br />
                        Sub: <strong>{kp.sub_lord}</strong> · SS: {kp.sub_sub_lord}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}
          </motion.aside>
        </div>
      )}
    </AnimatePresence>,
    document.body,
  );
};
