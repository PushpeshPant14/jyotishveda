import { Suspense, lazy, useCallback, useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { AnimatePresence, MotionConfig, motion } from "framer-motion";
import {
  Activity,
  BookOpen,
  Calendar,
  ChevronDown,
  ChevronRight,
  Compass,
  Download,
  Flower2,
  Grid,
  Heart,
  Layers,
  Menu,
  Moon,
  Orbit,
  PanelLeftClose,
  PanelLeftOpen,
  Printer,
  Radio,
  Search,
  Share2,
  ShieldCheck,
  Sparkles,
  Star,
  Sun,
  Trash2,
  Upload,
  X,
} from "lucide-react";
import { AuditDrawer } from "./components/AuditDrawer";
import { BirthFormBar } from "./components/BirthFormBar";
import { CommandPalette } from "./components/CommandPalette";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { OverviewTab } from "./components/OverviewTab";
import { PlanetInspectorDrawer } from "./components/PlanetInspectorDrawer";
import { PortalMenu } from "./components/PortalMenu";
import { type ToastMsg, ToastStack } from "./components/ToastStack";

// Lazy-load heavy secondary views & modals to keep initial load fast
const CosmicIdentityModal = lazy(() => import("./components/CosmicIdentityModal").then((m) => ({ default: m.CosmicIdentityModal })));
const DashasTab = lazy(() => import("./components/DashasTab").then((m) => ({ default: m.DashasTab })));
const JaiminiTab = lazy(() => import("./components/JaiminiKpTab").then((m) => ({ default: m.JaiminiTab })));
const KpTab = lazy(() => import("./components/JaiminiKpTab").then((m) => ({ default: m.KpTab })));
const PanchangaTab = lazy(() => import("./components/PanchangaTab").then((m) => ({ default: m.PanchangaTab })));
const PlaybookTab = lazy(() => import("./components/PlaybookTab").then((m) => ({ default: m.PlaybookTab })));
const ReadingsAiTab = lazy(() => import("./components/ReadingsAiTab").then((m) => ({ default: m.ReadingsAiTab })));
const StrengthTab = lazy(() => import("./components/StrengthTab").then((m) => ({ default: m.StrengthTab })));
const SynastryTab = lazy(() => import("./components/SynastryTab").then((m) => ({ default: m.SynastryTab })));
const TodayTransitsTab = lazy(() => import("./components/TodayTransitsTab").then((m) => ({ default: m.TodayTransitsTab })));
const ToolsTab = lazy(() => import("./components/ToolsTab").then((m) => ({ default: m.ToolsTab })));
const TraditionsTab = lazy(() => import("./components/TraditionsTab").then((m) => ({ default: m.TraditionsTab })));
const VargasTab = lazy(() => import("./components/VargasTab").then((m) => ({ default: m.VargasTab })));
const YearAheadTab = lazy(() => import("./components/YearAheadTab").then((m) => ({ default: m.YearAheadTab })));
const YogasTab = lazy(() => import("./components/YogasTab").then((m) => ({ default: m.YogasTab })));
import { API_BASE, type BirthInput, type ChartStyle, type ReadingDepth, type SavedProfile } from "./types";
import { getTodayIso } from "./utils/dasha";

const TODAY_ISO = getTodayIso();

const DEFAULT_BIRTH: BirthInput = {
  name: "Demo Chart (New Delhi)",
  year: 1990,
  month: 5,
  day: 15,
  hour: 10,
  minute: 30,
  second: 0,
  lat: 28.6139,
  lon: 77.209,
  tz_name: "Asia/Kolkata",
  location_label: "New Delhi, Delhi, India",
  birth_time_known: true,
  ayanamsa: "lahiri",
  node_mode: "mean",
  house_system: "whole_sign",
  hora_mode: "parashari",
  dasha_year_days: 365.2425,
  include_node_aspects: true,
  dst_fold: 0,
  ref_date_iso: TODAY_ISO,
};

const CORE_TABS = [
  { id: "overview", label: "Overview", short: "Overview", desc: "Chart synthesis, Orrery & life scorecards", icon: Compass },
  { id: "today", label: "Today & Transits", short: "Today", desc: "Daily score, Muhurta windows & slow transits", icon: Sun },
  { id: "playbook", label: "Remedies & Playbook", short: "Playbook", desc: "Personalized Upayas, wealth & career blueprint", icon: Flower2 },
  { id: "dashas", label: "Orrery & Dashas", short: "Dashas", desc: "Interactive Vimshottari wheel & life timeline", icon: Orbit },
  { id: "readings", label: "Insights & AI", short: "Ask Chart", desc: "Grounded deterministic Q&A & optional BYOK AI", icon: BookOpen },
] as const;

const ADV_TABS = [
  { id: "matching", label: "Match & Synastry", desc: "Ashtakoota, Manglik & dual-ring overlay", icon: Heart },
  { id: "yearahead", label: "Year Ahead", desc: "Tajika Solar Return & 12-month Mudda Dasha", icon: Calendar },
  { id: "panchanga", label: "Panchanga & Muhurta", desc: "Five limbs, Choghadiya & planetary Horas", icon: Sun },
  { id: "vargas", label: "Vargas (D1–D60)", desc: "All 16 Shodashvarga charts & Vimshopaka", icon: Grid },
  { id: "strength", label: "Shadbala & SAV", desc: "6-fold strength & Ashtakavarga (337/337)", icon: Activity },
  { id: "jaimini", label: "Jaimini Sutras", desc: "Chara Karakas, Arudha Padas & Argala", icon: Star },
  { id: "kp", label: "KP System", desc: "Placidus cusps & 249-sub stellar lords", icon: Orbit },
  { id: "yogas", label: "Yogas & Doshas", desc: "Classical combinations & Bhanga checks", icon: Sparkles },
  { id: "traditions", label: "Nadi · Tajika · Lal Kitab", desc: "Bhrigu chains, Sahams & Pakka Ghar", icon: Layers },
  { id: "gochara", label: "Prashna & Gochara", desc: "Horary chart, Vedha & multi-day Muhurta", icon: Radio },
] as const;

type TabId = (typeof CORE_TABS)[number]["id"] | (typeof ADV_TABS)[number]["id"];
type TextScale = "comfortable" | "large";
const STORAGE_KEY = "jyotishveda_profiles_v1";
const TEXT_SCALE_KEY = "jyotishveda_text_scale";

const DEPTH_OPTIONS: readonly { id: ReadingDepth; label: string; short: string }[] = [
  { id: "plain", label: "Plain English", short: "Plain" },
  { id: "balanced", label: "Balanced", short: "Bal" },
  { id: "scholar", label: "Jyotish Scholar", short: "Scholar" },
];

export function App() {
  const [birth, setBirth] = useState<BirthInput>(DEFAULT_BIRTH);
  const [chart, setChart] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<TabId>("overview");
  const [chartStyle, setChartStyle] = useState<ChartStyle>("north");
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const [readingDepth, setReadingDepth] = useState<ReadingDepth>("balanced");
  const [textScale, setTextScale] = useState<TextScale>(() => {
    try {
      return localStorage.getItem(TEXT_SCALE_KEY) === "large" ? "large" : "comfortable";
    } catch {
      return "comfortable";
    }
  });
  const [highlightedPlanet, setHighlightedPlanet] = useState<string | null>(null);
  const [inspectedPlanet, setInspectedPlanet] = useState<string | null>(null);
  const [toasts, setToasts] = useState<ToastMsg[]>([]);
  const [orreryDate, setOrreryDate] = useState(() => getTodayIso());
  const [auditOpen, setAuditOpen] = useState(false);
  const [railCollapsed, setRailCollapsed] = useState(false);
  const [systemsOpen, setSystemsOpen] = useState(true);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [cmdOpen, setCmdOpen] = useState(false);
  const [cardOpen, setCardOpen] = useState(false);
  const savedBtnRef = useRef<HTMLButtonElement>(null);
  const importRef = useRef<HTMLInputElement>(null);

  const pushToast = useCallback((text: string, tone: ToastMsg["tone"] = "ok") => {
    setToasts((prev) => [...prev.slice(-2), { id: Date.now() + Math.random(), text, tone }]);
  }, []);

  // Single passive pointermove listener for Liquid Glass card sheen (zero React re-renders)
  useEffect(() => {
    const onMove = (e: PointerEvent) => {
      const card = (e.target as HTMLElement | null)?.closest?.(".card") as HTMLElement | null;
      if (!card) return;
      const r = card.getBoundingClientRect();
      card.style.setProperty("--mx", `${((e.clientX - r.left) / Math.max(1, r.width)) * 100}%`);
      card.style.setProperty("--my", `${((e.clientY - r.top) / Math.max(1, r.height)) * 100}%`);
    };
    window.addEventListener("pointermove", onMove, { passive: true });
    return () => window.removeEventListener("pointermove", onMove);
  }, []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCmdOpen((v) => !v);
      } else if (e.key === "Escape" && mobileNavOpen) {
        setMobileNavOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [mobileNavOpen]);

  const [ayanamsaOpts, setAyanamsaOpts] = useState<{ id: string; label: string; note: string }[]>([
    { id: "lahiri", label: "Lahiri (Chitrapaksha)", note: "Indian standard" },
  ]);
  const [houseOpts, setHouseOpts] = useState<{ id: string; label: string; note: string }[]>([
    { id: "whole_sign", label: "Whole Sign (Rashi-Bhava)", note: "BPHS default" },
  ]);
  const [savedProfiles, setSavedProfiles] = useState<SavedProfile[]>(() => {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : [];
    } catch {
      return [];
    }
  });
  const [showProfiles, setShowProfiles] = useState(false);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#060912" : "#f5f0e7");
  }, [theme]);

  useEffect(() => {
    document.documentElement.setAttribute("data-text-scale", textScale);
    try { localStorage.setItem(TEXT_SCALE_KEY, textScale); } catch {}
  }, [textScale]);

  const calculate = useCallback(async (input: BirthInput) => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/api/chart`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(input),
      });
      if (!res.ok) {
        const d = await res.json().catch(() => ({}));
        throw new Error(d.detail || `Server error (${res.status})`);
      }
      setChart(await res.json());
    } catch (e: any) {
      setError(
        e.message?.includes("fetch")
          ? `Cannot reach JyotishVeda backend on ${API_BASE}. Run start.ps1 or start uvicorn in backend/.`
          : e.message,
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const ctrl = new AbortController();
    fetch(`${API_BASE}/api/health`, { signal: ctrl.signal })
      .then((r) => r.json())
      .then((d) => {
        if (d.ayanamsa_options) setAyanamsaOpts(d.ayanamsa_options);
        if (d.house_system_options) setHouseOpts(d.house_system_options);
      })
      .catch(() => {});
    fetch(`${API_BASE}/api/chart`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(DEFAULT_BIRTH),
      signal: ctrl.signal,
    })
      .then(async (res) => {
        if (!res.ok) {
          const d = await res.json().catch(() => ({}));
          throw new Error(d.detail || `Server error (${res.status})`);
        }
        return res.json();
      })
      .then((data) => setChart(data))
      .catch((e: any) => {
        if (e?.name === "AbortError") return;
        setError(
          e.message?.includes("fetch")
            ? `Cannot reach JyotishVeda backend on ${API_BASE}. Run start.ps1 or start uvicorn in backend/.`
            : e.message,
        );
      });
    return () => ctrl.abort();
  }, []);

  const saveProfile = (b: BirthInput) => {
    const entry: SavedProfile = { id: `${Date.now()}`, birth: b, savedAt: new Date().toISOString() };
    const next = [entry, ...savedProfiles].slice(0, 50);
    setSavedProfiles(next);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    pushToast(`Saved “${b.name}” locally`, "ok");
  };

  const deleteProfile = (id: string) => {
    const next = savedProfiles.filter((p) => p.id !== id);
    setSavedProfiles(next);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    pushToast("Removed saved profile", "info");
  };

  const exportProfiles = () => {
    const blob = new Blob([JSON.stringify(savedProfiles, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "jyotishveda-profiles.json";
    a.click();
    URL.revokeObjectURL(url);
    pushToast(`Exported ${savedProfiles.length} chart(s) as JSON`, "ok");
  };

  const importProfiles = (file?: File) => {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result));
        if (!Array.isArray(parsed)) throw new Error("Invalid file format");
        const valid = parsed.filter((x: any) => x?.birth?.year && x?.birth?.lat != null);
        const merged = [...valid, ...savedProfiles].slice(0, 50);
        setSavedProfiles(merged);
        localStorage.setItem(STORAGE_KEY, JSON.stringify(merged));
        pushToast(`Imported ${valid.length} profile(s)`, "ok");
      } catch {
        pushToast("Could not parse profile JSON file", "warn");
      }
    };
    reader.readAsText(file);
  };

  const selectTab = (id: TabId) => {
    setTab(id);
    setMobileNavOpen(false);
  };

  const allChecksPassed = chart?.audit?.checks?.every((c: any) => c.passed);

  const renderRailContent = (isMobile = false) => {
    const collapsed = !isMobile && railCollapsed;
    const pillId = isMobile ? "mobileActiveRail" : "desktopActiveRail";
    const depthId = isMobile ? "mobileDepthPill" : "desktopDepthPill";
    const scaleId = isMobile ? "mobileScalePill" : "desktopScalePill";

    return (
      <div className="rail-surface">
        {/* Brand */}
        <div className="rail-brand" style={{ justifyContent: isMobile ? "space-between" : undefined }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10, minWidth: 0 }}>
            <div className="brand-crest" aria-hidden="true"><Sun size={17} strokeWidth={2.2} /></div>
            {!collapsed && (
              <div style={{ minWidth: 0 }}>
                <div className="brand-title" translate="no">JyotishVeda</div>
                <div className="brand-sub">DE441 Observatory</div>
              </div>
            )}
          </div>
          {isMobile && (
            <button type="button" className="btn btn-icon" aria-label="Close navigation" onClick={() => setMobileNavOpen(false)}>
              <X size={15} />
            </button>
          )}
        </div>

        {/* Navigation Groups */}
        <nav className="rail-scroll" aria-label={isMobile ? "Mobile Navigation" : "Primary Navigation"}>
          <div className="rail-group">
            {!collapsed && <div className="rail-section-label">Core</div>}
            {CORE_TABS.map(({ id, label, icon: Icon }) => {
              const active = tab === id;
              return (
                <button
                  key={id}
                  type="button"
                  className={`rail-item ${active ? "active" : ""}`}
                  title={collapsed ? label : undefined}
                  aria-label={collapsed ? label : undefined}
                  aria-current={active ? "page" : undefined}
                  onClick={() => selectTab(id)}
                >
                  {active && (
                    <motion.span
                      layoutId={pillId}
                      className="rail-active-bg"
                      transition={{ type: "spring", stiffness: 380, damping: 32 }}
                    />
                  )}
                  <Icon size={15} style={{ flexShrink: 0 }} aria-hidden="true" />
                  {!collapsed && <span>{label}</span>}
                </button>
              );
            })}
          </div>

          <div className="rail-group">
            {!collapsed ? (
              <button
                type="button"
                className="rail-section-label"
                aria-expanded={systemsOpen}
                onClick={() => setSystemsOpen((v) => !v)}
              >
                <span>Classical systems</span>
                {systemsOpen ? <ChevronDown size={13} /> : <ChevronRight size={13} />}
              </button>
            ) : (
              <div style={{ height: 1, background: "var(--glass-border-outer)", margin: "4px 6px" }} />
            )}
            {(collapsed || systemsOpen) && ADV_TABS.map(({ id, label, icon: Icon }) => {
              const active = tab === id;
              return (
                <button
                  key={id}
                  type="button"
                  className={`rail-item ${active ? "active" : ""}`}
                  title={collapsed ? label : undefined}
                  aria-label={collapsed ? label : undefined}
                  aria-current={active ? "page" : undefined}
                  onClick={() => selectTab(id)}
                >
                  {active && (
                    <motion.span
                      layoutId={pillId}
                      className="rail-active-bg"
                      transition={{ type: "spring", stiffness: 380, damping: 32 }}
                    />
                  )}
                  <Icon size={14} style={{ flexShrink: 0 }} aria-hidden="true" />
                  {!collapsed && <span>{label}</span>}
                </button>
              );
            })}
          </div>
        </nav>

        {/* Footer: Reading Depth + Text Size + Collapse Toggle */}
        <div className="rail-footer">
          {!collapsed && (
            <>
              <div>
                <div className="rail-section-label" style={{ paddingLeft: 4, cursor: "default" }}>Reading depth</div>
                <div className="depth-stack" role="group" aria-label="Reading depth">
                  {DEPTH_OPTIONS.map((opt) => (
                    <button
                      key={opt.id}
                      type="button"
                      className={`depth-stack-btn ${readingDepth === opt.id ? "active" : ""}`}
                      onClick={() => setReadingDepth(opt.id)}
                    >
                      {readingDepth === opt.id && (
                        <motion.span
                          layoutId={depthId}
                          className="depth-stack-bg"
                          transition={{ type: "spring", stiffness: 400, damping: 34 }}
                        />
                      )}
                      {opt.label}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <div className="rail-section-label" style={{ paddingLeft: 4, cursor: "default" }}>Text size</div>
                <div className="seg seg-spring" style={{ width: "100%" }} role="group" aria-label="Text size">
                  {([["comfortable", "Comfortable"], ["large", "Large"]] as const).map(([id, label]) => (
                    <button
                      key={id}
                      type="button"
                      style={{ flex: 1 }}
                      className={textScale === id ? "active" : ""}
                      onClick={() => setTextScale(id)}
                    >
                      {textScale === id && (
                        <motion.span
                          layoutId={scaleId}
                          className="seg-active-bg"
                          transition={{ type: "spring", stiffness: 400, damping: 34 }}
                        />
                      )}
                      {label}
                    </button>
                  ))}
                </div>
              </div>
            </>
          )}

          {!isMobile && (
            <button
              type="button"
              className="btn btn-sm"
              style={{ width: "100%", justifyContent: collapsed ? "center" : "space-between", padding: collapsed ? "6px 0" : "5px 10px" }}
              onClick={() => setRailCollapsed((v) => !v)}
              aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
              title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            >
              {!collapsed && <span>Compact rail</span>}
              {collapsed ? <PanelLeftOpen size={14} /> : <PanelLeftClose size={14} />}
            </button>
          )}
        </div>
      </div>
    );
  };

  return (
    <ErrorBoundary>
      <MotionConfig reducedMotion="user">
        <div className={`app-shell ${railCollapsed ? "rail-collapsed" : ""}`}>
          <a href="#main-content" className="skip-link">Skip to main content</a>

          {/* Ambient Celestial Aurora Background */}
          <div className="aurora-canvas" aria-hidden="true">
            <div className="aurora-orb aurora-orb-1" />
            <div className="aurora-orb aurora-orb-2" />
            <div className="aurora-orb aurora-orb-3" />
          </div>

          {/* Desktop Collapsible Liquid Glass Left Rail */}
          <aside className="sidebar-rail no-print" aria-label="Observatory Sidebar">
            {renderRailContent(false)}
          </aside>

          {/* Right Workspace Column */}
          <div className="workspace-col">
            {/* Slim Contextual Top Bar */}
            <header className="topbar no-print">
              <div className="topbar-inner">
                <div className="topbar-left">
                  <button
                    type="button"
                    className="btn btn-icon mobile-menu-btn"
                    aria-label="Open navigation menu"
                    onClick={() => setMobileNavOpen(true)}
                  >
                    <Menu size={16} />
                  </button>

                  <div className="mobile-brand">
                    <div className="brand-crest" style={{ width: 28, height: 28, borderRadius: 9 }} aria-hidden="true">
                      <Sun size={14} strokeWidth={2.2} />
                    </div>
                  </div>

                  {/* Merged Compact Active-Chart Pill (Replaces full-width 2nd bar!) */}
                  <BirthFormBar
                    birth={birth}
                    onChange={setBirth}
                    onCalculate={(override) => calculate(override || birth)}
                    onSaveProfile={saveProfile}
                    loading={loading}
                    ayanamsaOptions={ayanamsaOpts}
                    houseOptions={houseOpts}
                  />
                </div>

                <div className="toolbar-group topbar-toolbar">
                  {/* Show compact Reading Depth switch in header only when rail is collapsed */}
                  {railCollapsed && (
                    <div className="seg seg-spring" title="Adjust explanation depth">
                      {DEPTH_OPTIONS.map((opt) => (
                        <button key={opt.id} type="button" className={readingDepth === opt.id ? "active" : ""} onClick={() => setReadingDepth(opt.id)}>
                          {readingDepth === opt.id && (
                            <motion.span
                              layoutId="headerDepthPill"
                              className="seg-active-bg"
                              transition={{ type: "spring", stiffness: 400, damping: 34 }}
                            />
                          )}
                          {opt.short}
                        </button>
                      ))}
                    </div>
                  )}

                  {/* Prominent Calculation Verification Pill */}
                  {chart && (
                    <button
                      type="button"
                      className="verify-pill"
                      onClick={() => setAuditOpen(true)}
                      title={`Open Calculation Audit — ${chart.meta.ayanamsa} ${chart.audit?.ayanamsa_dms || ""} · Topocentric DE441`}
                    >
                      <ShieldCheck size={13} aria-hidden="true" />
                      {allChecksPassed ? "Verified" : "Audit"}
                      {chart.ashtakavarga && ` · SAV ${chart.ashtakavarga.sav_total}`}
                    </button>
                  )}

                  {/* Chart Style Switch */}
                  <div className="seg seg-spring" title="Traditional Chart Style" role="group" aria-label="Chart style">
                    {([["north", "North"], ["south", "South"], ["east", "East"]] as const).map(([id, lbl]) => (
                      <button key={id} type="button" className={chartStyle === id ? "active" : ""} onClick={() => setChartStyle(id)}>
                        {chartStyle === id && (
                          <motion.span
                            layoutId="chartStylePill"
                            className="seg-active-bg"
                            transition={{ type: "spring", stiffness: 400, damping: 34 }}
                          />
                        )}
                        {lbl}
                      </button>
                    ))}
                  </div>

                  {/* Saved Charts (portaled above all glass cards) */}
                  <button ref={savedBtnRef} type="button" className="btn btn-sm" onClick={() => setShowProfiles((v) => !v)}>
                    Saved ({savedProfiles.length})
                  </button>
                  <PortalMenu
                    open={showProfiles}
                    anchorRef={savedBtnRef}
                    onClose={() => setShowProfiles(false)}
                    align="right"
                    minWidth={264}
                  >
                    {savedProfiles.length === 0 ? (
                      <div style={{ padding: 10, fontSize: "0.77rem", color: "var(--text-muted)" }}>
                        Click “Save” in Birth Details to store charts locally.
                      </div>
                    ) : (
                      savedProfiles.map((p) => (
                        <div key={p.id} className="dropdown-item" style={{ justifyContent: "space-between" }}>
                          <button
                            type="button"
                            style={{ flex: 1, border: "none", background: "transparent", padding: 0, textAlign: "left", color: "inherit", font: "inherit", cursor: "pointer" }}
                            onClick={() => { setBirth(p.birth); calculate(p.birth); setShowProfiles(false); }}
                          >
                            <div>{p.birth.name}</div>
                            <div className="num" style={{ fontSize: "0.75rem", color: "var(--text-faint)", whiteSpace: "nowrap" }}>
                              {p.birth.year}-{String(p.birth.month).padStart(2, "0")}-{String(p.birth.day).padStart(2, "0")}
                            </div>
                          </button>
                          <button type="button" className="btn btn-sm" style={{ padding: 4 }} aria-label={`Delete ${p.birth.name}`} onClick={() => deleteProfile(p.id)}>
                            <Trash2 size={11} />
                          </button>
                        </div>
                      ))
                    )}
                    <div style={{ borderTop: "1px solid var(--glass-border-outer)", marginTop: 6, paddingTop: 6, display: "flex", gap: 6 }}>
                      <button type="button" className="btn btn-sm" style={{ flex: 1 }} onClick={exportProfiles} disabled={savedProfiles.length === 0}>
                        <Download size={12} /> Export
                      </button>
                      <button type="button" className="btn btn-sm" style={{ flex: 1 }} onClick={() => importRef.current?.click()}>
                        <Upload size={12} /> Import
                      </button>
                      <input
                        ref={importRef}
                        type="file"
                        accept="application/json"
                        style={{ display: "none" }}
                        onChange={(e) => { importProfiles(e.target.files?.[0]); e.target.value = ""; }}
                      />
                    </div>
                  </PortalMenu>

                  <button type="button" className="btn btn-icon" onClick={() => setCmdOpen(true)} title="Quick Search (Ctrl+K / ⌘K)" aria-label="Quick search command palette">
                    <Search size={14} />
                  </button>
                  {chart && (
                    <button type="button" className="btn btn-icon" onClick={() => setCardOpen(true)} title="Export Cosmic Identity PNG" aria-label="Export shareable card">
                      <Share2 size={14} />
                    </button>
                  )}
                  <button type="button" className="btn btn-icon" onClick={() => window.print()} title="Print / PDF Report" aria-label="Print report">
                    <Printer size={14} />
                  </button>
                  <button
                    type="button"
                    className="btn btn-icon"
                    onClick={() => setTheme((t) => (t === "light" ? "dark" : "light"))}
                    title={theme === "light" ? "Switch to Cosmic Obsidian" : "Switch to Solar Ivory"}
                    aria-label={theme === "light" ? "Switch to dark theme" : "Switch to light theme"}
                  >
                    {theme === "light" ? <Moon size={14} /> : <Sun size={14} />}
                  </button>
                </div>
              </div>
            </header>

            <main id="main-content" className="main-wrap">
              {/* Print-only Report Header */}
              {chart && (
                <div className="print-only" style={{ borderBottom: "2px solid #333", paddingBottom: 10, marginBottom: 14 }}>
                  <h1 style={{ fontSize: "1.4rem", margin: 0 }}>JyotishVeda — Verified Vedic Horoscope Report</h1>
                  <div>{birth.name} · {chart.meta.input_local} · {chart.meta.location} ({chart.meta.timezone})</div>
                  <div>{chart.audit?.ephemeris_engine} v{chart.audit?.ephemeris_version} · Ayanamsa: {chart.meta.ayanamsa} {chart.audit?.ayanamsa_dms} · Sunrise/Set: {chart.panchanga.sun_times.sunrise?.slice(11, 16)} / {chart.panchanga.sun_times.sunset?.slice(11, 16)}</div>
                </div>
              )}

              {error && (
                <div className="banner banner-warn" role="alert" aria-live="polite">
                  <strong>Connection / Input Error:</strong> {error}
                </div>
              )}

              {/* Active View */}
              {!chart && !error && (
                <div className="card" aria-live="polite" style={{ textAlign: "center", padding: 52 }}>
                  <span className="loading-pulse" />
                  <div style={{ marginTop: 12, color: "var(--text-muted)" }}>
                    Computing DE441 ephemeris, Shodashvarga, Shadbala, Ashtakavarga & insights…
                  </div>
                </div>
              )}

              {chart && (
                <AnimatePresence mode="wait">
                  <motion.div
                    key={tab}
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -5 }}
                    transition={{ type: "spring", stiffness: 360, damping: 34 }}
                  >
                    <Suspense
                      fallback={
                        <div className="card" style={{ textAlign: "center", padding: 36 }}>
                          <span className="loading-pulse" />{" "}
                          <span style={{ marginLeft: 8, color: "var(--text-muted)" }}>Loading module…</span>
                        </div>
                      }
                    >
                      {tab === "overview" && (
                        <OverviewTab
                          chart={chart}
                          birth={birth}
                          chartStyle={chartStyle}
                          readingDepth={readingDepth}
                          highlightedPlanet={highlightedPlanet}
                          onHighlightPlanet={setHighlightedPlanet}
                          onInspectPlanet={setInspectedPlanet}
                          orreryDate={orreryDate}
                          onOrreryDateChange={setOrreryDate}
                          onJumpToDashas={() => selectTab("dashas")}
                          onJumpToPlaybook={() => selectTab("playbook")}
                          onJumpToToday={() => selectTab("today")}
                        />
                      )}
                      {tab === "today" && <TodayTransitsTab birth={birth} initialDate={orreryDate} />}
                      {tab === "playbook" && (
                        <PlaybookTab
                          chart={chart}
                          birth={birth}
                          selectedDate={orreryDate}
                          readingDepth={readingDepth}
                          onJumpToDate={(iso) => { setOrreryDate(iso); selectTab("dashas"); }}
                        />
                      )}
                      {tab === "dashas" && (
                        <DashasTab
                          chart={chart}
                          birth={birth}
                          refDate={orreryDate}
                          onRefDateChange={setOrreryDate}
                          highlightedPlanet={highlightedPlanet}
                          onHighlightPlanet={setHighlightedPlanet}
                          onInspectPlanet={setInspectedPlanet}
                        />
                      )}
                      {tab === "panchanga" && <PanchangaTab chart={chart} birth={birth} />}
                      {tab === "vargas" && <VargasTab chart={chart} chartStyle={chartStyle} />}
                      {tab === "strength" && (
                        <StrengthTab
                          chart={chart}
                          highlightedPlanet={highlightedPlanet}
                          onHighlightPlanet={setHighlightedPlanet}
                          onInspectPlanet={setInspectedPlanet}
                        />
                      )}
                      {tab === "jaimini" && <JaiminiTab chart={chart} chartStyle={chartStyle} />}
                      {tab === "kp" && <KpTab chart={chart} />}
                      {tab === "yogas" && <YogasTab chart={chart} />}
                      {tab === "traditions" && <TraditionsTab chart={chart} birth={birth} chartStyle={chartStyle} />}
                      {tab === "gochara" && <ToolsTab mode="gochara_prashna" chart={chart} birth={birth} chartStyle={chartStyle} savedProfiles={savedProfiles} />}
                      {tab === "matching" && <SynastryTab birth={birth} savedProfiles={savedProfiles} />}
                      {tab === "yearahead" && <YearAheadTab chart={chart} birth={birth} chartStyle={chartStyle} />}
                      {tab === "readings" && <ReadingsAiTab chart={chart} birth={birth} readingDepth={readingDepth} />}
                    </Suspense>
                  </motion.div>
                </AnimatePresence>
              )}
            </main>

            <footer className="disclaimer-footer">
              <strong>JyotishVeda</strong> computes positions deterministically via Swiss Ephemeris 3 (DE441 built-in via `pyswisseph3`, Astrodienst AG; AGPL-3.0).
              Astrology is a traditional cultural and reflective practice — not medical, legal, financial, or psychological advice.
            </footer>
          </div>

          {/* Mobile Slide-out Glass Navigation Drawer (Portaled above everything) */}
          {createPortal(
            <AnimatePresence>
              {mobileNavOpen && (
                <div className="no-print" style={{ position: "fixed", inset: 0, zIndex: 2240 }}>
                  <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: 0.18 }}
                    className="drawer-backdrop"
                    style={{ zIndex: 2240 }}
                    onClick={() => setMobileNavOpen(false)}
                  />
                  <motion.aside
                    initial={{ x: -36, opacity: 0 }}
                    animate={{ x: 0, opacity: 1 }}
                    exit={{ x: -36, opacity: 0 }}
                    transition={{ type: "spring", stiffness: 360, damping: 32 }}
                    className="drawer-panel drawer-panel-left"
                    style={{ zIndex: 2250, padding: 8, background: "transparent", border: "none", boxShadow: "none", backdropFilter: "none", WebkitBackdropFilter: "none" }}
                    role="dialog"
                    aria-modal="true"
                    aria-label="Navigation Menu"
                  >
                    {renderRailContent(true)}
                  </motion.aside>
                </div>
              )}
            </AnimatePresence>,
            document.body,
          )}

          <AuditDrawer open={auditOpen} onClose={() => setAuditOpen(false)} chart={chart} onCopySuccess={() => pushToast("Verification audit copied", "ok")} />
          <PlanetInspectorDrawer
            planet={inspectedPlanet}
            onClose={() => setInspectedPlanet(null)}
            chart={chart}
            readingDepth={readingDepth}
            onOpenPlaybook={() => selectTab("playbook")}
            onOpenVargas={() => selectTab("vargas")}
          />
          <ToastStack toasts={toasts} onDismiss={(id) => setToasts((p) => p.filter((x) => x.id !== id))} />
          {cardOpen && (
            <Suspense fallback={null}>
              <CosmicIdentityModal open={cardOpen} onClose={() => setCardOpen(false)} chart={chart} selectedDate={orreryDate} theme={theme} />
            </Suspense>
          )}
          <CommandPalette
            open={cmdOpen}
            onClose={() => setCmdOpen(false)}
            chart={chart}
            savedProfiles={savedProfiles}
            onNavigateTab={(t) => selectTab(t)}
            onLoadProfile={(p) => { setBirth(p.birth); calculate(p.birth); }}
            onJumpDate={(iso) => setOrreryDate(iso)}
          />
        </div>
      </MotionConfig>
    </ErrorBoundary>
  );
}

export default App;
