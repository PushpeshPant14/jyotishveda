export type ChartStyle = "north" | "south" | "east";
export type ReadingDepth = "plain" | "balanced" | "scholar";

export interface BirthInput {
  name: string;
  year: number;
  month: number;
  day: number;
  hour: number;
  minute: number;
  second: number;
  lat: number;
  lon: number;
  tz_name?: string;
  location_label: string;
  birth_time_known: boolean;
  ayanamsa: string;
  node_mode: "mean" | "true";
  house_system: "whole_sign" | "sripati" | "equal" | "placidus";
  hora_mode: "parashari" | "kashinath";
  dasha_year_days: number;
  include_node_aspects: boolean;
  dst_fold: number;
  ref_date_iso?: string;
  gender?: "unspecified" | "male" | "female";
}

export interface CityItem {
  name: string;
  state: string;
  country: string;
  lat: number;
  lon: number;
  tz: string;
}

export interface SignInfo {
  longitude: number;
  sign_id: number;
  sign: string;
  sign_sanskrit: string;
  sign_lord: string;
  degree: number;
  dms: string;
  nakshatra_id: number;
  nakshatra: string;
  nakshatra_lord: string;
  pada: number;
}

export interface ChartPlanetToken {
  key?: string;
  label: string;
  sub?: string;
  retrograde?: boolean;
  dignity?: string;
  combust?: boolean;
  vargottama?: boolean;
  color?: string;
}

export const SIGN_ABBR = ["Ar", "Ta", "Ge", "Cn", "Le", "Vi", "Li", "Sc", "Sg", "Cp", "Aq", "Pi"];
export const SIGN_NAMES = [
  "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
  "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
];
export const PLANET_ABBR: Record<string, string> = {
  Sun: "Su", Moon: "Mo", Mars: "Ma", Mercury: "Me", Jupiter: "Ju",
  Venus: "Ve", Saturn: "Sa", Rahu: "Ra", Ketu: "Ke", Ascendant: "As",
};
export const PLANET_COLOR: Record<string, string> = {
  Sun: "#d97706", Moon: "#64748b", Mars: "#dc2626", Mercury: "#16a34a",
  Jupiter: "#ca8a04", Venus: "#9333ea", Saturn: "#2563eb", Rahu: "#4f46e5", Ketu: "#b45309",
  Ascendant: "#b91c1c",
};

export interface SavedProfile {
  id: string;
  birth: BirthInput;
  savedAt: string;
}

export const API_BASE: string =
  import.meta.env.VITE_API_BASE_URL ??
  (import.meta.env.PROD ? "" : "http://127.0.0.1:8000");

export function formatShortTime(iso?: string | null): string {
  if (!iso) return "—";
  const m = iso.match(/T(\d{2}:\d{2})/);
  return m ? m[1] : iso.slice(0, 16);
}

export function formatShortDateTime(iso?: string | null): string {
  if (!iso) return "—";
  const m = iso.match(/(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})/);
  return m ? `${m[1]} ${m[2]}` : iso;
}
