import React from "react";
import { Compass, FileText, Moon, Table2 } from "lucide-react";
import type { ChartStyle, ReadingDepth } from "../types";
import { buildChartTokensBySign } from "../utils/chartTokens";
import { ExplainTerm } from "./ExplainTerm";
import { VedicChartSvg } from "./VedicChartSvg";

interface CoreProps {
  chart: any;
  chartStyle: ChartStyle;
  readingDepth: ReadingDepth;
  highlightedPlanet: string | null;
  onHighlightPlanet: (p: string | null) => void;
  onInspectPlanet: (p: string) => void;
  onExportPdf?: (moduleId: string) => void;
}

const PLANET_PLAIN_ROLES: Record<string, string> = {
  Sun: "Vitality, identity, leadership, purpose",
  Moon: "Emotions, habits, comfort, inner calm",
  Mars: "Drive, courage, energy, conflict style",
  Mercury: "Thinking, communication, learning, business",
  Jupiter: "Wisdom, growth, teaching, optimism",
  Venus: "Relationships, art, harmony, enjoyment",
  Saturn: "Discipline, patience, structure, long-term craft",
  Rahu: "Ambition, curiosity, unfamiliar frontiers",
  Ketu: "Intuition, mastery, simplicity, letting go",
};

export const BirthChartTab: React.FC<CoreProps> = ({
  chart,
  chartStyle,
  readingDepth,
  highlightedPlanet,
  onHighlightPlanet,
  onInspectPlanet,
  onExportPdf,
}) => {
  const known = Boolean(chart?.meta?.birth_time_known && chart?.houses);
  const asc = chart?.houses?.ascendant;
  const d1Placements = { ...chart.planets, ...(known && asc ? { Ascendant: asc } : {}) };
  const d1Tokens = buildChartTokensBySign(d1Placements, chart.states, chart.vargas?.special_flags, known);
  const savBadges: Record<number, string> | undefined = known && chart.ashtakavarga?.sav
    ? Object.fromEntries(chart.ashtakavarga.sav.map((v: number, i: number) => [i, String(v)]))
    : undefined;
  const d9 = known ? chart?.vargas?.vargas?.D9 : null;
  const d9Tokens = d9 ? buildChartTokensBySign(d9.placements, undefined, undefined, true) : null;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 12, flexWrap: "wrap" }}>
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <Compass size={18} style={{ color: "var(--gold)" }} aria-hidden="true" />
              <h1 style={{ fontSize: "1.38rem", color: "var(--primary)", margin: 0 }}>Birth Chart (Kundali)</h1>
            </div>
            <p style={{ marginTop: 6, color: "var(--text-muted)", fontSize: "0.93rem", lineHeight: 1.6, maxWidth: "68ch" }}>
              {readingDepth === "plain"
                ? "Your Birth Chart (D1) is a snapshot of where every planet stood in the sky when you were born. The companion D9 chart looks deeper beneath the surface at long-term growth and partnerships. Click any planet badge to inspect it."
                : readingDepth === "scholar"
                ? `Sidereal Rashi (D1) & Navamsa (D9) computed via ${chart.meta.engine} · ${chart.meta.ayanamsa} (${chart.audit?.ayanamsa_dms || ""}) · ${chart.meta.house_system} houses · ${chart.meta.node_mode} nodes.`
                : "Interactive D1 Rashi and D9 Navamsa charts computed deterministically from your birth time, coordinates, and selected Ayanamsa. Hover or click any planet to cross-highlight both charts."}
            </p>
          </div>
          {onExportPdf && (
            <button type="button" className="btn btn-sm" onClick={() => onExportPdf("birth_chart")}>
              <FileText size={13} /> Export Charts PDF
            </button>
          )}
        </div>

        <div style={{ display: "flex", gap: 16, flexWrap: "wrap", marginTop: 12, fontSize: "0.84rem", color: "var(--text-secondary)" }}>
          <span>
            <ExplainTerm term="Lagna" label={known ? `Lagna: ${asc.sign}` : "Lagna: Withheld (time unknown)"} />
          </span>
          <span aria-hidden="true">·</span>
          <span>
            <ExplainTerm term="Rashi" label={`Moon: ${chart.planets.Moon.sign}`} />
          </span>
          <span aria-hidden="true">·</span>
          <span>
            <ExplainTerm term="Nakshatra" label={`Star: ${chart.planets.Moon.nakshatra} P${chart.planets.Moon.pada}`} />
          </span>
          <span aria-hidden="true">·</span>
          <span className="num">Style: {chartStyle.charAt(0).toUpperCase() + chartStyle.slice(1)} Indian</span>
        </div>
      </div>

      {!known && (
        <div className="banner banner-warn">
          <strong>Birth time unknown:</strong> Showing a sign-only reference wheel. Exact Ascendant (Lagna), houses, and D9 Navamsa are intentionally withheld so we never guess false placements.
        </div>
      )}

      <div className="grid-2" style={{ gap: 16 }}>
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 10 }}>
            <h2 style={{ fontSize: "1.08rem", color: "var(--primary)", margin: 0 }}>D1 Rashi Chart</h2>
            <span style={{ fontSize: "0.78rem", color: "var(--text-faint)" }}>Main life blueprint</span>
          </div>
          <VedicChartSvg
            style={chartStyle}
            title="D1 RASHI"
            subtitle={known ? `${asc.sign} Lagna · ${asc.dms}` : "Sign-only"}
            ascSignId={known ? asc.sign_id : null}
            planetsBySign={d1Tokens}
            badgeBySign={savBadges}
            highlightedPlanet={highlightedPlanet}
            onHighlightPlanet={onHighlightPlanet}
            onInspectPlanet={onInspectPlanet}
          />
          <p style={{ marginTop: 10, fontSize: "0.83rem", color: "var(--text-muted)", lineHeight: 1.55 }}>
            <strong>How to read:</strong> Each numbered compartment holds a zodiac sign. Planets grouped together share that house and blend their themes. Click a planet code (e.g., <code>Sa</code> or <code>Me</code>) to open its plain-English inspector.
          </p>
        </div>

        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 10 }}>
            <h2 style={{ fontSize: "1.08rem", color: "var(--primary)", margin: 0 }}>D9 Navamsa Chart</h2>
            <span style={{ fontSize: "0.78rem", color: "var(--text-faint)" }}>Inner strength & partnerships</span>
          </div>
          {d9 && d9Tokens ? (
            <>
              <VedicChartSvg
                style={chartStyle}
                title="D9 NAVAMSA"
                subtitle={`${d9.placements.Ascendant.sign} Lagna`}
                ascSignId={d9.asc_sign_id}
                planetsBySign={d9Tokens}
                highlightedPlanet={highlightedPlanet}
                onHighlightPlanet={onHighlightPlanet}
                onInspectPlanet={onInspectPlanet}
              />
              <p style={{ marginTop: 10, fontSize: "0.83rem", color: "var(--text-muted)", lineHeight: 1.55 }}>
                <strong>Why it matters:</strong> <ExplainTerm term="Navamsa" /> confirms whether a planet’s promise in D1 stays durable over time. Planets matching the same sign in D1 and D9 are <ExplainTerm term="Vargottama" />.
              </p>
            </>
          ) : (
            <div style={{ padding: 48, textAlign: "center", color: "var(--text-muted)" }}>
              Enter an exact birth time in Birth Details (top bar) to compute your D9 Navamsa chart.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export const PlanetaryPositionsTab: React.FC<CoreProps> = ({
  chart,
  readingDepth,
  highlightedPlanet,
  onHighlightPlanet,
  onInspectPlanet,
  onExportPdf,
}) => {
  const known = Boolean(chart?.meta?.birth_time_known && chart?.houses);
  const planetOrder = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 12, flexWrap: "wrap" }}>
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <Table2 size={18} style={{ color: "var(--gold)" }} aria-hidden="true" />
              <h1 style={{ fontSize: "1.38rem", color: "var(--primary)", margin: 0 }}>Planetary Positions</h1>
            </div>
            <p style={{ marginTop: 6, color: "var(--text-muted)", fontSize: "0.93rem", lineHeight: 1.6, maxWidth: "68ch" }}>
              {readingDepth === "plain"
                ? "Every planet reflects a different side of life. Click any row to read a clear explanation of how that planet behaves in your chart."
                : "Exact sidereal longitudes, house placements, Nakshatra Padas, classical dignity, retrograde/combustion flags, and Shadbala ratios. Hover or click any planet to inspect."}
            </p>
          </div>
          {onExportPdf && (
            <button type="button" className="btn btn-sm" onClick={() => onExportPdf("planetary_positions")}>
              <FileText size={13} /> Export Table PDF
            </button>
          )}
        </div>
      </div>

      <div className="card">
        <div className="table-wrap">
          <table className="data">
          <thead>
            <tr>
              <th>Body</th>
              <th>Sign</th>
              <th>Degree</th>
              <th>House</th>
              <th>Nakshatra / Pada</th>
              <th>Status & Dignity</th>
              <th>Shadbala</th>
              {readingDepth !== "scholar" && <th>What It Represents</th>}
            </tr>
          </thead>
          <tbody>
            {known && chart.houses?.ascendant && (
              <tr>
                <td><strong>Ascendant</strong></td>
                <td>{chart.houses.ascendant.sign}</td>
                <td className="num">{chart.houses.ascendant.dms}</td>
                <td className="num">H1</td>
                <td>{chart.houses.ascendant.nakshatra} P{chart.houses.ascendant.pada}</td>
                <td>Rising sign anchor</td>
                <td>—</td>
                {readingDepth !== "scholar" && <td style={{ color: "var(--text-muted)" }}>Outer style & life frame</td>}
              </tr>
            )}
            {planetOrder.map((pname) => {
              const pd = chart.planets[pname];
              if (!pd) return null;
              const st = chart.states?.[pname] || {};
              const sb = chart.shadbala?.shadbala?.[pname];
              const isHighlighted = highlightedPlanet === pname;
              const badges: string[] = [];
              if (pd.show_retro_badge) badges.push("Retrograde");
              if (st.is_combust) badges.push("Combust");
              if (st.is_vargottama) badges.push("Vargottama");
              if (pd.is_mean_node) badges.push("Mean Node");
              return (
                <tr
                  key={pname}
                  onMouseEnter={() => onHighlightPlanet(pname)}
                  onMouseLeave={() => onHighlightPlanet(null)}
                  onClick={() => onInspectPlanet(pname)}
                  style={{
                    cursor: "pointer",
                    background: isHighlighted ? "var(--gold-soft)" : undefined,
                  }}
                >
                  <td><strong style={{ color: "var(--primary)" }}>{pname}</strong></td>
                  <td>{pd.sign}</td>
                  <td className="num" style={{ whiteSpace: "nowrap" }}>{pd.dms}</td>
                  <td className="num">{pd.house ? `H${pd.house}` : "—"}</td>
                  <td>
                    {pd.nakshatra} <span className="num" style={{ color: "var(--text-faint)" }}>P{pd.pada}</span>
                  </td>
                  <td>
                    <span>{st.dignity || "—"}</span>
                    {badges.length > 0 && (
                      <div style={{ fontSize: "0.75rem", color: "var(--gold)" }}>{badges.join(" · ")}</div>
                    )}
                  </td>
                  <td className="num" style={{ whiteSpace: "nowrap" }}>
                    {sb ? (
                      <>
                        <span>{sb.total_rupas}R</span>{" "}
                        <span style={{ color: sb.ratio >= 1.0 ? "var(--sage, #145e36)" : "var(--gold)" }}>
                          ({sb.ratio}×)
                        </span>
                      </>
                    ) : "—"}
                  </td>
                  {readingDepth !== "scholar" && (
                    <td style={{ color: "var(--text-muted)", fontSize: "0.84rem" }}>
                      {PLANET_PLAIN_ROLES[pname]}
                    </td>
                  )}
                </tr>
              );
            })}
          </tbody>
        </table>
        </div>
      </div>
    </div>
  );
};

