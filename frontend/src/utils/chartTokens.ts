import { type ChartPlanetToken, PLANET_ABBR, PLANET_COLOR } from "../types";

export function buildChartTokensBySign(
  placements: Record<string, any>,
  states?: Record<string, any>,
  specialFlags?: Record<string, any>,
  includeAsc = true,
): Record<number, ChartPlanetToken[]> {
  const map: Record<number, ChartPlanetToken[]> = {};
  for (let i = 0; i < 12; i++) map[i] = [];

  for (const [name, p] of Object.entries(placements)) {
    if (name === "Ascendant" && !includeAsc) continue;
    const sId = p.sign_id;
    const st = states?.[name];
    const sf = specialFlags?.[name];
    const degNum = p.degree != null ? `${Math.floor(p.degree)}°` : "";
    const showRetro = p.show_retro_badge !== undefined ? Boolean(p.show_retro_badge) : Boolean(p.is_retrograde && !p.is_mean_node);
    map[sId].push({
      key: name,
      label: PLANET_ABBR[name] || name.slice(0, 2),
      sub: degNum,
      retrograde: showRetro,
      combust: st?.is_combust,
      vargottama: p.is_vargottama || sf?.vargottama,
      dignity: p.dignity || st?.dignity,
      color: PLANET_COLOR[name] || "var(--text)",
    });
  }
  return map;
}
