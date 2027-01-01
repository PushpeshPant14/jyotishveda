import React from "react";
import { type ChartPlanetToken, type ChartStyle, SIGN_ABBR, SIGN_NAMES } from "../types";

interface Props {
  style: ChartStyle;
  title?: string;
  subtitle?: string;
  ascSignId: number | null;
  planetsBySign: Record<number, ChartPlanetToken[]>;
  badgeBySign?: Record<number, string>;
  selectedSign?: number | null;
  onSelectSign?: (signId: number) => void;
  highlightedPlanet?: string | null;
  onHighlightPlanet?: (planetKey: string | null) => void;
  onInspectPlanet?: (planetKey: string) => void;
  size?: number | string;
  compact?: boolean;
}

// Carefully tuned centroids & badge coordinates with zero border/number overlap
const NORTH_SLOTS: { house: number; cx: number; cy: number; numX: number; numY: number; bx: number; by: number }[] = [
  { house: 1, cx: 180, cy: 84, numX: 180, numY: 162, bx: 180, by: 22 },
  { house: 2, cx: 90, cy: 38, numX: 90, numY: 75, bx: 28, by: 14 },
  { house: 3, cx: 38, cy: 90, numX: 75, numY: 94, bx: 16, by: 26 },
  { house: 4, cx: 84, cy: 180, numX: 160, numY: 184, bx: 22, by: 184 },
  { house: 5, cx: 38, cy: 270, numX: 75, numY: 274, bx: 16, by: 334 },
  { house: 6, cx: 90, cy: 322, numX: 90, numY: 290, bx: 28, by: 348 },
  { house: 7, cx: 180, cy: 276, numX: 180, numY: 204, bx: 180, by: 342 },
  { house: 8, cx: 270, cy: 322, numX: 270, numY: 290, bx: 332, by: 348 },
  { house: 9, cx: 322, cy: 270, numX: 285, numY: 274, bx: 344, by: 334 },
  { house: 10, cx: 276, cy: 180, numX: 200, numY: 184, bx: 338, by: 184 },
  { house: 11, cx: 322, cy: 90, numX: 285, numY: 94, bx: 344, by: 26 },
  { house: 12, cx: 270, cy: 38, numX: 270, numY: 75, bx: 332, by: 14 },
];

const SOUTH_CELLS: { signId: number; col: number; row: number }[] = [
  { signId: 11, col: 0, row: 0 }, { signId: 0, col: 1, row: 0 }, { signId: 1, col: 2, row: 0 }, { signId: 2, col: 3, row: 0 },
  { signId: 10, col: 0, row: 1 }, { signId: 3, col: 3, row: 1 },
  { signId: 9, col: 0, row: 2 }, { signId: 4, col: 3, row: 2 },
  { signId: 8, col: 0, row: 3 }, { signId: 7, col: 1, row: 3 }, { signId: 6, col: 2, row: 3 }, { signId: 5, col: 3, row: 3 },
];

const EAST_CENTERS: { signId: number; cx: number; cy: number; poly: string; lx: number; ly: number }[] = [
  { signId: 0, cx: 180, cy: 56, poly: "105,0 255,0 255,105 105,105", lx: 180, ly: 18 },
  { signId: 1, cx: 70, cy: 32, poly: "0,0 105,0 105,105", lx: 84, ly: 14 },
  { signId: 2, cx: 32, cy: 70, poly: "0,0 105,105 0,105", lx: 18, ly: 94 },
  { signId: 3, cx: 52, cy: 180, poly: "0,105 105,105 105,255 0,255", lx: 52, ly: 120 },
  { signId: 4, cx: 32, cy: 290, poly: "0,255 105,255 0,360", lx: 18, ly: 268 },
  { signId: 5, cx: 70, cy: 328, poly: "105,255 105,360 0,360", lx: 84, ly: 348 },
  { signId: 6, cx: 180, cy: 304, poly: "105,255 255,255 255,360 105,360", lx: 180, ly: 345 },
  { signId: 7, cx: 290, cy: 328, poly: "255,255 360,360 255,360", lx: 276, ly: 348 },
  { signId: 8, cx: 328, cy: 290, poly: "255,255 360,255 360,360", lx: 342, ly: 268 },
  { signId: 9, cx: 308, cy: 180, poly: "255,105 360,105 360,255 255,255", lx: 308, ly: 120 },
  { signId: 10, cx: 328, cy: 70, poly: "255,105 360,0 360,105", lx: 342, ly: 94 },
  { signId: 11, cx: 290, cy: 32, poly: "255,0 360,0 255,105", lx: 276, ly: 14 },
];

