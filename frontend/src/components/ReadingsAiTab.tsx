import React, { useEffect, useState } from "react";
import { BookOpen, CheckCircle2, KeyRound, Send, Settings, ShieldAlert, Sparkles } from "lucide-react";
import { API_BASE, type BirthInput, type ReadingDepth } from "../types";

interface Props {
  chart: any;
  birth: BirthInput;
  readingDepth?: ReadingDepth;
}

const AI_KEY_STORAGE = "jyotishveda_byok_v1";

export const ReadingsAiTab: React.FC<Props> = ({ chart, birth, readingDepth = "balanced" }) => {
  const [quickQs, setQuickQs] = useState<{ id: string; label: string }[]>([]);
  const [guidedAnswer, setGuidedAnswer] = useState<any>(null);
  const [loadingG, setLoadingG] = useState(false);

  const [showKeySettings, setShowKeySettings] = useState(false);
  const [provider, setProvider] = useState<"gemini" | "openai">(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(AI_KEY_STORAGE) || "null");
      return saved?.provider === "openai" ? "openai" : "gemini";
    } catch {
      return "gemini";
    }
  });
  const [apiKey, setApiKey] = useState(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(AI_KEY_STORAGE) || "null");
      return saved?.apiKey || "";
    } catch {
      return "";
    }
  });
  const [question, setQuestion] = useState("What are the strongest themes for my career and dharma right now?");
  const [aiReply, setAiReply] = useState<any>(null);
  const [asking, setAsking] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/guided_questions`)
      .then((r) => r.json())
      .then((d) => setQuickQs(d.questions || []))
      .catch(() => {});
  }, []);

  const saveKeyLocally = (prov: "gemini" | "openai", key: string) => {
    setProvider(prov);
    setApiKey(key);
    try { localStorage.setItem(AI_KEY_STORAGE, JSON.stringify({ provider: prov, apiKey: key })); } catch {}
  };

  const runGuided = async (qid: string) => {
    setLoadingG(true);
    try {
      const r = await fetch(`${API_BASE}/api/ask_guided`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ birth, question_id: qid }),
      });
      if (r.ok) setGuidedAnswer(await r.json());
    } finally {
      setLoadingG(false);
    }
  };

  const askAcharya = async () => {
    if (!question.trim()) return;
    setAsking(true);
    setErr(null);
    try {
      const r = await fetch(`${API_BASE}/api/ai/interpret`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ birth, question, provider, api_key: apiKey.trim() || undefined }),
      });
      if (!r.ok) {
        const d = await r.json().catch(() => ({}));
        throw new Error(d.detail || "Request failed");
      }
      setAiReply(await r.json());
    } catch (e: any) {
      setErr(e.message);
    } finally {
      setAsking(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Guided Instant Q&A Chips (100% Offline Deterministic!) */}
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title"><Sparkles size={18} style={{ color: "var(--gold)" }} /> Ask Your Chart — Guided Q&A Studio</h3>
            <p className="card-subtitle">Instant offline synthesis from D1, D2, D9, D10, Shadbala, SAV, Dashas & live transits — zero API key required</p>
          </div>
          <span className="badge badge-emerald"><CheckCircle2 size={12} /> 100% Rule-Cited</span>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: 7, marginBottom: 14 }}>
          {quickQs.map((q) => (
            <button
              key={q.id}
              type="button"
              className={`btn btn-sm ${guidedAnswer?.question === q.label ? "btn-primary" : ""}`}
              onClick={() => runGuided(q.id)}
              disabled={loadingG}
            >
              {q.label}
            </button>
          ))}
        </div>

        {loadingG && <div style={{ padding: 12 }}><span className="loading-pulse" /> Synthesizing chart rules…</div>}
        {guidedAnswer && !loadingG && (
          <div className="stat-tile" style={{ borderColor: "var(--gold)", padding: 15 }}>
            <div className="stat-label" style={{ color: "var(--gold)" }}>{guidedAnswer.question}</div>
            <div style={{ fontFamily: "'Fraunces', Georgia, serif", fontSize: "1.06rem", fontWeight: 700, color: "var(--primary)", margin: "4px 0 6px" }}>
              {guidedAnswer.headline}
            </div>
            <div style={{ fontSize: "0.86rem", lineHeight: 1.55 }}>
              {readingDepth === "scholar" ? guidedAnswer.answer_scholar : guidedAnswer.answer_plain}
            </div>
            {readingDepth === "balanced" && (
              <div className="num" style={{ fontSize: "0.78rem", color: "var(--text-faint)", marginTop: 6 }}>{guidedAnswer.answer_scholar}</div>
            )}
            <div style={{ display: "flex", flexWrap: "wrap", gap: 5, marginTop: 10 }}>
              {guidedAnswer.basis.map((b: string, i: number) => (
                <span key={i} className="badge badge-muted mono">{b}</span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Optional BYOK Free-Form AI Q&A */}
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title"><BookOpen size={17} /> Free-Form Grounded AI Q&A (Optional BYOK)</h3>
            <p className="card-subtitle">API key stays in your browser's localStorage only — every answer is verified against DE441 positions</p>
          </div>
          <button className="btn btn-sm" onClick={() => setShowKeySettings((v) => !v)}>
            <Settings size={13} /> {apiKey ? "Key Saved" : "Configure API Key"}
          </button>
        </div>

        {showKeySettings && (
          <div className="ai-key-grid" style={{ marginBottom: 12 }}>
            <select className="select" value={provider} onChange={(e) => saveKeyLocally(e.target.value as any, apiKey)}>
              <option value="gemini">Google Gemini</option>
              <option value="openai">OpenAI</option>
            </select>
            <div style={{ position: "relative" }}>
              <input
                className="input"
                type="password"
                style={{ width: "100%", paddingLeft: 32 }}
                value={apiKey}
                onChange={(e) => saveKeyLocally(provider, e.target.value)}
                placeholder="Paste key (saved only in localStorage; leave blank for offline grounded summary)"
              />
              <KeyRound size={14} style={{ position: "absolute", left: 10, top: 10, color: "var(--text-faint)" }} />
            </div>
          </div>
        )}

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <input
            className="input"
            style={{ flex: 1, minWidth: 220 }}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && askAcharya()}
            placeholder="Ask a follow-up question about your chart..."
          />
          <button className="btn btn-primary" onClick={askAcharya} disabled={asking}>
            <Send size={14} /> {asking ? "Analyzing…" : "Ask"}
          </button>
        </div>

        {err && <div className="banner banner-warn" style={{ marginTop: 10 }}>{err}</div>}

        {aiReply && (
          <div className="stat-tile" style={{ marginTop: 12 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, marginBottom: 8, flexWrap: "wrap" }}>
              <span className="badge badge-primary">{aiReply.mode}</span>
              {aiReply.verification && (
                aiReply.verification.clean ? (
                  <span className="badge badge-emerald">
                    <CheckCircle2 size={12} /> Placement Check Clean ({aiReply.verification.verified_mentions.length} verified)
                  </span>
                ) : (
                  <span className="badge badge-vermilion">
                    <ShieldAlert size={12} /> {aiReply.verification.potential_mismatches.length} mismatch(es) flagged
                  </span>
                )
              )}
            </div>
            <div style={{ whiteSpace: "pre-wrap", fontSize: "0.85rem", lineHeight: 1.6 }}>{aiReply.answer}</div>
          </div>
        )}
      </div>

      {/* Deterministic Classical Readings */}
      {chart.interpretations.sections.map((sec: any) => (
        <div className="card" key={sec.id}>
          <div className="card-header">
            <div>
              <h3 className="card-title">{sec.title}</h3>
              <p className="card-subtitle">Classical Basis: {sec.source}</p>
            </div>
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {sec.points.map((pt: any, idx: number) => (
              <div key={idx} className="stat-tile">
                <div style={{ fontWeight: 700, fontSize: "0.9rem", color: "var(--primary)" }}>{pt.heading}</div>
                <div className="num" style={{ fontSize: "0.78rem", color: "var(--gold)", margin: "2px 0 5px" }}>{pt.citation}</div>
                <div style={{ fontSize: "0.83rem" }}>{pt.text}</div>
              </div>
            ))}
          </div>
        </div>
      ))}

      <div className="banner banner-info">{chart.interpretations.boundary_note}</div>
    </div>
  );
};
