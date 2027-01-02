import React from "react";
import { FileDown } from "lucide-react";

interface Props {
  moduleId: string;
  label?: string;
  subtitle?: string;
  onExportPdf: (moduleId: string) => void;
}

export const ModuleExportBar: React.FC<Props> = ({ moduleId, label, subtitle, onExportPdf }) => (
  <header
    className="module-page-header no-print"
    style={{
      display: "flex",
      justifyContent: "space-between",
      alignItems: "flex-end",
      gap: 14,
      marginBottom: 14,
      padding: "2px 4px 0",
      flexWrap: "wrap",
    }}
  >
    <div style={{ minWidth: 0 }}>
      {label && (
        <h1
          style={{
            fontSize: "1.4rem",
            fontWeight: 650,
            color: "var(--primary)",
            margin: 0,
            lineHeight: 1.2,
          }}
        >
          {label}
        </h1>
      )}
      {subtitle && (
        <p style={{ margin: "4px 0 0", fontSize: "0.875rem", color: "var(--text-muted)", lineHeight: 1.45 }}>
          {subtitle}
        </p>
      )}
    </div>
    <button
      type="button"
      className="btn btn-sm"
      style={{ flexShrink: 0, background: "var(--glass-bg-soft)" }}
      onClick={() => onExportPdf(moduleId)}
      aria-label={`Export ${label || moduleId} section as PDF`}
    >
      <FileDown size={13} aria-hidden="true" />
      Section PDF
    </button>
  </header>
);
