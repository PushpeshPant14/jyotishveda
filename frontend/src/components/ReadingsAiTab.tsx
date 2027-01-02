import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  BookOpen,
  CheckCircle2,
  FileText,
  KeyRound,
  Loader2,
  RefreshCw,
  Search,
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

type ProviderId = "openrouter" | "gemini" | "openai" | "custom";

const AI_SETTINGS_KEY = "jyotishveda_ai_settings_v3";
const AI_HISTORY_KEY = "jyotishveda_ai_history_v2";

const DEFAULT_MODELS: Record<ProviderId, string> = {
  openrouter: "openrouter/free",
  gemini: "gemini-2.5-flash",
  openai: "gpt-4.1-mini",
  custom: "",
};

interface ModelOption {
  id: string;
  label: string;
  tier?: string;
  is_free?: boolean;
  pricing_label?: string;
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
          <div style={{ fontWeight: 700, fontSize: "0.87rem", color: "var(--primary)", marginBottom: 3 }}>{heading}</div>
          <div style={{ fontSize: "0.9rem", lineHeight: 1.62, whiteSpace: "pre-wrap", color: "var(--text)" }}>
            {body.replace(/\*\*(.*?)\*\*/g, "$1")}
          </div>
        </div>
      );
    }
    return (
      <div key={bi} style={{ fontSize: "0.9rem", lineHeight: 1.62, whiteSpace: "pre-wrap", marginBottom: 6 }}>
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

function readStoredSettings() {
  try {
    const v3 = JSON.parse(localStorage.getItem(AI_SETTINGS_KEY) || "null");
    if (v3 && typeof v3 === "object") return v3;
    // Migrate v2 cleanly while replacing retired 2024 default IDs
    const v2 = JSON.parse(localStorage.getItem("jyotishveda_ai_settings_v2") || "null");
    if (v2 && typeof v2 === "object") {
      const prov: ProviderId = v2.provider === "gemini" || v2.provider === "openai" ? v2.provider : "openrouter";
      const oldModel = String(v2.model || "");
      const model =
        oldModel === "gemini-2.0-flash" || oldModel === "google/gemini-2.0-flash-001"
          ? DEFAULT_MODELS[prov]
          : oldModel || DEFAULT_MODELS[prov];
      return { ...v2, provider: prov, model, freeOnly: prov === "openrouter", baseUrl: "" };
    }
  } catch {}
  return null;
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

  const initial = useMemo(() => readStoredSettings(), []);
  const [showKeySettings, setShowKeySettings] = useState(false);
  const [enabledByok, setEnabledByok] = useState<boolean>(initial ? Boolean(initial.enabledByok) : true);
  const [provider, setProvider] = useState<ProviderId>(initial?.provider || "openrouter");
  const [apiKey, setApiKey] = useState<string>(initial?.apiKey || "");
  const [model, setModel] = useState<string>(initial?.model ?? DEFAULT_MODELS.openrouter);
  const [baseUrl, setBaseUrl] = useState<string>(initial?.baseUrl || "");
  const [freeOnly, setFreeOnly] = useState<boolean>(initial?.freeOnly ?? true);
  const [modelSearch, setModelSearch] = useState("");
  const [models, setModels] = useState<ModelOption[]>([]);
  const [catalogMeta, setCatalogMeta] = useState<{ total: number; free: number; source: string; hint?: string; warning?: string }>({
    total: 0, free: 0, source: "",
  });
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

  const fetchModels = useCallback(
    async (opts: { prov: ProviderId; refresh?: boolean; free?: boolean; key?: string; url?: string }) => {
      setModelsLoading(true);
      try {
        const r = await fetch(`${API_BASE}/api/ai/models`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            provider: opts.prov,
            refresh: Boolean(opts.refresh),
            free_only: Boolean(opts.free),
            api_key: opts.key?.trim() || undefined,
            base_url: opts.prov === "custom" ? opts.url?.trim() || undefined : undefined,
          }),
        });
        const d = await r.json();
        const list: ModelOption[] = d.models || [];
        setModels(list);
        setCatalogMeta({
          total: d.total_count ?? list.length,
          free: d.free_count ?? 0,
          source: d.source || "",
          hint: d.hint,
          warning: d.warning,
        });
        if (d.default_model) {
          setModel((cur) => (cur.trim() ? cur : d.default_model));
        }
      } catch {
        setCatalogMeta((m) => ({ ...m, warning: "Could not load live model catalog — you can still type any model ID directly." }));
      } finally {
        setModelsLoading(false);
      }
    },
    [],
  );

  // Initial catalog fetch on mount / provider or freeOnly toggle
  useEffect(() => {
    let active = true;
    const ctrl = new AbortController();
    fetch(`${API_BASE}/api/ai/models`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        provider,
        refresh: false,
        free_only: provider === "openrouter" ? freeOnly : false,
        api_key: enabledByok && apiKey.trim() && provider !== "openrouter" ? apiKey.trim() : undefined,
        base_url: provider === "custom" ? baseUrl.trim() || undefined : undefined,
      }),
      signal: ctrl.signal,
    })
      .then((r) => r.json())
      .then((d) => {
        if (!active) return;
        const list: ModelOption[] = d.models || [];
        setModels(list);
        setCatalogMeta({
          total: d.total_count ?? list.length,
          free: d.free_count ?? 0,
          source: d.source || "",
          hint: d.hint,
          warning: d.warning,
        });
      })
      .catch(() => {});
    return () => { active = false; ctrl.abort(); };
  }, [provider, freeOnly, enabledByok, apiKey, baseUrl]);

  const persistSettings = (next: {
    enabledByok: boolean;
    provider: ProviderId;
    apiKey: string;
    model: string;
    baseUrl: string;
    freeOnly: boolean;
  }) => {
    setEnabledByok(next.enabledByok);
    setProvider(next.provider);
    setApiKey(next.apiKey);
    setModel(next.model);
    setBaseUrl(next.baseUrl);
    setFreeOnly(next.freeOnly);
    try { localStorage.setItem(AI_SETTINGS_KEY, JSON.stringify(next)); } catch {}
  };

  const persistMessages = (next: AiMessage[]) => {
    setMessages(next);
    onHistoryChange?.(next);
    try { localStorage.setItem(AI_HISTORY_KEY, JSON.stringify(next.slice(-30))); } catch {}
  };

  const filteredModels = useMemo(() => {
    const q = modelSearch.trim().toLowerCase();
    if (!q) return models;
    return models.filter((m) => m.id.toLowerCase().includes(q) || m.label.toLowerCase().includes(q));
  }, [models, modelSearch]);

  const testConnection = async () => {
    setTestState({ busy: true });
    setErr(null);
    try {
      const r = await fetch(`${API_BASE}/api/ai/test`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          provider,
          api_key: enabledByok ? apiKey.trim() : "",
          model: model.trim() || undefined,
          base_url: provider === "custom" ? baseUrl.trim() || undefined : undefined,
        }),
      });
      const d = await r.json();
      if (d.ok) {
        setTestState({ ok: true, msg: `${d.message}${d.key_hint ? ` (${d.key_hint})` : ""}`, latency: d.latency_ms });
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
    if (!q || asking) return;
    setAsking(true);
    setErr(null);
    try {
      const r = await fetch(`${API_BASE}/api/ai/interpret`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          birth,
          question: q,
          provider,
          api_key: enabledByok && apiKey.trim() ? apiKey.trim() : undefined,
          model: model.trim() || undefined,
          base_url: provider === "custom" ? baseUrl.trim() || undefined : undefined,
          reading_depth: readingDepth,
          history: messages.slice(-6).map((m) => ({ role: m.role, content: m.content })),
        }),
      });
      if (!r.ok) {
        const d = await r.json().catch(() => ({}));
        throw new Error(d.detail || `Request failed (${r.status})`);
      }
      const d = await r.json();
      const userMsg: AiMessage = { role: "user", content: q, timestamp: new Date().toISOString() };
      const assistantMsg: AiMessage = {
        role: "assistant",
        content: d.answer,
        mode: d.mode,
        model: d.model,
        verification: d.verification,
        usage: d.usage,
        timestamp: new Date().toISOString(),
      };
      // Append user + assistant atomically so failed requests never leave orphan duplicate "You" bubbles!
      persistMessages([...messages, userMsg, assistantMsg]);
      setQuestion("");
    } catch (e: any) {
      setErr(e.message || "Assistant request failed.");
    } finally {
      setAsking(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Guided Instant Q&A Chips (100% Offline Deterministic) */}
      <div className="card">
        <div className="card-header" style={{ flexWrap: "wrap", gap: 8 }}>
          <div>
            <h1 className="card-title" style={{ fontSize: "1.34rem" }}>
              <Sparkles size={18} style={{ color: "var(--gold)" }} aria-hidden="true" /> Ask Your Chart — AI &amp; Guided Q&amp;A
            </h1>
            <p className="card-subtitle">Instant offline synthesis from D1, D2, D9, D10, Shadbala, SAV, Dashas &amp; live transits — zero API key required</p>
          </div>
          <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
            <span className="badge badge-emerald"><CheckCircle2 size={12} aria-hidden="true" /> 100% Rule-Cited</span>
            {onExportPdf && (
              <button type="button" className="btn btn-sm" onClick={() => onExportPdf(messages.length > 0 ? "ai_conversation" : "readings")}>
                <FileText size={13} aria-hidden="true" /> Section PDF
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
          <div className="stat-tile" style={{ borderColor: "var(--gold)", padding: 16 }}>
            <div className="stat-label" style={{ color: "var(--gold)" }}>{guidedAnswer.question}</div>
            <div style={{ fontFamily: "'Fraunces', Georgia, serif", fontSize: "1.06rem", fontWeight: 700, color: "var(--primary)", margin: "4px 0 6px" }}>
              {guidedAnswer.headline}
            </div>
            <div style={{ fontSize: "0.92rem", lineHeight: 1.62 }}>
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

      {/* Generic Multi-Provider Grounded AI Assistant */}
      <div className="card">
        <div className="card-header" style={{ flexWrap: "wrap", gap: 8 }}>
          <div>
            <h2 className="card-title"><BookOpen size={17} aria-hidden="true" /> Grounded AI Assistant — Any Provider &amp; Model</h2>
            <p className="card-subtitle">
              Defaults to <strong>OpenRouter Free Router</strong> (<code>openrouter/free</code>) or pick/type any model from OpenRouter, Gemini, OpenAI, or any OpenAI-compatible API.
            </p>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button type="button" className="btn btn-sm" onClick={() => setShowKeySettings((v) => !v)} aria-expanded={showKeySettings}>
              <Settings size={13} aria-hidden="true" /> AI Settings {enabledByok && apiKey ? `(${maskHint(apiKey)})` : ""}
            </button>
            {messages.length > 0 && (
              <button type="button" className="btn btn-sm" onClick={() => persistMessages([])}>
                <Trash2 size={13} aria-hidden="true" /> Clear Chat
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
              padding: 15,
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
                  onChange={(e) => persistSettings({ enabledByok: e.target.checked, provider, apiKey, model, baseUrl, freeOnly })}
                />
                Enable custom API key (BYOK — stored only on this device)
              </label>
              <span style={{ fontSize: "0.75rem", color: "var(--text-faint)" }}>
                Leave blank for deterministic 7-part offline synthesis.
              </span>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))", gap: 11 }}>
              <div className="field">
                <label htmlFor="ai-provider-select">Provider</label>
                <select
                  id="ai-provider-select"
                  className="select"
                  value={provider}
                  onChange={(e) => {
                    const p = e.target.value as ProviderId;
                    persistSettings({
                      enabledByok,
                      provider: p,
                      apiKey,
                      model: DEFAULT_MODELS[p],
                      baseUrl,
                      freeOnly: p === "openrouter" ? true : false,
                    });
                    setModelSearch("");
                    setTestState(null);
                  }}
                >
                  <option value="openrouter">OpenRouter (Free Router + 400+ live models)</option>
                  <option value="gemini">Google Gemini Direct (Live key catalog)</option>
                  <option value="openai">OpenAI Direct (Live key catalog)</option>
                  <option value="custom">Custom OpenAI-Compatible (Groq / DeepSeek / Ollama / any)</option>
                </select>
              </div>

              <div className="field">
                <label htmlFor="ai-key-input">API Key ({provider === "custom" ? "optional for local" : provider})</label>
                <div style={{ position: "relative" }}>
                  <input
                    id="ai-key-input"
                    className="input"
                    type="password"
                    autoComplete="off"
                    disabled={!enabledByok}
                    style={{ width: "100%", paddingLeft: 32 }}
                    value={apiKey}
                    onChange={(e) => persistSettings({ enabledByok, provider, apiKey: e.target.value, model, baseUrl, freeOnly })}
                    placeholder={provider === "openrouter" ? "sk-or-v1-…" : provider === "custom" ? "Bearer key (if required)" : "Paste API key"}
                  />
                  <KeyRound size={14} style={{ position: "absolute", left: 10, top: "50%", transform: "translateY(-50%)", color: "var(--text-faint)" }} aria-hidden="true" />
                </div>
              </div>

              {provider === "custom" && (
                <div className="field">
                  <label htmlFor="ai-baseurl-input">Base URL (OpenAI-compatible)</label>
                  <input
                    id="ai-baseurl-input"
                    className="input num"
                    value={baseUrl}
                    onChange={(e) => persistSettings({ enabledByok, provider, apiKey, model, baseUrl: e.target.value, freeOnly })}
                    placeholder="https://api.groq.com/openai/v1"
                  />
                </div>
              )}
            </div>

            {/* Generic Model Picker: Live Catalog + Free Filter + Search + Free-form Any Model ID */}
            <div style={{ display: "flex", flexDirection: "column", gap: 8, paddingTop: 6, borderTop: "1px solid var(--glass-border-outer)" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                <span style={{ fontSize: "0.78rem", fontWeight: 700, color: "var(--primary)" }}>
                  Model Selection{" "}
                  <span className="num" style={{ fontWeight: 500, color: "var(--text-faint)" }}>
                    {catalogMeta.total > 0 && provider === "openrouter"
                      ? `(${catalogMeta.free} free · ${catalogMeta.total} live)`
                      : catalogMeta.total > 0
                        ? `(${catalogMeta.total} loaded)`
                        : ""}
                  </span>
                </span>
                <div style={{ display: "flex", gap: 6, alignItems: "center", flexWrap: "wrap" }}>
                  {provider === "openrouter" && (
                    <button
                      type="button"
                      aria-pressed={freeOnly}
                      className={`btn btn-sm ${freeOnly ? "btn-primary" : ""}`}
                      onClick={() => persistSettings({ enabledByok, provider, apiKey, model, baseUrl, freeOnly: !freeOnly })}
                    >
                      {freeOnly ? "Free models only ✓" : "Show free only"}
                    </button>
                  )}
                  <button
                    type="button"
                    className="btn btn-sm"
                    disabled={modelsLoading}
                    onClick={() => fetchModels({ prov: provider, refresh: true, free: freeOnly, key: enabledByok ? apiKey : "", url: baseUrl })}
                  >
                    <RefreshCw size={12} style={modelsLoading ? { animation: "spin 0.8s linear infinite" } : undefined} aria-hidden="true" />
                    Fetch live models
                  </button>
                </div>
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))", gap: 10 }}>
                <div className="field">
                  <label htmlFor="ai-custom-model-input">Active Model ID (type ANY model)</label>
                  <input
                    id="ai-custom-model-input"
                    className="input num"
                    value={model}
                    onChange={(e) => {
                      persistSettings({ enabledByok, provider, apiKey, model: e.target.value, baseUrl, freeOnly });
                      setTestState(null);
                    }}
                    placeholder={provider === "openrouter" ? "openrouter/free or any vendor/model:free" : "Enter any exact model ID"}
                  />
                </div>

                {models.length > 0 && (
                  <div className="field">
                    <label htmlFor="ai-model-select">Or pick from live catalog ({filteredModels.length})</label>
                    <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
                      {models.length > 15 && (
                        <div style={{ position: "relative" }}>
                          <Search size={12} style={{ position: "absolute", left: 10, top: "50%", transform: "translateY(-50%)", color: "var(--text-faint)" }} aria-hidden="true" />
                          <input
                            className="input"
                            style={{ width: "100%", paddingLeft: 28, paddingTop: 5, paddingBottom: 5, fontSize: "0.8rem" }}
                            value={modelSearch}
                            onChange={(e) => setModelSearch(e.target.value)}
                            placeholder="Filter models (e.g., gemma, llama, free, flash)…"
                            aria-label="Filter model catalog"
                          />
                        </div>
                      )}
                      <select
                        id="ai-model-select"
                        className="select"
                        value={models.some((m) => m.id === model) ? model : ""}
                        onChange={(e) => {
                          if (!e.target.value) return;
                          persistSettings({ enabledByok, provider, apiKey, model: e.target.value, baseUrl, freeOnly });
                          setTestState(null);
                        }}
                      >
                        <option value="">Choose a model (or type custom ID on left)…</option>
                        {filteredModels.map((m) => (
                          <option key={m.id} value={m.id}>
                            {m.label}{m.pricing_label ? ` — ${m.pricing_label}` : ""}
                          </option>
                        ))}
                      </select>
                    </div>
                  </div>
                )}
              </div>

              {catalogMeta.warning && (
                <div style={{ fontSize: "0.78rem", color: "var(--gold)" }}>{catalogMeta.warning}</div>
              )}
              {catalogMeta.hint && !catalogMeta.warning && (
                <div style={{ fontSize: "0.76rem", color: "var(--text-faint)" }}>{catalogMeta.hint}</div>
              )}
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
                  onClick={() => { persistSettings({ enabledByok, provider, apiKey: "", model, baseUrl, freeOnly }); setTestState(null); }}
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
            {asking ? <Loader2 size={14} style={{ animation: "spin 0.8s linear infinite" }} /> : <Send size={14} />}
            {asking ? "Analyzing…" : "Ask"}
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
