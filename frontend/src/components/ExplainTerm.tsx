import React, { useState } from "react";
import { createPortal } from "react-dom";
import { HelpCircle } from "lucide-react";
import { lookupGlossaryTerm } from "../data/glossary";

interface Props {
  term: string;
  label?: string;
  context?: string;
}

export const ExplainTerm: React.FC<Props> = ({ term, label, context }) => {
  const [pos, setPos] = useState<{ x: number; y: number } | null>(null);
  const [lang, setLang] = useState<"en" | "hi">("en");
  const entry = lookupGlossaryTerm(term);
  if (!entry) return <>{label || term}</>;

  const show = (e: React.MouseEvent<HTMLSpanElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    setPos({
      x: Math.min(window.innerWidth - 356, Math.max(12, r.left)),
      y: Math.min(window.innerHeight - 250, Math.max(12, r.bottom + 8)),
    });
  };

  return (
    <>
      <span
        className="explain-term"
        role="button"
        tabIndex={0}
        aria-label={`Explain ${entry.term}`}
        onMouseEnter={show}
        onMouseLeave={() => setPos(null)}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            if (pos) setPos(null);
            else {
              const r = e.currentTarget.getBoundingClientRect();
              setPos({
                x: Math.min(window.innerWidth - 356, Math.max(12, r.left)),
                y: Math.min(window.innerHeight - 250, Math.max(12, r.bottom + 8)),
              });
            }
          } else if (e.key === "Escape") {
            setPos(null);
          }
        }}
        onClick={(e) => {
          e.stopPropagation();
          if (pos) setPos(null);
          else show(e);
        }}
      >
        {label || term}
        <HelpCircle size={11} style={{ opacity: 0.65 }} aria-hidden="true" />
      </span>
      {pos &&
        createPortal(
          <div
            className="explain-popover"
            style={{ left: pos.x, top: pos.y, maxWidth: 344 }}
            onMouseLeave={() => setPos(null)}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, marginBottom: 5 }}>
              <div style={{ fontWeight: 700, color: "var(--primary)" }}>
                {entry.term} <span style={{ color: "var(--gold)", fontWeight: 500, fontSize: "0.78rem" }}>{entry.sanskrit}</span>
              </div>
              <button
                type="button"
                className="btn btn-sm"
                style={{ padding: "1px 7px", fontSize: "0.75rem" }}
                onClick={(e) => {
                  e.stopPropagation();
                  setLang((l) => (l === "en" ? "hi" : "en"));
                }}
              >
                {lang === "en" ? "हिंदी" : "EN"}
              </button>
            </div>
            {lang === "hi" ? (
              <div style={{ lineHeight: 1.55, marginBottom: 5 }}>{entry.hindi}</div>
            ) : (
              <>
                <div style={{ lineHeight: 1.5, marginBottom: 5 }}>{entry.meaning}</div>
                <div style={{ fontSize: "0.76rem", color: "var(--text-muted)", marginBottom: 4 }}>
                  <strong>Why it matters:</strong> {entry.importance}
                </div>
              </>
            )}
            {context && (
              <div style={{ padding: "5px 8px", borderRadius: 8, background: "var(--gold-soft)", fontSize: "0.76rem", marginBottom: 5 }}>
                <strong>In this chart:</strong> {context}
              </div>
            )}
            <div style={{ fontSize: "0.75rem", color: "var(--text-muted)", marginBottom: 3 }}>
              <strong>Tip:</strong> {entry.beginnerTip}
            </div>
            <div style={{ fontSize: "0.75rem", color: "var(--text-faint)" }}>
              <strong>Limit:</strong> {entry.limitations}
            </div>
          </div>,
          document.body,
        )}
    </>
  );
};
