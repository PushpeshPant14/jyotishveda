import React from "react";
import { FileText } from "lucide-react";

interface Props {
  moduleId: string;
  label?: string;
  subtitle?: string;
  onExportPdf: (moduleId: string) => void;
}

export const ModuleExportBar: React.FC<Props> = ({ moduleId, label, subtitle, onExportPdf }) => (
  <div
    className="no-print"
    style={{
      display: "flex",
      justifyContent: "space-between",
      alignItems: "center",
      gap: 10,
      marginBottom: 12,
      flexWrap: "wrap",
    }}
  >
    <div style={{ fontSize: "0.84rem", color: "var(--text-muted)" }}>
      {label && <strong style={{ color: "var(--primary)", marginRight: 6 }}>{label}</strong>}
      {subtitle}
    </div>
    <button
      type="button"
      className="btn btn-sm"
      onClick={() => onExportPdf(moduleId)}
      aria-label={`Export ${label || moduleId} as PDF`}
    >
      <FileText size={13} aria-hidden="true" />
      Export PDF
    </button>
  </div>
);