function formatToken(t: ChartPlanetToken, compact: boolean): string {
  const rx = t.retrograde ? "ᴿ" : "";
  const cm = t.combust ? "ᶜ" : "";
  const vg = t.vargottama ? "ⱽ" : "";
  if (compact) return `${t.label}${rx}`;
  return `${t.label}${rx}${cm}${vg}`;
}

const VedicChartSvgInner: React.FC<Props> = ({
  style,
  title,
  subtitle,
  ascSignId,
  planetsBySign,
  badgeBySign,
  selectedSign,
  onSelectSign,
  highlightedPlanet,
  onHighlightPlanet,
  onInspectPlanet,
  size = "100%",
  compact = false,
}) => {
  const baseAsc = ascSignId ?? 0;
  const lineW = compact ? 1.8 : 1.4;
  // Clean uppercase display label (fixes "DI RASHI" typo & eliminates stray braces!)
  const cleanTitle = (title || "D1 Rashi").replace(/[{}]/g, "").trim();
  const cleanSub = (subtitle || "").replace(/[{}]/g, "").trim();

  const renderPlanetCluster = (tokens: ChartPlanetToken[], cx: number, cy: number, maxPerRow = 3) => {
    if (!tokens.length) return null;
    const dense = tokens.length >= 4;
    const fs = compact ? (dense ? 10.5 : 12.2) : (dense ? 10.8 : 12.2);
    const perRow = tokens.length > 6 ? 3 : tokens.length > 3 ? 2 : Math.min(maxPerRow, tokens.length);
    const rows: ChartPlanetToken[][] = [];
    for (let i = 0; i < tokens.length; i += perRow) rows.push(tokens.slice(i, i + perRow));
    const rowH = compact ? 13.5 : dense ? 16 : 18.5;
    const gap = compact ? 25 : dense ? 29 : 34;
    const startY = cy - ((rows.length - 1) * rowH) / 2;

    return rows.map((row, ri) => {
      const startX = cx - ((row.length - 1) * gap) / 2;
      return row.map((tok, ci) => {
        const x = startX + ci * gap;
        const y = startY + ri * rowH;
        const pKey = tok.key || tok.label;
        const isHit = highlightedPlanet && (highlightedPlanet === pKey || highlightedPlanet === tok.label);
        const dimmed = highlightedPlanet && !isHit;
        return (
          <g
            key={`${pKey}-${ri}-${ci}`}
            style={{
              cursor: onHighlightPlanet || (onInspectPlanet && pKey !== "Ascendant") ? "pointer" : "default",
              opacity: dimmed ? 0.34 : 1,
              transition: "opacity 0.2s ease",
            }}
            onMouseEnter={() => onHighlightPlanet?.(pKey)}
            onMouseLeave={() => onHighlightPlanet?.(null)}
            onClick={(e) => {
              e.stopPropagation();
              if (onInspectPlanet && pKey !== "Ascendant") {
                onInspectPlanet(pKey);
              } else if (onHighlightPlanet) {
                onHighlightPlanet(isHit ? null : pKey);
              }
            }}
          >
            {isHit && (
              <circle
                cx={x}
                cy={y + (compact ? 0 : 2)}
                r={compact ? 11 : 14}
                fill="var(--gold-soft)"
                stroke="var(--gold-bright)"
                strokeWidth="1.6"
              />
            )}
            <text
              x={x}
              y={y}
              textAnchor="middle"
              dominantBaseline="middle"
              fontSize={fs}
              fontWeight={tok.label === "As" || tok.label === "Lg" ? 800 : 700}
              fill={tok.color || "var(--text)"}
              style={{ fontFamily: "'Plus Jakarta Sans', sans-serif" }}
            >
              {formatToken(tok, compact)}
              <title>{`${pKey}${tok.sub ? " · " + tok.sub : ""}${tok.dignity ? " · " + tok.dignity : ""}${tok.retrograde ? " [Retrograde]" : ""}${tok.combust ? " [Combust]" : ""}`}</title>
            </text>
            {!compact && tok.sub && (
              <text
                x={x}
                y={y + 8.8}
                textAnchor="middle"
                fontSize={7.3}
                fill="var(--text-faint)"
                style={{ fontFamily: "'Plus Jakarta Sans', sans-serif", fontVariantNumeric: "tabular-nums lining-nums" }}
              >
                {tok.sub}
              </text>
            )}
          </g>
        );
      });
    });
  };

  return (
    <div style={{ width: size, maxWidth: compact ? 220 : 410, margin: "0 auto" }}>
      {/* External caption strip for North style so center lines NEVER collide with title text */}
      {!compact && style === "north" && (
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 6, padding: "0 4px" }}>
          <span style={{ fontFamily: "'Fraunces', Georgia, serif", fontSize: "0.78rem", fontWeight: 700, color: "var(--primary)", letterSpacing: "0.06em" }}>
            {cleanTitle.toUpperCase()}
          </span>
          {cleanSub && <span style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{cleanSub}</span>}
        </div>
      )}

      <svg
        viewBox="0 0 360 360"
        width="100%"
        height="100%"
        role="img"
        aria-label={cleanTitle}
        style={{
          display: "block",
          background: "var(--chart-bg)",
          borderRadius: 14,
          border: "1.5px solid var(--chart-line)",
          boxShadow: "inset 1px 1px 0 var(--glass-spec), 0 6px 24px var(--glass-shadow)",
        }}
      >
        {style === "north" && (
          <g>
            <rect x="0" y="0" width="360" height="360" fill="none" stroke="var(--chart-line)" strokeWidth={lineW} />
            <line x1="0" y1="0" x2="360" y2="360" stroke="var(--chart-line)" strokeWidth={lineW} />
            <line x1="360" y1="0" x2="0" y2="360" stroke="var(--chart-line)" strokeWidth={lineW} />
            <polygon points="180,0 360,180 180,360 0,180" fill="none" stroke="var(--chart-line)" strokeWidth={lineW} />

            {NORTH_SLOTS.map((slot) => {
              const sId = (baseAsc + slot.house - 1) % 12;
              const tokens = planetsBySign[sId] || [];
              const badge = badgeBySign?.[sId];
              const isSel = selectedSign === sId;
              return (
                <g
                  key={slot.house}
                  onClick={() => onSelectSign?.(sId)}
                  style={{ cursor: onSelectSign ? "pointer" : "default" }}
                >
                  {isSel && (
                    <circle cx={slot.cx} cy={slot.cy} r={26} fill="var(--gold-soft)" stroke="var(--gold)" strokeWidth="1.2" />
                  )}
                  <text
                    x={slot.numX}
                    y={slot.numY}
                    textAnchor="middle"
                    dominantBaseline="middle"
                    fontSize={compact ? 11 : 10.5}
                    fontWeight={700}
                    fill="var(--chart-house-num)"
                  >
                    {sId + 1}
                    <title>{`House ${slot.house} · ${SIGN_NAMES[sId]}`}</title>
                  </text>
                  {badge && !compact && (
                    <text
                      x={slot.bx}
                      y={slot.by}
                      textAnchor="middle"
                      dominantBaseline="middle"
                      fontSize={8.2}
                      fontWeight={700}
                      fill="var(--gold)"
                    >
                      {badge}
                    </text>
                  )}
                  {renderPlanetCluster(
                    tokens,
                    slot.cx,
                    slot.cy,
                    slot.house === 1 || slot.house === 4 || slot.house === 7 || slot.house === 10 ? 3 : 2,
                  )}
                </g>
              );
            })}
          </g>
        )}

        {style === "south" && (
          <g>
            <rect x="0" y="0" width="360" height="360" fill="none" stroke="var(--chart-line)" strokeWidth={lineW} />
            {SOUTH_CELLS.map(({ signId, col, row }) => {
              const x = col * 90;
              const y = row * 90;
              const tokens = planetsBySign[signId] || [];
              const badge = badgeBySign?.[signId];
              const isAsc = ascSignId === signId;
              const isSel = selectedSign === signId;
              return (
                <g key={signId} onClick={() => onSelectSign?.(signId)} style={{ cursor: onSelectSign ? "pointer" : "default" }}>
                  <rect
                    x={x} y={y} width={90} height={90}
                    fill={isSel ? "var(--gold-soft)" : "transparent"}
                    stroke="var(--chart-line)" strokeWidth={lineW}
                  />
                  {isAsc && (
                    <>
                      <line x1={x} y1={y + 18} x2={x + 18} y2={y} stroke="var(--vermilion)" strokeWidth="1.9" />
                      <line x1={x} y1={y + 24} x2={x + 24} y2={y} stroke="var(--vermilion)" strokeWidth="1.1" />
                    </>
                  )}
                  <text x={x + 6} y={y + 14} fontSize={compact ? 9.5 : 8.8} fontWeight={700} fill="var(--chart-house-num)">
                    {SIGN_ABBR[signId]}
                  </text>
                  {badge && !compact && (
                    <text x={x + 84} y={y + 14} textAnchor="end" fontSize={8.5} fontWeight={700} fill="var(--gold)">
                      {badge}
                    </text>
                  )}
                  {renderPlanetCluster(tokens, x + 45, y + 52, 2)}
                </g>
              );
            })}
            <rect x="90" y="90" width="180" height="180" fill="var(--chart-bg)" stroke="var(--chart-line)" strokeWidth={lineW} />
            <text x="180" y={cleanSub && !compact ? 168 : 180} textAnchor="middle" dominantBaseline="middle" fontSize={compact ? 16 : 16} fontWeight="700" fill="var(--primary)" style={{ fontFamily: "'Fraunces', Georgia, serif" }}>
              {cleanTitle.toUpperCase()}
            </text>
            {cleanSub && !compact && (
              <text x="180" y="193" textAnchor="middle" dominantBaseline="middle" fontSize="10.5" fill="var(--text-muted)">
                {cleanSub}
              </text>
            )}
          </g>
        )}

        {style === "east" && (
          <g>
            <rect x="0" y="0" width="360" height="360" fill="none" stroke="var(--chart-line)" strokeWidth={lineW} />
            {EAST_CENTERS.map((cell) => {
              const tokens = planetsBySign[cell.signId] || [];
              const badge = badgeBySign?.[cell.signId];
              const isAsc = ascSignId === cell.signId;
              const isSel = selectedSign === cell.signId;
              return (
                <g key={cell.signId} onClick={() => onSelectSign?.(cell.signId)} style={{ cursor: onSelectSign ? "pointer" : "default" }}>
                  <polygon
                    points={cell.poly}
                    fill={isSel ? "var(--gold-soft)" : isAsc ? "var(--vermilion-soft)" : "transparent"}
                    stroke="var(--chart-line)" strokeWidth={lineW}
                  />
                  {!compact && (
                    <text x={cell.lx} y={cell.ly} textAnchor="middle" fontSize="8" fontWeight="700" fill="var(--chart-house-num)">
                      {SIGN_ABBR[cell.signId]}{isAsc ? "·L" : ""}
                    </text>
                  )}
                  {badge && !compact && (
                    <text x={cell.cx} y={cell.cy + 26} textAnchor="middle" fontSize="8" fontWeight="700" fill="var(--gold)">
                      {badge}
                    </text>
                  )}
                  {renderPlanetCluster(tokens, cell.cx, cell.cy + (compact ? 0 : 2), 2)}
                </g>
              );
            })}
            <rect x="105" y="105" width="150" height="150" fill="var(--chart-bg)" stroke="var(--chart-line)" strokeWidth={lineW} />
            <text x="180" y={cleanSub && !compact ? 168 : 180} textAnchor="middle" dominantBaseline="middle" fontSize={compact ? 14 : 14} fontWeight="700" fill="var(--primary)" style={{ fontFamily: "'Fraunces', Georgia, serif" }}>
              {cleanTitle.toUpperCase()}
            </text>
            {cleanSub && !compact && (
              <text x="180" y="191" textAnchor="middle" dominantBaseline="middle" fontSize="10" fill="var(--text-muted)">
                {cleanSub}
              </text>
            )}
          </g>
        )}
      </svg>
    </div>
  );
};

export const VedicChartSvg = React.memo(VedicChartSvgInner);
