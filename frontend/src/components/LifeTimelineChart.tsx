import React, { useMemo, useState } from "react";
import { createPortal } from "react-dom";
import { MapPin, Plus, Trash2, X } from "lucide-react";
import { API_BASE, type BirthInput, PLANET_COLOR } from "../types";
import { getActiveDasha, getTodayIso } from "../utils/dasha";
import { GlassDatePicker } from "./GlassPickers";

interface Point {
  age: number;
  year: number;
  date_iso: string;
  md: string;
  ad: string;
  score: number;
  label: string;
}

interface LifeEvent {
  id: string;
  date_iso: string;
  title: string;
  category: "Career" | "Finance" | "Relationship" | "Health" | "Relocation" | "Milestone";
  sentiment: "High" | "Turning Point" | "Challenge";
}

interface Props {
  chart: any;
  birth: BirthInput;
  timeline: Point[];
  selectedDate: string;
  onSelectDate: (iso: string) => void;
}

const SENTIMENT_COLOR: Record<string, string> = {
  High: "var(--emerald)",
  "Turning Point": "var(--gold-bright)",
  Challenge: "var(--vermilion)",
};

const LifeTimelineChartInner: React.FC<Props> = ({ chart, birth, timeline, selectedDate, onSelectDate }) => {
  const [hoverIdx, setHoverIdx] = useState<number | null>(null);
  const storageKey = `jyotishveda_events_${birth.name}_${birth.year}-${birth.month}-${birth.day}`;
  const [eventsMap, setEventsMap] = useState<Record<string, LifeEvent[]>>({});
  const events = useMemo<LifeEvent[]>(() => {
    if (eventsMap[storageKey]) return eventsMap[storageKey];
    try {
      const raw = localStorage.getItem(storageKey);
      return raw ? JSON.parse(raw) : [];
    } catch {
      return [];
    }
  }, [eventsMap, storageKey]);
  const [showPinModal, setShowPinModal] = useState(false);
  const [draftDate, setDraftDate] = useState(selectedDate);
  const [draftTitle, setDraftTitle] = useState("");
  const [draftCat, setDraftCat] = useState<LifeEvent["category"]>("Career");
  const [draftSent, setDraftSent] = useState<LifeEvent["sentiment"]>("High");
  const [activeEvent, setActiveEvent] = useState<LifeEvent | null>(null);
  const [retro, setRetro] = useState<any>(null);

  const saveEvents = (next: LifeEvent[]) => {
    setEventsMap((prev) => ({ ...prev, [storageKey]: next }));
    try { localStorage.setItem(storageKey, JSON.stringify(next)); } catch {}
  };

  const addEvent = () => {
    if (!draftTitle.trim()) return;
    const ev: LifeEvent = {
      id: `${Date.now()}`,
      date_iso: draftDate,
      title: draftTitle.trim(),
      category: draftCat,
      sentiment: draftSent,
    };
    saveEvents([...events, ev]);
    setDraftTitle("");
    setShowPinModal(false);
    inspectEvent(ev);
  };

  const inspectEvent = (ev: LifeEvent) => {
    setActiveEvent(ev);
    onSelectDate(ev.date_iso);
    setRetro(null);
    fetch(`${API_BASE}/api/event_context`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ birth, event_date_iso: ev.date_iso }),
    })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => setRetro(d))
      .catch(() => {});
  };

  if (!timeline?.length) return null;

  const w = 920;
  const h = 210;
  const padL = 36;
  const padR = 16;
  const padT = 22;
  const padB = 34;
  const innerW = w - padL - padR;
  const innerH = h - padT - padB;

  const xOf = (i: number) => padL + (i / Math.max(1, timeline.length - 1)) * innerW;
  const yOf = (sc: number) => padT + innerH - (sc / 100) * innerH;

  const startMs = new Date(timeline[0].date_iso + "T12:00:00Z").getTime();
  const floatIdxForDate = (iso: string) => {
    const ms = new Date(iso + "T12:00:00Z").getTime();
    return Math.max(0, Math.min(timeline.length - 1, (ms - startMs) / (365.2425 * 86400000)));
  };

  const linePts = timeline.map((p, i) => `${xOf(i).toFixed(1)},${yOf(p.score).toFixed(1)}`).join(" ");
  const areaPts = `${padL},${padT + innerH} ${linePts} ${xOf(timeline.length - 1).toFixed(1)},${padT + innerH}`;

  const mdBands: { md: string; startIdx: number; endIdx: number }[] = [];
  timeline.forEach((p, i) => {
    if (!mdBands.length || mdBands[mdBands.length - 1].md !== p.md) mdBands.push({ md: p.md, startIdx: i, endIdx: i });
    else mdBands[mdBands.length - 1].endIdx = i;
  });

  const selFloatIdx = floatIdxForDate(selectedDate);
  const selNearestIdx = Math.round(selFloatIdx);
  const exactActive = getActiveDasha(chart, selectedDate);
  const hoverPt = hoverIdx !== null ? timeline[hoverIdx] : null;
  const displayDasha = hoverPt ? getActiveDasha(chart, hoverPt.date_iso) : exactActive;
  const displayScore = hoverPt ? hoverPt.score : timeline[selNearestIdx]?.score;
  const mdPlanet = exactActive ? chart.planets?.[exactActive.md] : null;
  const adPlanet = exactActive ? chart.planets?.[exactActive.ad] : null;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
          <button type="button" className="btn btn-sm" onClick={() => onSelectDate(getTodayIso())}>Jump to Today</button>
          <button type="button" className="btn btn-sm btn-primary no-print" onClick={() => { setDraftDate(selectedDate); setShowPinModal(true); }}>
            <Plus size={12} /> Pin Life Event
          </button>
        </div>
        {displayDasha && (
          <div style={{ display: "flex", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
            <span className="badge badge-muted mono">{hoverPt ? `Age ${hoverPt.age} (${hoverPt.year})` : selectedDate}</span>
            <span className="badge badge-gold">{displayDasha.md}–{displayDasha.ad}</span>
            {displayScore !== undefined && (
              <span className={`badge ${displayScore >= 70 ? "badge-emerald" : displayScore >= 50 ? "badge-primary" : "badge-vermilion"} mono`}>
                {displayScore}/100
              </span>
            )}
          </div>
        )}
      </div>

      <svg viewBox={`0 0 ${w} ${h}`} width="100%" style={{ display: "block", cursor: "pointer" }} onMouseLeave={() => setHoverIdx(null)}>
        <defs>
          <linearGradient id="waveGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="var(--gold-bright)" stopOpacity="0.48" />
            <stop offset="100%" stopColor="var(--primary)" stopOpacity="0.04" />
          </linearGradient>
        </defs>

        {[25, 50, 75].map((g) => (
          <g key={g}>
            <line x1={padL} y1={yOf(g)} x2={w - padR} y2={yOf(g)} stroke="var(--glass-border-outer)" strokeDasharray="3 4" />
            <text x={padL - 6} y={yOf(g)} textAnchor="end" dominantBaseline="middle" fontSize="9.5" fill="var(--text-faint)">{g}</text>
          </g>
        ))}

        {mdBands.map((b, i) => {
          const x1 = xOf(b.startIdx);
          const x2 = xOf(b.endIdx);
          return (
            <g key={`${b.md}-${i}`}>
              <rect x={x1} y={4} width={Math.max(2, x2 - x1 - 1)} height={12} rx={3} fill={PLANET_COLOR[b.md] || "#888"} opacity={0.28} />
              {x2 - x1 > 40 && (
                <text x={(x1 + x2) / 2} y={10.5} textAnchor="middle" dominantBaseline="middle" fontSize="8" fontWeight="700" fill="var(--text)">{b.md}</text>
              )}
            </g>
          );
        })}

        <polygon points={areaPts} fill="url(#waveGrad)" />
        <polyline points={linePts} fill="none" stroke="var(--gold-bright)" strokeWidth="2.4" strokeLinejoin="round" />

        {/* Selected Date Line */}
        <line x1={xOf(selFloatIdx)} y1={padT} x2={xOf(selFloatIdx)} y2={padT + innerH} stroke="var(--primary)" strokeWidth="1.5" strokeDasharray="4 3" />
        <circle cx={xOf(selFloatIdx)} cy={yOf(timeline[selNearestIdx].score)} r={5.2} fill="var(--primary)" stroke="#fff" strokeWidth="1.8" />

        {hoverIdx !== null && (
          <circle cx={xOf(hoverIdx)} cy={yOf(timeline[hoverIdx].score)} r={5} fill="var(--gold-bright)" stroke="#fff" strokeWidth="1.5" />
        )}

        {/* Click hit strips */}
        {timeline.map((p, i) => {
          const bw = innerW / timeline.length;
          return (
            <rect key={p.age} x={xOf(i) - bw / 2} y={padT} width={Math.max(6, bw)} height={innerH} fill="transparent"
              onMouseEnter={() => setHoverIdx(i)} onClick={() => onSelectDate(p.date_iso)} />
          );
        })}

        {/* Glowing Pinned Life-Event Markers */}
        {events.map((ev) => {
          const fi = floatIdxForDate(ev.date_iso);
          const ni = Math.round(fi);
          const cx = xOf(fi);
          const cy = yOf(timeline[ni]?.score ?? 50);
          const col = SENTIMENT_COLOR[ev.sentiment] || "var(--gold)";
          return (
            <g key={ev.id} onClick={(e) => { e.stopPropagation(); inspectEvent(ev); }} style={{ cursor: "pointer" }}>
              <circle cx={cx} cy={cy} r={10} fill={col} opacity={0.28} />
              <circle cx={cx} cy={cy} r={6} fill={col} stroke="#fff" strokeWidth="1.6">
                <title>{`${ev.date_iso} · ${ev.title} (${ev.category})`}</title>
              </circle>
            </g>
          );
        })}

        {timeline.filter((_, i) => i % 10 === 0).map((p) => {
          const idx = timeline.indexOf(p);
          return <text key={p.age} x={xOf(idx)} y={h - 10} textAnchor="middle" fontSize="9.5" fill="var(--text-faint)">Age {p.age} ({p.year})</text>;
        })}
      </svg>

      {/* Pinned Events Chip List */}
      {events.length > 0 && (
        <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
          {events.map((ev) => (
            <span
              key={ev.id}
              onClick={() => inspectEvent(ev)}
              className={`badge ${ev.sentiment === "High" ? "badge-emerald" : ev.sentiment === "Challenge" ? "badge-vermilion" : "badge-gold"}`}
              style={{ cursor: "pointer" }}
            >
              <MapPin size={10} /> {ev.title} ({ev.date_iso.slice(0, 4)})
              <button
                type="button"
                aria-label={`Remove ${ev.title}`}
                style={{ border: "none", background: "transparent", cursor: "pointer", padding: 0, marginLeft: 3, color: "inherit", display: "grid" }}
                onClick={(e) => {
                  e.stopPropagation();
                  saveEvents(events.filter((x) => x.id !== ev.id));
                  if (activeEvent?.id === ev.id) setActiveEvent(null);
                }}
              >
                <Trash2 size={10} />
              </button>
            </span>
          ))}
        </div>
      )}

      {/* Retrospective Breakdown for Clicked Pin */}
      {activeEvent && (
        <div className="stat-tile" style={{ borderColor: SENTIMENT_COLOR[activeEvent.sentiment] }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6, marginBottom: 4 }}>
            <strong style={{ fontSize: "0.84rem" }}>Retrospective: {activeEvent.title} ({activeEvent.date_iso}) · {activeEvent.category}</strong>
            <button type="button" className="btn btn-sm" style={{ padding: 3 }} onClick={() => setActiveEvent(null)}><X size={12} /></button>
          </div>
          {!retro ? (
            <span className="stat-sub">Loading astrological snapshot…</span>
          ) : (
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: 8, fontSize: "0.75rem" }}>
              <div><strong>Dasha:</strong> {retro.active_dasha?.mahadasha}–{retro.active_dasha?.antardasha}–{retro.active_dasha?.pratyantardasha}</div>
              <div><strong>Jupiter:</strong> {retro.jupiter.sign} (H{retro.jupiter.house_from_lagna ?? "?"} / M{retro.jupiter.house_from_moon})</div>
              <div><strong>Saturn:</strong> {retro.saturn.sign} (H{retro.saturn.house_from_lagna ?? "?"} / M{retro.saturn.house_from_moon})</div>
              <div><strong>Muntha:</strong> {retro.muntha_sign || "—"} (Age ~{retro.age_approx})</div>
            </div>
          )}
        </div>
      )}

      {/* Selected Period Breakdown */}
      {exactActive && (
        <div className="stat-tile" style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: 10 }}>
          <div>
            <div className="stat-label" style={{ color: PLANET_COLOR[exactActive.md] }}>Mahadasha · {exactActive.md}</div>
            <div className="num" style={{ fontSize: "0.78rem", fontWeight: 700, marginTop: 2, whiteSpace: "nowrap" }}>{exactActive.mdStart} → {exactActive.mdEnd}</div>
            <div className="stat-sub">{mdPlanet ? `In ${mdPlanet.sign} (H${mdPlanet.house}) · ${mdPlanet.owned_houses?.map((x: number) => `H${x}`).join(", ") || "Nodal"}` : "—"}</div>
          </div>
          <div>
            <div className="stat-label" style={{ color: PLANET_COLOR[exactActive.ad] }}>Antardasha · {exactActive.ad}</div>
            <div className="num" style={{ fontSize: "0.78rem", fontWeight: 700, marginTop: 2, whiteSpace: "nowrap" }}>{exactActive.adStart} → {exactActive.adEnd}</div>
            <div className="stat-sub">{adPlanet ? `In ${adPlanet.sign} (H${adPlanet.house}) · ${chart.states?.[exactActive.ad]?.dignity || "—"}` : "—"}</div>
          </div>
          <div>
            <div className="stat-label" style={{ color: "var(--gold)" }}>Pratyantardasha · {exactActive.pd}</div>
            <div className="num" style={{ fontSize: "0.78rem", fontWeight: 700, marginTop: 2, whiteSpace: "nowrap" }}>{exactActive.pdStart} → {exactActive.pdEnd}</div>
            <div className="stat-sub">Synced date: <span className="mono">{selectedDate}</span></div>
          </div>
        </div>
      )}

      {/* Add Pin Modal (portaled!) */}
      {showPinModal &&
        createPortal(
          <div className="drawer-backdrop" onClick={() => setShowPinModal(false)} style={{ display: "grid", placeItems: "center", padding: 16 }}>
            <div className="glass-picker-sheet" style={{ width: "min(400px, 100%)" }} onClick={(e) => e.stopPropagation()}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
                <h4 style={{ margin: 0, color: "var(--primary)" }}>Pin Life Event (Backtester)</h4>
                <button className="btn btn-sm" style={{ padding: 4 }} onClick={() => setShowPinModal(false)}><X size={13} /></button>
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                <div className="field"><label>Title</label><input className="input" value={draftTitle} onChange={(e) => setDraftTitle(e.target.value)} placeholder="e.g., First Job, Marriage, Big Move" /></div>
                <div className="field"><label>Event Date</label><GlassDatePicker value={draftDate} onChange={setDraftDate} /></div>
                <div className="grid-2" style={{ gap: 8 }}>
                  <div className="field">
                    <label>Category</label>
                    <select className="select" value={draftCat} onChange={(e) => setDraftCat(e.target.value as any)}>
                      {["Career", "Finance", "Relationship", "Health", "Relocation", "Milestone"].map((c) => <option key={c}>{c}</option>)}
                    </select>
                  </div>
                  <div className="field">
                    <label>Sentiment</label>
                    <select className="select" value={draftSent} onChange={(e) => setDraftSent(e.target.value as any)}>
                      {["High", "Turning Point", "Challenge"].map((s) => <option key={s}>{s}</option>)}
                    </select>
                  </div>
                </div>
                <button className="btn btn-primary" onClick={addEvent}>Pin to Timeline</button>
              </div>
            </div>
          </div>,
          document.body,
        )}
    </div>
  );
};

export const LifeTimelineChart = React.memo(LifeTimelineChartInner);
