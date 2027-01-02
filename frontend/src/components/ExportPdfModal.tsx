import React, { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { AnimatePresence, motion } from "framer-motion";
import { Download, Eye, FileJson, FileSpreadsheet, FileText, Loader2, X } from "lucide-react";
import { API_BASE, type BirthInput, type ChartStyle, type ReadingDepth } from "../types";

const PDF_MODULES: { id: string; label: string; group: string }[] = [
  { id: "complete", label: "Complete JyotishVeda Report (All Sections)", group: "Complete" },
  { id: "overview", label: "Overview & Life Scorecards", group: "My Astrology" },
  { id: "birth_chart", label: "Birth Charts (D1 & D9)", group: "My Astrology" },
  { id: "planetary_positions", label: "Planetary Positions Table", group: "My Astrology" },
  { id: "nakshatra", label: "Nakshatra Profile", group: "My Astrology" },
  { id: "today", label: "Today & Transits", group: "Predictions" },
  { id: "dashas", label: "Orrery & Dashas", group: "Predictions" },
  { id: "yearahead", label: "Year Ahead (Varshaphala)", group: "Predictions" },
  { id: "panchanga", label: "Panchanga & Muhurta", group: "Predictions" },
  { id: "vargas", label: "Vargas (D1–D60)", group: "Advanced" },
  { id: "strength", label: "Shadbala & Ashtakavarga (SAV 337)", group: "Advanced" },
  { id: "jaimini", label: "Jaimini Sutras", group: "Advanced" },
  { id: "kp", label: "KP System", group: "Advanced" },
  { id: "yogas", label: "Yogas & Doshas", group: "Advanced" },
  { id: "traditions", label: "Nadi · Tajika · Lal Kitab", group: "Advanced" },
  { id: "gochara", label: "Prashna & Gochara", group: "Advanced" },
  { id: "milan", label: "Kundali Milan Report (Uncollapsed)", group: "Relationships" },
  { id: "synastry", label: "Synastry Overlay Report", group: "Relationships" },
  { id: "relationship_dossier", label: "Combined Relationship Dossier (Milan + Synastry)", group: "Relationships" },
  { id: "playbook", label: "Remedies & Life Playbook", group: "AI & Learning" },
  { id: "readings", label: "Grounded Classical Readings", group: "AI & Learning" },
  { id: "ai_conversation", label: "AI Conversation Export", group: "AI & Learning" },
  { id: "glossary", label: "Astrology Glossary (EN / हिंदी)", group: "AI & Learning" },
];

interface Props {
  open: boolean;
  onClose: () => void;
  birth: BirthInput;
  initialModule?: string;
  readingDepth: ReadingDepth;
  chartStyle: ChartStyle;
  dateIso?: string;
  partnerB?: BirthInput | null;
  synastryMode?: string;
  brideIs?: "auto" | "a" | "b";
  targetYear?: number;
  aiHistory?: { role: string; content: string; model?: string }[];
  onToast?: (text: string, tone?: "ok" | "warn" | "info") => void;
}

export const ExportPdfModal: React.FC<Props> = ({
  open,
  onClose,
  birth,
  initialModule = "complete",
  readingDepth,
  chartStyle,
  dateIso,
  partnerB,
  synastryMode = "romance",
  brideIs = "auto",
  targetYear,
  aiHistory,
  onToast,
}) => {
  const [moduleId, setModuleId] = useState(initialModule);
  const [depth, setDepth] = useState<ReadingDepth>(readingDepth);
  const [lang, setLang] = useState<"en" | "hi">("en");
  const [style, setStyle] = useState<ChartStyle>(chartStyle);
  const [includeCharts, setIncludeCharts] = useState(true);
  const [includeTables, setIncludeTables] = useState(true);
  const [includeTechnical, setIncludeTechnical] = useState(true);
  const [includeExplanations, setIncludeExplanations] = useState(true);
  const [includeAi, setIncludeAi] = useState(true);
  const [includeGlossary, setIncludeGlossary] = useState(true);
  const [includeReferences, setIncludeReferences] = useState(true);
  const [csvDataset, setCsvDataset] = useState("planets");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  const prevOpenRef = useRef(open);
  useEffect(() => {
    if (open && !prevOpenRef.current) {
      queueMicrotask(() => {
        setModuleId(initialModule);
        setDepth(readingDepth);
        setStyle(chartStyle);
        setError(null);
      });
    } else if (!open && prevOpenRef.current) {
      queueMicrotask(() => {
        setPreviewUrl((cur) => {
          if (cur) URL.revokeObjectURL(cur);
          return null;
        });
      });
    }
    prevOpenRef.current = open;
  }, [open, initialModule, readingDepth, chartStyle]);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  const buildPayload = () => ({
    birth,
    module: moduleId,
    depth,
    lang,
    chart_style: style,
    include_charts: includeCharts,
    include_tables: includeTables,
    include_technical: includeTechnical,
    include_explanations: includeExplanations,
    include_ai: includeAi,
    include_glossary: includeGlossary,
    include_references: includeReferences,
    date_iso: dateIso,
    partner_b: partnerB || undefined,
    synastry_mode: synastryMode,
    bride_is: brideIs,
    target_year: targetYear,
    ai_history: aiHistory && aiHistory.length > 0 ? aiHistory : undefined,
  });

  const generatePdf = async (action: "preview" | "download") => {
    setBusy(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/api/export/pdf`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(buildPayload()),
      });
      if (!res.ok) {
        const d = await res.json().catch(() => ({}));
        throw new Error(d.detail || `PDF generation failed (${res.status})`);
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      if (action === "preview") {
        if (previewUrl) URL.revokeObjectURL(previewUrl);
        setPreviewUrl(url);
        onToast?.("PDF preview ready", "info");
      } else {
        const a = document.createElement("a");
        a.href = url;
        a.download = `jyotishveda_${birth.name.replace(/[^A-Za-z0-9_-]+/g, "_")}_${moduleId}_${lang}.pdf`;
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 4000);
        onToast?.("Structured PDF report downloaded", "ok");
      }
    } catch (e: any) {
      setError(e.message || "Could not generate PDF.");
    } finally {
      setBusy(false);
    }
  };

  const downloadData = async (kind: "json" | "csv") => {
    setBusy(true);
    setError(null);
    try {
      const endpoint = kind === "json" ? "/api/export/json" : "/api/export/csv";
      const body = kind === "json" ? { birth, extras: { ai_history: aiHistory || [] } } : { birth, dataset: csvDataset };
      const res = await fetch(`${API_BASE}${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!res.ok) {
        const d = await res.json().catch(() => ({}));
        throw new Error(d.detail || `Export failed (${res.status})`);
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = kind === "json"
        ? `jyotishveda_${birth.name.replace(/[^A-Za-z0-9_-]+/g, "_")}.json`
        : `jyotishveda_${birth.name.replace(/[^A-Za-z0-9_-]+/g, "_")}_${csvDataset}.csv`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 4000);
      onToast?.(`Exported ${kind.toUpperCase()} data file`, "ok");
    } catch (e: any) {
      setError(e.message || `Could not export ${kind.toUpperCase()}.`);
    } finally {
      setBusy(false);
    }
  };

  return createPortal(
    <AnimatePresence>
      {open && (
        <div className="no-print" style={{ position: "fixed", inset: 0, zIndex: 2300 }}>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="drawer-backdrop"
            style={{ zIndex: 2300 }}
            onClick={onClose}
          />
          <div style={{ position: "fixed", inset: 0, zIndex: 2310, display: "grid", placeItems: "center", padding: 16, pointerEvents: "none" }}>
            <motion.div
              initial={{ opacity: 0, y: 12, scale: 0.985 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 8, scale: 0.985 }}
              transition={{ type: "spring", stiffness: 360, damping: 32 }}
              className="birth-popover-panel"
              style={{
                pointerEvents: "auto",
                width: "min(980px, 100%)",
                maxHeight: "90vh",
                overflowY: "auto",
                padding: 22,
              }}
              role="dialog"
              aria-modal="true"
              aria-label="Export JyotishVeda PDF Report"
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, marginBottom: 14 }}>
                <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                  <div className="brand-crest" style={{ width: 34, height: 34 }} aria-hidden="true">
                    <FileText size={16} />
                  </div>
                  <div>
                    <h2 style={{ fontSize: "1.2rem", color: "var(--primary)", margin: 0 }}>Export Report & Data</h2>
                    <div style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>
                      Vector PDF (English & हिंदी Devanagari) generated server-side from verified Swiss Ephemeris data — never screenshots.
                    </div>
                  </div>
                </div>
                <button type="button" className="btn btn-icon" aria-label="Close export modal" onClick={onClose}>
                  <X size={15} />
                </button>
              </div>

              <div className={previewUrl ? "grid-2" : ""} style={{ gap: 16, alignItems: "start" }}>
                <div style={{ display: "flex", flexDirection: "column", gap: 13 }}>
                  <div className="field">
                    <label htmlFor="pdf-module-select">Report Scope</label>
                    <select id="pdf-module-select" className="select" value={moduleId} onChange={(e) => { setModuleId(e.target.value); setPreviewUrl(null); }}>
                      {PDF_MODULES.map((m) => (
                        <option key={m.id} value={m.id}>{m.group} — {m.label}</option>
                      ))}
                    </select>
                  </div>

                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(140px, 1fr))", gap: 10 }}>
                    <div className="field">
                      <label htmlFor="pdf-depth-select">Reading Depth</label>
                      <select id="pdf-depth-select" className="select" value={depth} onChange={(e) => setDepth(e.target.value as ReadingDepth)}>
                        <option value="plain">Plain English</option>
                        <option value="balanced">Balanced</option>
                        <option value="scholar">Jyotish Scholar</option>
                      </select>
                    </div>
                    <div className="field">
                      <label htmlFor="pdf-lang-select">Language</label>
                      <select id="pdf-lang-select" className="select" value={lang} onChange={(e) => setLang(e.target.value as "en" | "hi")}>
                        <option value="en">English</option>
                        <option value="hi">हिंदी (Hindi + Sanskrit)</option>
                      </select>
                    </div>
                    <div className="field">
                      <label htmlFor="pdf-style-select">Chart Style</label>
                      <select id="pdf-style-select" className="select" value={style} onChange={(e) => setStyle(e.target.value as ChartStyle)}>
                        <option value="north">North Indian (Diamond)</option>
                        <option value="south">South Indian (Square)</option>
                        <option value="east">East Indian (Bengali)</option>
                      </select>
                    </div>
                  </div>

                  <div
                    style={{
                      background: "var(--glass-bg-soft)",
                      border: "1px solid var(--glass-border-outer)",
                      borderRadius: 12,
                      padding: 12,
                    }}
                  >
                    <div style={{ fontSize: "0.78rem", fontWeight: 700, color: "var(--primary)", marginBottom: 8 }}>Include Sections</div>
                    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: 7, fontSize: "0.82rem" }}>
                      {[
                        ["Charts (D1, D9, Vargas, Bars)", includeCharts, setIncludeCharts],
                        ["Planetary & Data Tables", includeTables, setIncludeTables],
                        ["Technical Calculations", includeTechnical, setIncludeTechnical],
                        ["Beginner Explanations", includeExplanations, setIncludeExplanations],
                        ["AI Conversation Notes", includeAi, setIncludeAi],
                        ["Astrology Glossary", includeGlossary, setIncludeGlossary],
                        ["References & Limitations", includeReferences, setIncludeReferences],
                      ].map(([lbl, checked, setter]) => (
                        <label key={lbl as string} style={{ display: "flex", alignItems: "center", gap: 7, cursor: "pointer", color: "var(--text-primary)" }}>
                          <input type="checkbox" checked={checked as boolean} onChange={(e) => (setter as (v: boolean) => void)(e.target.checked)} />
                          {lbl as string}
                        </label>
                      ))}
                    </div>
                  </div>

                  {["milan", "synastry", "relationship_dossier"].includes(moduleId) && !partnerB && (
                    <div className="banner banner-warn" style={{ marginBottom: 0 }}>
                      Open <strong>Kundali Milan</strong> or <strong>Synastry Overlay</strong> and run a comparison with Person B to include both charts in this PDF.
                    </div>
                  )}

                  {error && (
                    <div className="banner banner-warn" role="alert" style={{ marginBottom: 0 }}>
                      {error}
                    </div>
                  )}

                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                    <button type="button" className="btn" disabled={busy} onClick={() => generatePdf("preview")}>
                      {busy ? <Loader2 size={14} style={{ animation: "spin 0.8s linear infinite" }} /> : <Eye size={14} />}
                      Preview PDF
                    </button>
                    <button type="button" className="btn btn-primary" disabled={busy} onClick={() => generatePdf("download")}>
                      {busy ? <Loader2 size={14} style={{ animation: "spin 0.8s linear infinite" }} /> : <Download size={14} />}
                      Download PDF
                    </button>
                  </div>

                  {/* Structured Data Export (JSON + CSV) */}
                  <div style={{ borderTop: "1px solid var(--glass-border-outer)", paddingTop: 12, marginTop: 2 }}>
                    <div style={{ fontSize: "0.78rem", fontWeight: 700, color: "var(--primary)", marginBottom: 6 }}>
                      Structured Data Export
                    </div>
                    <div style={{ fontSize: "0.77rem", color: "var(--text-muted)", marginBottom: 8 }}>
                      JSON exports the complete verified chart payload (all systems & metadata). CSV exports clean spreadsheets (UTF-8 BOM for Excel).
                    </div>
                    <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
                      <button type="button" className="btn btn-sm" disabled={busy} onClick={() => downloadData("json")}>
                        <FileJson size={13} /> Export JSON
                      </button>
                      <select className="select" style={{ width: "auto", minWidth: 155, padding: "5px 10px" }} value={csvDataset} onChange={(e) => setCsvDataset(e.target.value)} aria-label="CSV dataset">
                        <option value="planets">Planets CSV</option>
                        <option value="shadbala">Shadbala CSV</option>
                        <option value="ashtakavarga">Ashtakavarga SAV CSV</option>
                        <option value="dashas">Vimshottari Dashas CSV</option>
                        <option value="yogas">Yogas & Doshas CSV</option>
                      </select>
                      <button type="button" className="btn btn-sm" disabled={busy} onClick={() => downloadData("csv")}>
                        <FileSpreadsheet size={13} /> Export CSV
                      </button>
                    </div>
                  </div>
                </div>

                {previewUrl && (
                  <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                    <div style={{ fontSize: "0.78rem", fontWeight: 700, color: "var(--primary)" }}>Live PDF Preview</div>
                    <iframe
                      title="JyotishVeda PDF Preview"
                      src={previewUrl}
                      style={{
                        width: "100%",
                        height: 490,
                        border: "1px solid var(--glass-border-outer)",
                        borderRadius: 12,
                        background: "#fff",
                      }}
                    />
                  </div>
                )}
              </div>
            </motion.div>
          </div>
        </div>
      )}
    </AnimatePresence>,
    document.body,
  );
};
