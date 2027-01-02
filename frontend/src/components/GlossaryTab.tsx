import React, { useMemo, useState } from "react";
import { BookOpen, ChevronDown, ChevronRight, FileText, Search } from "lucide-react";
import { GLOSSARY_ENTRIES, type GlossaryEntry } from "../data/glossary";
import type { ReadingDepth } from "../types";

interface Props {
  readingDepth: ReadingDepth;
  onExportPdf?: (moduleId: string) => void;
}

const CATEGORIES = [
  "All",
  "Foundations",
  "Charts & Houses",
  "Strength & Scores",
  "Timing & Transits",
  "Yogas & Doshas",
  "Traditions",
] as const;

export const GlossaryTab: React.FC<Props> = ({ readingDepth, onExportPdf }) => {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState<string>("All");
  const [showHindi, setShowHindi] = useState(true);
  const [openTerm, setOpenTerm] = useState<string | null>("Lagna");

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return GLOSSARY_ENTRIES.filter((e) => {
      if (category !== "All" && e.category !== category) return false;
      if (!q) return true;
      return (
        e.term.toLowerCase().includes(q) ||
        e.sanskrit.toLowerCase().includes(q) ||
        e.meaning.toLowerCase().includes(q) ||
        e.hindi.toLowerCase().includes(q) ||
        (e.aliases || []).some((a) => a.toLowerCase().includes(q))
      );
    });
  }, [query, category]);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 12, flexWrap: "wrap" }}>
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <BookOpen size={18} style={{ color: "var(--gold)" }} aria-hidden="true" />
              <h1 style={{ fontSize: "1.4rem", color: "var(--primary)", margin: 0 }}>Astrology Glossary</h1>
            </div>
            <p style={{ marginTop: 6, color: "var(--text-muted)", fontSize: "0.94rem", maxWidth: "68ch", lineHeight: 1.6 }}>
              Every Sanskrit term and calculation used across JyotishVeda explained clearly — with what it means,
              why it matters, how it is calculated, beginner tips, honest limitations, and Hindi translations.
            </p>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button
              type="button"
              className={`btn btn-sm ${showHindi ? "btn-primary" : ""}`}
              onClick={() => setShowHindi((v) => !v)}
            >
              {showHindi ? "English + हिंदी" : "English Only"}
            </button>
            {onExportPdf && (
              <button type="button" className="btn btn-sm" onClick={() => onExportPdf("glossary")}>
                <FileText size={13} /> Export Glossary PDF
              </button>
            )}
          </div>
        </div>

        <div style={{ display: "flex", gap: 10, marginTop: 14, flexWrap: "wrap", alignItems: "center" }}>
          <div style={{ position: "relative", flex: "1 1 260px" }}>
            <Search size={14} style={{ position: "absolute", left: 12, top: "50%", transform: "translateY(-50%)", color: "var(--text-faint)" }} aria-hidden="true" />
            <input
              className="input"
              style={{ width: "100%", paddingLeft: 34 }}
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search Lagna, Shadbala, SAV, Shrapit, नवमांश…"
              aria-label="Search glossary terms"
            />
          </div>
          <span className="num" style={{ fontSize: "0.82rem", color: "var(--text-faint)" }}>
            {filtered.length} of {GLOSSARY_ENTRIES.length} terms
          </span>
        </div>

        <div style={{ display: "flex", gap: 6, flexWrap: "wrap", marginTop: 12 }}>
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              type="button"
              className={`btn btn-sm ${category === cat ? "btn-primary" : ""}`}
              onClick={() => setCategory(cat)}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      <div className="grid-2" style={{ gap: 12, alignItems: "start" }}>
        {filtered.map((entry: GlossaryEntry) => {
          const isOpen = openTerm === entry.term || readingDepth === "scholar";
          return (
            <article key={entry.term} className="card" style={{ padding: 16 }}>
              <button
                type="button"
                aria-expanded={isOpen}
                onClick={() => setOpenTerm((cur) => (cur === entry.term ? null : entry.term))}
                style={{
                  width: "100%",
                  border: "none",
                  background: "transparent",
                  padding: 0,
                  textAlign: "left",
                  cursor: "pointer",
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "flex-start",
                  gap: 10,
                  color: "inherit",
                }}
              >
                <div>
                  <div style={{ display: "flex", alignItems: "baseline", gap: 8, flexWrap: "wrap" }}>
                    <h2 style={{ fontSize: "1.06rem", color: "var(--primary)", margin: 0 }}>{entry.term}</h2>
                    {showHindi && (
                      <span style={{ fontSize: "0.88rem", color: "var(--gold)", fontWeight: 500 }}>{entry.sanskrit}</span>
                    )}
                  </div>
                  <div style={{ fontSize: "0.75rem", color: "var(--text-faint)", marginTop: 2 }}>{entry.category}</div>
                </div>
                {isOpen ? <ChevronDown size={16} style={{ color: "var(--text-faint)", flexShrink: 0, marginTop: 4 }} /> : <ChevronRight size={16} style={{ color: "var(--text-faint)", flexShrink: 0, marginTop: 4 }} />}
              </button>

              <p style={{ marginTop: 10, fontSize: "0.93rem", lineHeight: 1.6, color: "var(--text-primary)" }}>
                {entry.meaning}
              </p>

              {showHindi && (
                <p style={{ marginTop: 6, fontSize: "0.86rem", lineHeight: 1.55, color: "var(--text-muted)", borderLeft: "2px solid var(--gold)", paddingLeft: 10 }}>
                  {entry.hindi}
                </p>
              )}

              {isOpen && (
                <dl style={{ marginTop: 12, paddingTop: 10, borderTop: "1px solid var(--glass-border-outer)", display: "flex", flexDirection: "column", gap: 8, fontSize: "0.84rem", lineHeight: 1.55 }}>
                  <div>
                    <dt style={{ fontWeight: 700, color: "var(--primary)", fontSize: "0.78rem" }}>Why it matters</dt>
                    <dd style={{ margin: "2px 0 0", color: "var(--text-secondary)" }}>{entry.importance}</dd>
                  </div>
                  <div>
                    <dt style={{ fontWeight: 700, color: "var(--primary)", fontSize: "0.78rem" }}>How it is calculated</dt>
                    <dd style={{ margin: "2px 0 0", color: "var(--text-secondary)" }}>{entry.calculation}</dd>
                  </div>
                  <div>
                    <dt style={{ fontWeight: 700, color: "var(--sage, #145e36)", fontSize: "0.78rem" }}>Beginner tip</dt>
                    <dd style={{ margin: "2px 0 0", color: "var(--text-secondary)" }}>{entry.beginnerTip}</dd>
                  </div>
                  <div>
                    <dt style={{ fontWeight: 700, color: "var(--gold)", fontSize: "0.78rem" }}>Important limitations</dt>
                    <dd style={{ margin: "2px 0 0", color: "var(--text-muted)" }}>{entry.limitations}</dd>
                  </div>
                </dl>
              )}
            </article>
          );
        })}
      </div>

      {filtered.length === 0 && (
        <div className="card" style={{ textAlign: "center", padding: 32, color: "var(--text-muted)" }}>
          No glossary entries matched “{query}”. Clear the search box to browse all terms.
        </div>
      )}
    </div>
  );
};