export const NakshatraTab: React.FC<CoreProps> = ({
  chart,
  readingDepth,
  onInspectPlanet,
  onExportPdf,
}) => {
  const moon = chart.planets.Moon;
  const pn = chart.panchanga?.nakshatra || {};
  const planetOrder = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 12, flexWrap: "wrap" }}>
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <Moon size={18} style={{ color: "var(--gold)" }} aria-hidden="true" />
              <h1 style={{ fontSize: "1.38rem", color: "var(--primary)", margin: 0 }}>Nakshatra & Lunar Profile</h1>
            </div>
            <p style={{ marginTop: 6, color: "var(--text-muted)", fontSize: "0.93rem", lineHeight: 1.6, maxWidth: "68ch" }}>
              {readingDepth === "plain"
                ? "Beyond zodiac signs, Vedic astrology divides the sky into 27 subtle star constellations called Nakshatras. Your Moon's star shapes emotional rhythm, instincts, and compatibility."
                : "Janma Nakshatra coordinates, ruling planetary lord, Pada mapping to Navamsa, and star-mansion placements for every planet in the chart."}
            </p>
          </div>
          {onExportPdf && (
            <button type="button" className="btn btn-sm" onClick={() => onExportPdf("nakshatra")}>
              <FileText size={13} /> Export Nakshatra PDF
            </button>
          )}
        </div>

        <div className="grid-3" style={{ gap: 12, marginTop: 14 }}>
          <div style={{ background: "var(--glass-bg-soft)", border: "1px solid var(--glass-border-outer)", borderRadius: 12, padding: 14 }}>
            <div style={{ fontSize: "0.78rem", color: "var(--text-faint)" }}>Janma Nakshatra (Birth Star)</div>
            <div style={{ fontSize: "1.28rem", fontWeight: 700, color: "var(--primary)", marginTop: 4 }}>
              {moon.nakshatra} · Pada {moon.pada}
            </div>
            <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", marginTop: 4 }}>
              Moon in {moon.sign} ({moon.dms})
            </div>
          </div>
          <div style={{ background: "var(--glass-bg-soft)", border: "1px solid var(--glass-border-outer)", borderRadius: 12, padding: 14 }}>
            <div style={{ fontSize: "0.78rem", color: "var(--text-faint)" }}>Nakshatra Ruler (Dasha Anchor)</div>
            <div style={{ fontSize: "1.28rem", fontWeight: 700, color: "var(--primary)", marginTop: 4 }}>
              {moon.nakshatra_lord}
            </div>
            <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", marginTop: 4 }}>
              Starts your 120-year Vimshottari cycle
            </div>
          </div>
          <div style={{ background: "var(--glass-bg-soft)", border: "1px solid var(--glass-border-outer)", borderRadius: 12, padding: 14 }}>
            <div style={{ fontSize: "0.78rem", color: "var(--text-faint)" }}>Progress Through Star</div>
            <div className="num" style={{ fontSize: "1.28rem", fontWeight: 700, color: "var(--primary)", marginTop: 4 }}>
              {Math.round((moon.nak_progress || 0) * 100)}%
            </div>
            <div style={{ fontSize: "0.82rem", color: "var(--text-muted)", marginTop: 4 }}>
              {[pn.deity && `Deity: ${pn.deity}`, pn.gana && `Gana: ${pn.gana}`].filter(Boolean).join(" · ") || "Lunar mansion profile"}
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <h2 style={{ fontSize: "1.06rem", color: "var(--primary)", margin: "0 0 10px" }}>All Planetary Nakshatras</h2>
        <div className="table-wrap">
          <table className="data">
          <thead>
            <tr>
              <th>Planet</th>
              <th>Sign</th>
              <th>Nakshatra</th>
              <th>Pada</th>
              <th>Star Lord</th>
              <th>Degree in Star</th>
            </tr>
          </thead>
          <tbody>
            {planetOrder.map((pname) => {
              const pd = chart.planets[pname];
              if (!pd) return null;
              return (
                <tr
                  key={pname}
                  tabIndex={0}
                  role="button"
                  aria-label={`Inspect ${pname}`}
                  onClick={() => onInspectPlanet(pname)}
                  onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onInspectPlanet(pname); } }}
                  style={{ cursor: "pointer" }}
                >
                  <td><strong style={{ color: "var(--primary)" }}>{pname}</strong></td>
                  <td>{pd.sign}</td>
                  <td>{pd.nakshatra}</td>
                  <td className="num">Pada {pd.pada}</td>
                  <td>{pd.nakshatra_lord}</td>
                  <td className="num">{typeof pd.deg_in_nak === "number" ? `${pd.deg_in_nak.toFixed(2)}°` : "—"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        </div>
      </div>
    </div>
  );
};
