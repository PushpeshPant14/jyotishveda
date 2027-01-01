import React, { useEffect } from "react";
import { createPortal } from "react-dom";
import { CheckCircle2, Info, X } from "lucide-react";

export interface ToastMsg {
  id: number;
  text: string;
  tone?: "ok" | "info" | "warn";
}

export const ToastStack: React.FC<{ toasts: ToastMsg[]; onDismiss: (id: number) => void }> = ({ toasts, onDismiss }) => {
  useEffect(() => {
    if (!toasts.length) return;
    const timers = toasts.map((t) => window.setTimeout(() => onDismiss(t.id), 3200));
    return () => timers.forEach((id) => window.clearTimeout(id));
  }, [toasts, onDismiss]);

  if (!toasts.length) return null;
  return createPortal(
    <div
      aria-live="polite"
      className="no-print"
      style={{
        position: "fixed",
        bottom: 20,
        left: "50%",
        transform: "translateX(-50%)",
        zIndex: 2500,
        display: "flex",
        flexDirection: "column",
        gap: 8,
        pointerEvents: "none",
      }}
    >
      {toasts.map((t) => (
        <div
          key={t.id}
          style={{
            pointerEvents: "auto",
            display: "inline-flex",
            alignItems: "center",
            gap: 8,
            padding: "9px 15px",
            borderRadius: 999,
            background: "var(--glass-menu-bg)",
            backdropFilter: "blur(28px) saturate(210%)",
            WebkitBackdropFilter: "blur(28px) saturate(210%)",
            border: `1px solid ${t.tone === "ok" ? "var(--emerald)" : t.tone === "warn" ? "var(--amber)" : "var(--gold)"}`,
            boxShadow: "inset 0 1px 0 var(--glass-spec), 0 14px 36px rgba(0,0,0,0.22)",
            fontSize: "0.8rem",
            fontWeight: 600,
            color: "var(--text)",
            animation: "fadeSlide 0.22s var(--spring)",
          }}
        >
          {t.tone === "ok" ? (
            <CheckCircle2 size={14} style={{ color: "var(--emerald)" }} />
          ) : (
            <Info size={14} style={{ color: "var(--gold)" }} />
          )}
          <span>{t.text}</span>
          <button
            type="button"
            aria-label="Dismiss notification"
            onClick={() => onDismiss(t.id)}
            style={{ border: "none", background: "transparent", color: "var(--text-faint)", cursor: "pointer", padding: 0, display: "grid" }}
          >
            <X size={12} />
          </button>
        </div>
      ))}
    </div>,
    document.body,
  );
};
