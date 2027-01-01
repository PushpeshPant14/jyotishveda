import React, { useEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Search, X } from "lucide-react";
import { type SavedProfile } from "../types";

interface PaletteItem {
  id: string;
  group: string;
  label: string;
  sub?: string;
  action: () => void;
}

interface Props {
  open: boolean;
  onClose: () => void;
  chart: any;
  savedProfiles: SavedProfile[];
  onNavigateTab: (tabId: any) => void;
  onLoadProfile: (p: SavedProfile) => void;
  onJumpDate: (iso: string) => void;
}

const GLOSSARY_QUICK = [
  ["Lagna", "Rising sign at birth setting all 12 houses"],
  ["Nakshatra", "27 lunar star mansions (13°20' each)"],
  ["Vargottama", "Same sign in both D1 and D9 Navamsa"],
  ["SAV Bindus", "Sarvashtakavarga points summing to 337"],
  ["Sade Sati", "Saturn's 7.5-year transit across H12/H1/H2 from Moon"],
  ["Atmakaraka", "Highest-degree planet (Jaimini soul pointer)"],
  ["Shadbala", "Six-fold classical planetary stamina score"],
];

export const CommandPalette: React.FC<Props> = ({
  open,
  onClose,
  chart,
  savedProfiles,
  onNavigateTab,
  onLoadProfile,
  onJumpDate,
}) => {
  const [query, setQuery] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (open) {
      const t = window.setTimeout(() => {
        setQuery("");
        inputRef.current?.focus();
      }, 20);
      return () => window.clearTimeout(t);
    }
  }, [open]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  const items = useMemo<PaletteItem[]>(() => {
    const out: PaletteItem[] = [
      { id: "t-ov", group: "Views", label: "Overview & Charts", action: () => onNavigateTab("overview") },
      { id: "t-td", group: "Views", label: "Today & Transits (Cosmic Weather)", action: () => onNavigateTab("today") },
      { id: "t-pb", group: "Views", label: "Remedies & Life Playbook", action: () => onNavigateTab("playbook") },
      { id: "t-or", group: "Views", label: "Orrery & Dashas", action: () => onNavigateTab("dashas") },
      { id: "t-ai", group: "Views", label: "Insights & Ask Your Chart (AI)", action: () => onNavigateTab("readings") },
      { id: "t-sy", group: "Views", label: "Match & Synastry Studio", action: () => onNavigateTab("matching") },
      { id: "t-ya", group: "Views", label: "Year Ahead (Varshaphala)", action: () => onNavigateTab("yearahead") },
      { id: "t-pa", group: "Views", label: "Panchanga & Muhurta Scanner", action: () => onNavigateTab("panchanga") },
      { id: "t-va", group: "Views", label: "Shodashvarga (D1–D60)", action: () => onNavigateTab("vargas") },
      { id: "t-st", group: "Views", label: "Shadbala & Ashtakavarga (SAV)", action: () => onNavigateTab("strength") },
      { id: "t-ja", group: "Views", label: "Jaimini Sutras", action: () => onNavigateTab("jaimini") },
      { id: "t-kp", group: "Views", label: "KP System (249 Sub-Lords)", action: () => onNavigateTab("kp") },
      { id: "t-yo", group: "Views", label: "Yogas & Doshas", action: () => onNavigateTab("yogas") },
      { id: "t-tr", group: "Views", label: "Nadi · Tajika · Lal Kitab", action: () => onNavigateTab("traditions") },
    ];

    savedProfiles.forEach((p) => {
      out.push({
        id: `sp-${p.id}`,
        group: "Saved Charts",
        label: p.birth.name,
        sub: `${p.birth.year}-${String(p.birth.month).padStart(2, "0")}-${String(p.birth.day).padStart(2, "0")}`,
        action: () => onLoadProfile(p),
      });
    });

    (chart?.yogas?.yogas || []).forEach((y: any, i: number) => {
      out.push({
        id: `yg-${i}`,
        group: "Active Yogas",
        label: y.name,
        sub: y.reason,
        action: () => onNavigateTab("yogas"),
      });
    });

    (chart?.dashas?.vimshottari?.mahadashas || []).forEach((m: any) => {
      out.push({
        id: `md-${m.lord}`,
        group: "Dasha Periods",
        label: `${m.lord} Mahadasha`,
        sub: `${m.start} → ${m.end}`,
        action: () => { onJumpDate(m.start); onNavigateTab("dashas"); },
      });
    });

    ["D1", "D2", "D3", "D4", "D7", "D9", "D10", "D12", "D16", "D20", "D24", "D27", "D30", "D40", "D45", "D60"].forEach((vid) => {
      out.push({
        id: `vg-${vid}`,
        group: "Divisional Charts",
        label: `${vid} Divisional Chart`,
        action: () => onNavigateTab("vargas"),
      });
    });

    GLOSSARY_QUICK.forEach(([term, def]) => {
      out.push({
        id: `gl-${term}`,
        group: "Sanskrit Glossary",
        label: term,
        sub: def,
        action: () => onNavigateTab("overview"),
      });
    });

    return out;
  }, [chart, savedProfiles, onNavigateTab, onLoadProfile, onJumpDate]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return items.slice(0, 18);
    return items.filter((it) => `${it.group} ${it.label} ${it.sub || ""}`.toLowerCase().includes(q)).slice(0, 24);
  }, [items, query]);

  if (!open) return null;

  return createPortal(
    <div className="drawer-backdrop" onClick={onClose} style={{ display: "grid", placeItems: "start center", paddingTop: "10vh", paddingInline: 14 }}>
      <div
        className="glass-picker-sheet"
        style={{ width: "min(580px, 100%)", padding: 14 }}
        onClick={(e) => e.stopPropagation()}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 9, borderBottom: "1px solid var(--glass-border-outer)", paddingBottom: 10, marginBottom: 8 }}>
          <Search size={16} style={{ color: "var(--gold)" }} />
          <input
            ref={inputRef}
            style={{
              flex: 1, border: "none", outline: "none", background: "transparent",
              color: "var(--text)", fontSize: "0.94rem", fontFamily: "inherit",
            }}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Jump to any tab, saved chart, Yoga, Dasha, D1–D60, or Sanskrit term…"
          />
          <button className="btn btn-sm" style={{ padding: 4 }} aria-label="Close command palette" onClick={onClose}><X size={13} /></button>
        </div>

        <div style={{ maxHeight: 360, overflowY: "auto", display: "flex", flexDirection: "column", gap: 3 }}>
          {filtered.length === 0 ? (
            <div style={{ padding: 16, textAlign: "center", color: "var(--text-muted)", fontSize: "0.82rem" }}>No matches found.</div>
          ) : (
            filtered.map((it) => (
              <button
                key={it.id}
                type="button"
                className="dropdown-item"
                style={{ justifyContent: "space-between", alignItems: "center" }}
                onClick={() => { it.action(); onClose(); }}
              >
                <div style={{ textAlign: "left" }}>
                  <div style={{ fontWeight: 650 }}>{it.label}</div>
                  {it.sub && <div style={{ fontSize: "0.78rem", color: "var(--text-faint)" }}>{it.sub}</div>}
                </div>
                <span className="badge badge-muted">{it.group}</span>
              </button>
            ))
          )}
        </div>
      </div>
    </div>,
    document.body,
  );
};
