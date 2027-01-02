import React, { useCallback, useEffect, useState } from "react";
import {
  BookOpen,
  CheckCircle2,
  FileText,
  KeyRound,
  Loader2,
  RefreshCw,
  Send,
  Settings,
  ShieldAlert,
  Sparkles,
  Trash2,
} from "lucide-react";
import { API_BASE, type BirthInput, type ReadingDepth } from "../types";

export interface AiMessage {
  role: "user" | "assistant";
  content: string;
  mode?: string;
  model?: string;
  verification?: { verified_mentions: string[]; potential_mismatches: string[]; clean: boolean };
  usage?: any;
  timestamp: string;
}

interface Props {
  chart: any;
  birth: BirthInput;
  readingDepth?: ReadingDepth;
  onHistoryChange?: (messages: AiMessage[]) => void;
  onExportPdf?: (moduleId: string) => void;
}

const AI_SETTINGS_KEY = "jyotishveda_ai_settings_v2";
const AI_HISTORY_KEY = "jyotishveda_ai_history_v2";

interface ModelOption {
  id: string;
  label: string;
  tier?: string;
}

function renderStructuredMarkdown(text: string) {
  const blocks = text.split(/\n(?=###\s+)/);
  return blocks.map((block, bi) => {
    const m = block.match(/^###\s+(.+)\n([\s\S]*)$/);
    if (m) {
      const heading = m[1].trim();
      const body = m[2].trim();
      return (
        <div key={bi} style={{ marginBottom: 10 }}>
          <div style={{ fontWeight: 700, fontSize: "0.86rem", color: "var(--primary)", marginBottom: 3 }}>{heading}</div>
          <div style={{ fontSize: "0.87rem", lineHeight: 1.6, whiteSpace: "pre-wrap", color: "var(--text-primary)" }}>
            {body.replace(/\*\*(.*?)\*\*/g, "$1")}
          </div>
        </div>
      );
    }
    return (
      <div key={bi} style={{ fontSize: "0.87rem", lineHeight: 1.6, whiteSpace: "pre-wrap", marginBottom: 6 }}>
        {block.replace(/\*\*(.*?)\*\*/g, "$1")}
      </div>
    );
  });
}

function maskHint(raw: string): string {
  const k = raw.trim();
  if (!k) return "";
  if (k.length <= 8) return "••••";
  return `${k.slice(0, k.startsWith("sk-or-") ? 6 : 4)}…${k.slice(-4)}`;
}

export const ReadingsAiTab: React.FC<Props> = ({
  chart,
  birth,
  readingDepth = "balanced",
  onHistoryChange,
  onExportPdf,
}) => {
  const [quickQs, setQuickQs] = useState<{ id: string; label: string }[]>([]);
  const [guidedAnswer, setGuidedAnswer] = useState<any>(null);
  const [loadingG, setLoadingG] = useState(false);

  const [showKeySettings, setShowKeySettings] = useState(false);
  const [enabledByok, setEnabledByok] = useState<boolean>(() => {
    try {
      const s = JSON.parse(localStorage.getItem(AI_SETTINGS_KEY) || "null");
      return s ? Boolean(s.enabledByok) : true;
    } catch { return true; }
  });
  const [provider, setProvider] = useState<"openrouter" | "gemini" | "openai">(() => {
    try {
      const s = JSON.parse(localStorage.getItem(AI_SETTINGS_KEY) || "null");
      return s?.provider === "gemini" || s?.provider === "openai" ? s.provider : "openrouter";
    } catch { return "openrouter"; }
  });
  const [apiKey, setApiKey] = useState<string>(() => {
    try {
      const s = JSON.parse(localStorage.getItem(AI_SETTINGS_KEY) || "null");
      return s?.apiKey || "";
    } catch { return ""; }
  });
  const [model, setModel] = useState<string>(() => {
    try {
      const s = JSON.parse(localStorage.getItem(AI_SETTINGS_KEY) || "null");
      return s?.model || "google/gemini-2.0-flash-001";
    } catch { return "google/gemini-2.0-flash-001"; }
  });
  const [models, setModels] = useState<ModelOption[]>([]);
  const [modelsLoading, setModelsLoading] = useState(false);
  const [testState, setTestState] = useState<{ ok?: boolean; msg?: string; latency?: number; busy?: boolean } | null>(null);

  const [question, setQuestion] = useState("What are the strongest themes for my career and growth right now?");
  const [messages, setMessages] = useState<AiMessage[]>(() => {
    try {
      const raw = localStorage.getItem(AI_HISTORY_KEY);
      return raw ? JSON.parse(raw) : [];
    } catch { return []; }
  });
  const [asking, setAsking] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/guided_questions`)
      .then((r) => r.json())
      .then((d) => setQuickQs(d.questions || []))
      .catch(() => {});
  }, []);

  const loadModels = useCallback((prov: string, refresh = false) => {
    setModelsLoading(true);
    fetch(`${API_BASE}/api/ai/models?provider=${encodeURIComponent(prov)}&refresh=${refresh}`)
      .then((r) => r.json())
      .then((d) => {
        const list: ModelOption[] = d.models || [];
        setModels(list);
        if (d.default_model && !list.some((m) => m.id === model)) {
          setModel(d.default_model);
        }
      })
      .catch(() => {})
      .finally(() => setModelsLoading(false));
  }, [model]);

  useEffect(() => {
    let active = true;
    fetch(`${API_BASE}/api/ai/models?provider=${encodeURIComponent(provider)}&refresh=false`)
      .then((r) => r.json())
      .then((d) => {
        if (!active) return;
        const list: ModelOption[] = d.models || [];
        setModels(list);
        if (d.default_model && list.length > 0) {
          setModel((cur) => (list.some((m) => m.id === cur) ? cur : d.default_model));
        }
      })
      .catch(() => {});
    return () => { active = false; };
  }, [provider]);

  const persistSettings = (next: { enabledByok: boolean; provider: "openrouter" | "gemini" | "openai"; apiKey: string; model: string }) => {
    setEnabledByok(next.enabledByok);
    setProvider(next.provider);
    setApiKey(next.apiKey);
    setModel(next.model);
    try { localStorage.setItem(AI_SETTINGS_KEY, JSON.stringify(next)); } catch {}
  };

  const persistMessages = (next: AiMessage[]) => {
    setMessages(next);
    onHistoryChange?.(next);
    try { localStorage.setItem(AI_HISTORY_KEY, JSON.stringify(next.slice(-30))); } catch {}
  };

  const testConnection = async () => {
    setTestState({ busy: true });
    try {
      const r = await fetch(`${API_BASE}/api/ai/test`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ provider, api_key: enabledByok ? apiKey.trim() : "", model }),
      });
      const d = await r.json();
      if (d.ok) {
        setTestState({ ok: true, msg: `${d.message} (${d.key_hint || d.source})`, latency: d.latency_ms });
      } else {
        setTestState({ ok: false, msg: d.error || "Connection failed.", latency: d.latency_ms });
      }
    } catch {
      setTestState({ ok: false, msg: "Could not reach backend to test API connection." });
    }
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

  const askAssistant = async () => {
    const q = question.trim();
    if (!q) return;
    setAsking(true);
    setErr(null);
    const userMsg: AiMessage = { role: "user", content: q, timestamp: new Date().toISOString() };
    const nextWithUser = [...messages, userMsg];
    persistMessages(nextWithUser);
    try {
      const r = await fetch(`${API_BASE}/api/ai/interpret`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          birth,
          question: q,
          provider,
          api_key: enabledByok && apiKey.trim() ? apiKey.trim() : undefined,
          model,
          reading_depth: readingDepth,
          history: messages.slice(-6).map((m) => ({ role: m.role, content: m.content })),
        }),
      });
      if (!r.ok) {
        const d = await r.json().catch(() => ({}));
        throw new Error(d.detail || `Request failed (${r.status})`);
      }
      const d = await r.json();
      const assistantMsg: AiMessage = {
        role: "assistant",
        content: d.answer,
        mode: d.mode,
        model: d.model,
        verification: d.verification,
        usage: d.usage,
        timestamp: new Date().toISOString(),
      };
      persistMessages([...nextWithUser, assistantMsg]);
      setQuestion("");
    } catch (e: any) {
      setErr(e.message || "Assistant request failed.");
    } finally {
      setAsking(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div className="card">
        <div className="card-header" style={{ flexWrap: "wrap", gap: 8 }}>
          <div>
            <h1 className="card-title" style={{ fontSize: "1.3rem" }}>
              <Sparkles size={18} style={{ color: "var(--gold)" }} aria-hidden="true" /> Ask Your Chart — AI & Guided Q&A
            </h1>
            <p className="card-subtitle">Instant offline synthesis from D1, D2, D9, D10, Shadbala, SAV, Dashas & live transits — zero API key required</p>
          </div>
          <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
            <span className="badge badge-emerald"><CheckCircle2 size={12} /> 100% Rule-Cited</span>
            {onExportPdf && (
              <button type="button" className="btn btn-sm" onClick={() => onExportPdf(messages.length > 0 ? "ai_conversation" : "readings")}>
                <FileText size={13} /> Export PDF
              </button>
            )}
          </div>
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
            <div style={{ fontSize: "0.9rem", lineHeight: 1.6 }}>
              {readingDepth === "scholar" ? guidedAnswer.answer_scholar : guidedAnswer.answer_plain}
            </div>
            {readingDepth === "balanced" && (
              <div className="num" style={{ fontSize: "0.78rem", color: "var(--text-faint)", marginTop: 6 }}>{guidedAnswer.answer_scholar}</div>
            )}
            <div style={{ display: "flex", flexWrap: "wrap", gap: 5, marginTop: 10 }}>
              {guidedAnswer.basis.map((b: string, i: number) => (
                <span key={i} className="badge badge-muted num">{b}</span>
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="card">
        <div className="card-header" style={{ flexWrap: "wrap", gap: 8 }}>
          <div>
            <h2 className="card-title"><BookOpen size={17} aria-hidden="true" /> Grounded AI Assistant (OpenRouter, Gemini & OpenAI)</h2>
            <p className="card-subtitle">
              7-part structured explanations grounded in DE441 JSON — keys stay in your browser localStorage only and are never logged.
            </p>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button type="button" className="btn btn-sm" onClick={() => setShowKeySettings((v) => !v)} aria-expanded={showKeySettings}>
              <Settings size={13} /> AI Settings {enabledByok && apiKey ? `(${maskHint(apiKey)})` : ""}
            </button>
            {messages.length > 0 && (
              <button type="button" className="btn btn-sm" onClick={() => persistMessages([])}>
                <Trash2 size={13} /> Clear Chat
              </button>
            )}
          </div>
        </div>

        {showKeySettings && (
          <div
            style={{
              background: "var(--glass-bg-soft)",
              border: "1px solid var(--glass-border-outer)",
              borderRadius: 14,
              padding: 14,
              marginBottom: 14,
              display: "flex",
              flexDirection: "column",
              gap: 12,
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
              <label style={{ display: "inline-flex", alignItems: "center", gap: 8, fontSize: "0.86rem", fontWeight: 600, cursor: "pointer" }}>
                <input
                  type="checkbox"
                  checked={enabledByok}
                  onChange={(e) => persistSettings({ enabledByok: e.target.checked, provider, apiKey, model })}
                />
                Enable custom API key (BYOK — stored only on this device)
              </label>
              <div style={{ fontSize: "0.75rem", color: "var(--text-faint)" }}>
                Leave blank to use deterministic 7-part offline synthesis.
              </div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(185px, 1fr))", gap: 10 }}>
              <div className="field">
                <label htmlFor="ai-provider-select">Provider</label>
                <select
                  id="ai-provider-select"
                  className="select"
                  value={provider}
                  onChange={(e) => {
                    const p = e.target.value as "openrouter" | "gemini" | "openai";
                    const def = p === "openrouter" ? "google/gemini-2.0-flash-001" : p === "openai" ? "gpt-4o-mini" : "gemini-2.0-flash";
                    persistSettings({ enabledByok, provider: p, apiKey, model: def });
                    setTestState(null);
                  }}
                >
                  <option value="openrouter">OpenRouter (Recommended · 40+ models)</option>
                  <option value="gemini">Google Gemini Direct</option>
                  <option value="openai">OpenAI Direct</option>
                </select>
              </div>

              <div className="field">
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <label htmlFor="ai-model-select">Default Model</label>
                  <button
                    type="button"
                    className="btn btn-sm"
                    style={{ padding: "1px 6px", fontSize: "0.75rem" }}
                    onClick={() => loadModels(provider, true)}
                    disabled={modelsLoading}
                    aria-label="Refresh model list"
                  >
                    <RefreshCw size={11} />
                  </button>
                </div>
                <select
                  id="ai-model-select"
                  className="select"
                  value={model}
                  onChange={(e) => persistSettings({ enabledByok, provider, apiKey, model: e.target.value })}
                >
                  {models.length === 0 && <option value={model}>{model}</option>}
                  {models.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.label}{m.tier === "free" ? " (Free)" : m.tier === "recommended" ? " ★" : ""}
                    </option>
                  ))}
                </select>
              </div>

              <div className="field">
                <label htmlFor="ai-key-input">API Key ({provider})</label>
                <div style={{ position: "relative" }}>
                  <input
                    id="ai-key-input"
                    className="input"
                    type="password"
                    autoComplete="off"
                    disabled={!enabledByok}
                    style={{ width: "100%", paddingLeft: 32 }}
                    value={apiKey}
                    onChange={(e) => persistSettings({ enabledByok, provider, apiKey: e.target.value, model })}
                    placeholder={provider === "openrouter" ? "sk-or-v1-…" : "Paste API key"}
                  />
                  <KeyRound size={14} style={{ position: "absolute", left: 10, top: "50%", transform: "translateY(-50%)", color: "var(--text-faint)" }} aria-hidden="true" />
                </div>
              </div>
            </div>

            <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
              <button type="button" className="btn btn-sm btn-primary" disabled={testState?.busy} onClick={testConnection}>
                {testState?.busy ? <Loader2 size={13} style={{ animation: "spin 0.8s linear infinite" }} /> : <CheckCircle2 size={13} />}
                Test API Connection
              </button>
              {apiKey && (
                <button
                  type="button"
                  className="btn btn-sm"
                  onClick={() => { persistSettings({ enabledByok, provider, apiKey: "", model }); setTestState(null); }}
                >
                  <Trash2 size={13} /> Remove Key
                </button>
              )}
              {testState && !testState.busy && (
                <span className={`badge ${testState.ok ? "badge-emerald" : "badge-vermilion"}`}>
                  {testState.msg}{testState.latency ? ` · ${testState.latency}ms` : ""}
                </span>
              )}
            </div>
          </div>
        )}

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <input
            className="input"
            style={{ flex: 1, minWidth: 240 }}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && askAssistant()}
            placeholder="Ask a question about your birth chart, timing, strengths, or remedies…"
            aria-label="Ask AI astrology question"
          />
          <button type="button" className="btn btn-primary" onClick={askAssistant} disabled={asking || !question.trim()}>
            <Send size={14} /> {asking ? "Analyzing…" : "Ask"}
          </button>
        </div>

        {err && <div className="banner banner-warn" role="alert" style={{ marginTop: 10 }}>{err}</div>}

        {messages.length > 0 && (
          <div style={{ display: "flex", flexDirection: "column", gap: 10, marginTop: 14 }}>
            {messages.map((m, idx) => (
              <div
                key={idx}
                className="stat-tile"
                style={{
                  borderLeft: m.role === "user" ? "3px solid var(--primary)" : "3px solid var(--gold)",
                  padding: 14,
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap", marginBottom: 6 }}>
                  <div style={{ display: "flex", gap: 6, alignItems: "center", flexWrap: "wrap" }}>
                    <span className={`badge ${m.role === "user" ? "badge-primary" : "badge-muted"}`}>
                      {m.role === "user" ? "You" : m.model || m.mode || "JyotishVeda AI"}
                    </span>
                    {m.verification && (
                      m.verification.clean ? (
                        <span className="badge badge-emerald">
                          <CheckCircle2 size={12} /> Verified ({m.verification.verified_mentions.length})
                        </span>
                      ) : (
                        <span className="badge badge-vermilion">
                          <ShieldAlert size={12} /> {m.verification.potential_mismatches.length} mismatch(es)
                        </span>
                      )
                    )}
                    {m.usage?.total_tokens && (
                      <span className="num" style={{ fontSize: "0.75rem", color: "var(--text-faint)" }}>
                        {m.usage.total_tokens} tokens
                      </span>
                    )}
                  </div>
                  <span className="num" style={{ fontSize: "0.75rem", color: "var(--text-faint)" }}>
                    {new Date(m.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                  </span>
                </div>
                {m.role === "assistant" ? renderStructuredMarkdown(m.content) : (
                  <div style={{ fontSize: "0.92rem", fontWeight: 550 }}>{m.content}</div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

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
                <div style={{ fontWeight: 700, fontSize: "0.92rem", color: "var(--primary)" }}>{pt.heading}</div>
                <div className="num" style={{ fontSize: "0.78rem", color: "var(--gold)", margin: "2px 0 5px" }}>{pt.citation}</div>
                <div style={{ fontSize: "0.86rem", lineHeight: 1.58 }}>{pt.text}</div>
              </div>
            ))}
          </div>
        </div>
      ))}

      <div className="banner banner-info">{chart.interpretations.boundary_note}</div>
    </div>
  );
};
