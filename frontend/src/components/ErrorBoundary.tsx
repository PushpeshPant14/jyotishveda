import React from "react";
import { AlertTriangle, RotateCcw } from "lucide-react";

interface State {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends React.Component<{ children: React.ReactNode }, State> {
  state: State = { hasError: false, message: "" };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, message: error?.message || "Unexpected rendering error" };
  }

  componentDidCatch(error: Error) {
    console.error("[JyotishVeda ErrorBoundary]", error);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{ minHeight: "100vh", display: "grid", placeItems: "center", padding: 24 }}>
          <div className="card" style={{ maxWidth: 460, textAlign: "center", display: "flex", flexDirection: "column", gap: 12, alignItems: "center" }}>
            <AlertTriangle size={28} style={{ color: "var(--vermilion)" }} />
            <h2 style={{ fontSize: "1.15rem", color: "var(--primary)" }}>Something interrupted this view</h2>
            <p style={{ fontSize: "0.84rem", color: "var(--text-muted)", margin: 0 }}>{this.state.message}</p>
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => this.setState({ hasError: false, message: "" })}
            >
              <RotateCcw size={14} /> Recover View
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
