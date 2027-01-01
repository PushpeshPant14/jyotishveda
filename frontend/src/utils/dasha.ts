/** Single source of truth for active Vimshottari Dasha lookups and local today date. */

export interface ActiveDashaState {
  dateIso: string;
  md: string;
  ad: string;
  pd: string;
  mdStart: string;
  mdEnd: string;
  adStart: string;
  adEnd: string;
  pdStart: string;
  pdEnd: string;
  label: string;
}

export function getTodayIso(): string {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  const d = String(now.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

export function getActiveDasha(chart: any, dateIso: string): ActiveDashaState | null {
  const mds = chart?.dashas?.vimshottari?.mahadashas;
  if (!Array.isArray(mds) || mds.length === 0) return null;

  for (const md of mds) {
    if (md.start <= dateIso && dateIso < md.end) {
      for (const ad of md.antardashas || []) {
        if (ad.start <= dateIso && dateIso < ad.end) {
          let pdLord = ad.lord;
          let pdStart = ad.start;
          let pdEnd = ad.end;
          for (const pd of ad.pratyantardashas || []) {
            if (pd.start <= dateIso && dateIso < pd.end) {
              pdLord = pd.lord;
              pdStart = pd.start;
              pdEnd = pd.end;
              break;
            }
          }
          return {
            dateIso,
            md: md.lord,
            ad: ad.lord,
            pd: pdLord,
            mdStart: md.start,
            mdEnd: md.end,
            adStart: ad.start,
            adEnd: ad.end,
            pdStart,
            pdEnd,
            label: `${md.lord}–${ad.lord}`,
          };
        }
      }
      return {
        dateIso,
        md: md.lord,
        ad: md.lord,
        pd: md.lord,
        mdStart: md.start,
        mdEnd: md.end,
        adStart: md.start,
        adEnd: md.end,
        pdStart: md.start,
        pdEnd: md.end,
        label: `${md.lord}–${md.lord}`,
      };
    }
  }

  // Clamp cleanly to first or last Mahadasha if date is outside range
  const target = dateIso < mds[0].start ? mds[0] : mds[mds.length - 1];
  const ad = target.antardashas?.[0];
  return {
    dateIso,
    md: target.lord,
    ad: ad?.lord || target.lord,
    pd: ad?.lord || target.lord,
    mdStart: target.start,
    mdEnd: target.end,
    adStart: ad?.start || target.start,
    adEnd: ad?.end || target.end,
    pdStart: ad?.start || target.start,
    pdEnd: ad?.end || target.end,
    label: `${target.lord}–${ad?.lord || target.lord}`,
  };
}
