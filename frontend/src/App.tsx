import { Suspense, lazy, useCallback, useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { AnimatePresence, MotionConfig, motion } from "framer-motion";
import {
  Activity,
  BookMarked,
  CalendarClock,
  CalendarDays,
  ChevronDown,
  ChevronRight,
  Compass,
  Crosshair,
  Download,
  FileText,
  Flower2,
  Grid3x3,
  Heart,
  Layers,
  LayoutGrid,
  Menu,
  MessageSquareQuote,
  Moon,
  Orbit,
  PanelLeftClose,
  PanelLeftOpen,
  Radio,
  Search,
  Share2,
  ShieldCheck,
  Sparkles,
  Star,
  Sun,
  Sunrise,
  Table2,
  Trash2,
  Upload,
  Users,
  X,
} from "lucide-react";
import { AuditDrawer } from "./components/AuditDrawer";
import { BirthFormBar } from "./components/BirthFormBar";
import { CommandPalette } from "./components/CommandPalette";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { ExportPdfModal } from "./components/ExportPdfModal";
import { ModuleExportBar } from "./components/ModuleExportBar";
import { OverviewTab } from "./components/OverviewTab";
import { PlanetInspectorDrawer } from "./components/PlanetInspectorDrawer";
import { PortalMenu } from "./components/PortalMenu";
import type { AiMessage } from "./components/ReadingsAiTab";
import { type ToastMsg, ToastStack } from "./components/ToastStack";
import { API_BASE, type BirthInput, type ChartStyle, type ReadingDepth, type SavedProfile } from "./types";
import { getTodayIso } from "./utils/dasha";

// Lazy-load secondary views & modals for fast initial load
const BirthChartTab = lazy(() => import("./components/CoreAstrologyViews").then((m) => ({ default: m.BirthChartTab })));
const PlanetaryPositionsTab = lazy(() => import("./components/CoreAstrologyViews").then((m) => ({ default: m.PlanetaryPositionsTab })));
const NakshatraTab = lazy(() => import("./components/CoreAstrologyViews").then((m) => ({ default: m.NakshatraTab })));
const GlossaryTab = lazy(() => import("./components/GlossaryTab").then((m) => ({ default: m.GlossaryTab })));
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
  gender: "unspecified",
};

const NAV_GROUPS = [
  {
    id: "core",
    label: "My Astrology",
    defaultOpen: true,
    items: [
      { id: "overview", label: "Overview", icon: Compass },
      { id: "birth_chart", label: "Birth Chart", icon: LayoutGrid },
      { id: "planets", label: "Planetary Positions", icon: Table2 },
      { id: "nakshatra", label: "Nakshatra", icon: Moon },
    ],
  },
  {
    id: "timing",
    label: "Predictions & Timing",
    defaultOpen: true,
    items: [
      { id: "today", label: "Today & Transits", icon: Sunrise },
      { id: "dashas", label: "Dashas & Orrery", icon: Orbit },
      { id: "yearahead", label: "Year Ahead", icon: CalendarDays },
      { id: "panchanga", label: "Panchang & Muhurta", icon: CalendarClock },
    ],
  },
  {
    id: "advanced",
    label: "Advanced Astrology",
    defaultOpen: false,
    items: [
      { id: "vargas", label: "Vargas (D1–D60)", icon: Grid3x3 },
      { id: "strength", label: "Shadbala & SAV", icon: Activity },
      { id: "jaimini", label: "Jaimini Sutras", icon: Star },
      { id: "kp", label: "KP System", icon: Crosshair },
      { id: "yogas", label: "Yogas & Doshas", icon: Sparkles },
      { id: "traditions", label: "Nadi · Tajika · Lal Kitab", icon: Layers },
      { id: "gochara", label: "Prashna & Gochar", icon: Radio },
    ],
  },
  {
    id: "relationships",
    label: "Relationships",
    defaultOpen: true,
    items: [
      { id: "milan", label: "Kundali Milan", icon: Heart },
      { id: "synastry", label: "Synastry Overlay", icon: Users },
    ],
  },
  {
    id: "learning",
    label: "AI & Learning",
    defaultOpen: true,
    items: [
      { id: "readings", label: "AI Astrology Assistant", icon: MessageSquareQuote },
      { id: "playbook", label: "Remedies & Playbook", icon: Flower2 },
      { id: "glossary", label: "Astrology Glossary", icon: BookMarked },
    ],
  },
] as const;

type TabId = (typeof NAV_GROUPS)[number]["items"][number]["id"];
type TextScale = "comfortable" | "large";
const STORAGE_KEY = "jyotishveda_profiles_v1";
const TEXT_SCALE_KEY = "jyotishveda_text_scale";
const DEPTH_KEY = "jyotishveda_reading_depth";

const DEPTH_OPTIONS: readonly { id: ReadingDepth; label: string; short: string }[] = [
  { id: "plain", label: "Plain English", short: "Plain" },
  { id: "balanced", label: "Balanced", short: "Balanced" },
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
  const [readingDepth, setReadingDepth] = useState<ReadingDepth>(() => {
    try {
      const saved = localStorage.getItem(DEPTH_KEY);
      return saved === "plain" || saved === "scholar" ? saved : "balanced";
    } catch {
      return "balanced";
    }
  });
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
  const [openGroups, setOpenGroups] = useState<Record<string, boolean>>({
    core: true,
    timing: true,
    advanced: false,
    relationships: true,
    learning: true,
  });
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [cmdOpen, setCmdOpen] = useState(false);
  const [cardOpen, setCardOpen] = useState(false);
  const [pdfModal, setPdfModal] = useState<{ open: boolean; moduleId: string }>({ open: false, moduleId: "complete" });
  const [partnerBState, setPartnerBState] = useState<{ birth: BirthInput; mode: "romance" | "business" | "friendship"; brideIs: "auto" | "a" | "b" }>({
    birth: {
      ...DEFAULT_BIRTH,
      name: "Partner B",
      gender: "unspecified",
      year: 1992,
      month: 11,
      day: 20,
      hour: 14,
      minute: 15,
    },
    mode: "romance",
    brideIs: "auto",
  });
  const [synastryResult, setSynastryResult] = useState<any>(null);
  const [aiHistory, setAiHistory] = useState<AiMessage[]>([]);
  const [clearConfirm, setClearConfirm] = useState(false);
  const [railTip, setRailTip] = useState<{ label: string; x: number; y: number } | null>(null);
  const savedBtnRef = useRef<HTMLButtonElement>(null);
  const importRef = useRef<HTMLInputElement>(null);

  const showRailTip = (label: string, el: HTMLElement) => {
    const r = el.getBoundingClientRect();
    setRailTip({ label, x: r.right + 12, y: r.top + r.height / 2 });
  };

  const pushToast = useCallback((text: string, tone: ToastMsg["tone"] = "ok") => {
    setToasts((prev) => [...prev.slice(-2), { id: Date.now() + Math.random(), text, tone }]);
  }, []);

  const openPdfExport = useCallback((moduleId = "complete") => {
    setPdfModal({ open: true, moduleId });
  }, []);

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

  useEffect(() => {
    try { localStorage.setItem(DEPTH_KEY, readingDepth); } catch {}
  }, [readingDepth]);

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
          ? `Cannot reach JyotishVeda backend on ${API_BASE}. Start uvicorn in backend/.`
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
            ? `Cannot reach JyotishVeda backend on ${API_BASE}. Start uvicorn in backend/.`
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

  const clearAllLocalData = () => {
    try {
      const toRemove: string[] = [];
      for (let i = 0; i < localStorage.length; i += 1) {
        const k = localStorage.key(i);
        if (k && k.startsWith("jyotishveda_")) toRemove.push(k);
      }
      toRemove.forEach((k) => localStorage.removeItem(k));
    } catch {}
    setSavedProfiles([]);
    setAiHistory([]);
    setReadingDepth("balanced");
    setTextScale("comfortable");
    setClearConfirm(false);
    setShowProfiles(false);
    pushToast("Cleared all saved profiles, chat history, trackers, pins & local API keys", "info");
  };

  const selectTab = (id: string) => {
    const mapped = id === "matching" ? "milan" : id;
    setTab(mapped as TabId);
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

        <nav className="rail-scroll" aria-label={isMobile ? "Mobile Navigation" : "Primary Navigation"}>
          {NAV_GROUPS.map((grp, gi) => {
            const isOpen = collapsed || Boolean(openGroups[grp.id]);
            return (
              <div key={grp.id} className="rail-group">
                {!collapsed ? (
                  <button
                    type="button"
                    className="rail-section-label"
                    aria-expanded={isOpen}
                    onClick={() => setOpenGroups((prev) => ({ ...prev, [grp.id]: !prev[grp.id] }))}
                  >
                    <span>{grp.label}</span>
                    {isOpen ? <ChevronDown size={13} /> : <ChevronRight size={13} />}
                  </button>
                ) : (
                  gi > 0 && <div className="rail-group-divider" aria-hidden="true" />
                )}
                {isOpen && grp.items.map(({ id, label, icon: Icon }) => {
                  const active = tab === id;
                  return (
                    <button
                      key={id}
                      type="button"
                      className={`rail-item ${active ? "active" : ""}`}
                      aria-label={collapsed ? label : undefined}
                      aria-current={active ? "page" : undefined}
                      onMouseEnter={collapsed ? (e) => showRailTip(label, e.currentTarget) : undefined}
                      onMouseLeave={collapsed ? () => setRailTip(null) : undefined}
                      onFocus={collapsed ? (e) => showRailTip(label, e.currentTarget) : undefined}
                      onBlur={collapsed ? () => setRailTip(null) : undefined}
                      onClick={() => { setRailTip(null); selectTab(id); }}
                    >
                      {active && (
                        <motion.span
                          layoutId={pillId}
                          className="rail-active-bg"
                          transition={{ type: "spring", stiffness: 380, damping: 32 }}
                        />
                      )}
                      <Icon size={collapsed ? 17 : 15} strokeWidth={active ? 2.15 : 1.85} style={{ flexShrink: 0 }} aria-hidden="true" />
                      {!collapsed && <span>{label}</span>}
                    </button>
                  );
                })}
              </div>
            );
          })}
        </nav>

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
              className={`btn btn-sm ${collapsed ? "rail-expand-btn" : ""}`}
              style={{ width: collapsed ? 40 : "100%", justifyContent: collapsed ? "center" : "space-between", padding: collapsed ? 0 : "5px 10px" }}
              onClick={() => { setRailTip(null); setRailCollapsed((v) => !v); }}
              onMouseEnter={collapsed ? (e) => showRailTip("Expand sidebar", e.currentTarget) : undefined}
              onMouseLeave={collapsed ? () => setRailTip(null) : undefined}
              onFocus={collapsed ? (e) => showRailTip("Expand sidebar", e.currentTarget) : undefined}
              onBlur={collapsed ? () => setRailTip(null) : undefined}
              aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
              aria-expanded={!collapsed}
            >
              {!collapsed && <span>Compact rail</span>}
              {collapsed ? <PanelLeftOpen size={16} aria-hidden="true" /> : <PanelLeftClose size={14} aria-hidden="true" />}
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

          <div className="aurora-canvas" aria-hidden="true">
            <div className="aurora-orb aurora-orb-1" />
            <div className="aurora-orb aurora-orb-2" />
            <div className="aurora-orb aurora-orb-3" />
          </div>

          <aside className="sidebar-rail no-print" aria-label="Observatory Sidebar">
            {renderRailContent(false)}
          </aside>

          <div className="workspace-col">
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
                  {railCollapsed && (
                    <div className="seg seg-spring" role="group" aria-label="Reading depth" title="Adjust explanation depth">
                      {DEPTH_OPTIONS.map((opt) => (
                        <button
                          key={opt.id}
                          type="button"
                          aria-pressed={readingDepth === opt.id}
                          className={readingDepth === opt.id ? "active" : ""}
                          onClick={() => setReadingDepth(opt.id)}
                        >
                          {readingDepth === opt.id && (
                            <motion.span layoutId="headerDepthPill" className="seg-active-bg" transition={{ type: "spring", stiffness: 400, damping: 34 }} />
                          )}
                          {opt.short}
                        </button>
                      ))}
                    </div>
                  )}

                  {chart && (
                    <button
                      type="button"
                      className="verify-pill"
                      onClick={() => setAuditOpen(true)}
                      title={`Open Calculation Audit — ${chart.meta.ayanamsa} ${chart.audit?.ayanamsa_dms || ""} · Topocentric DE441`}
                    >
                      <ShieldCheck size={13} aria-hidden="true" />
                      {allChecksPassed ? "Checked" : "Audit"}
                      {chart.ashtakavarga && ` · SAV ${chart.ashtakavarga.sav_total}`}
                    </button>
                  )}

                  <div className="seg seg-spring" title="Traditional Chart Style" role="group" aria-label="Chart style">
                    {([["north", "North"], ["south", "South"], ["east", "East"]] as const).map(([id, lbl]) => (
                      <button key={id} type="button" className={chartStyle === id ? "active" : ""} onClick={() => setChartStyle(id)}>
                        {chartStyle === id && (
                          <motion.span layoutId="chartStylePill" className="seg-active-bg" transition={{ type: "spring", stiffness: 400, damping: 34 }} />
                        )}
                        {lbl}
                      </button>
                    ))}
                  </div>

                  {/* Global Complete Report PDF Export */}
                  {chart && (
                    <button
                      type="button"
                      className="btn btn-sm btn-primary"
                      onClick={() => openPdfExport("complete")}
                      title="Export Complete JyotishVeda Report (PDF / JSON / CSV)"
                    >
                      <FileText size={13} aria-hidden="true" /> Export Report
                    </button>
                  )}

                  {/* Saved Charts & Data Management */}
                  <button ref={savedBtnRef} type="button" className="btn btn-sm" aria-expanded={showProfiles} aria-haspopup="menu" onClick={() => setShowProfiles((v) => !v)}>
                    Saved ({savedProfiles.length})
                  </button>
                  <PortalMenu
                    open={showProfiles}
                    anchorRef={savedBtnRef}
                    onClose={() => { setShowProfiles(false); setClearConfirm(false); }}
                    align="right"
                    minWidth={286}
                  >
                    {savedProfiles.length === 0 ? (
                      <div style={{ padding: 10, fontSize: "0.78rem", color: "var(--text-muted)" }}>
                        Click “Save” in Birth Details to store charts privately on this device.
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
                    <div style={{ borderTop: "1px solid var(--glass-border-outer)", marginTop: 6, paddingTop: 6, display: "flex", flexDirection: "column", gap: 6 }}>
                      <div style={{ display: "flex", gap: 6 }}>
                        <button type="button" className="btn btn-sm" style={{ flex: 1 }} onClick={exportProfiles} disabled={savedProfiles.length === 0}>
                          <Download size={12} /> Backup JSON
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
                      {!clearConfirm ? (
                        <button type="button" className="btn btn-sm" style={{ color: "var(--vermilion)" }} onClick={() => setClearConfirm(true)}>
                          <Trash2 size={12} /> Clear All Local Data
                        </button>
                      ) : (
                        <div style={{ display: "flex", gap: 6, alignItems: "center", justifyContent: "space-between", fontSize: "0.75rem", padding: "4px 6px" }}>
                          <span>Delete all profiles & keys?</span>
                          <div style={{ display: "flex", gap: 4 }}>
                            <button type="button" className="btn btn-sm" onClick={() => setClearConfirm(false)}>No</button>
                            <button type="button" className="btn btn-sm btn-primary" onClick={clearAllLocalData}>Yes</button>
                          </div>
                        </div>
                      )}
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
              {error && (
                <div className="banner banner-warn" role="alert" aria-live="polite">
                  <strong>Connection / Input Error:</strong> {error}
                </div>
              )}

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
                          onExportPdf={openPdfExport}
                        />
                      )}
                      {tab === "birth_chart" && (
                        <BirthChartTab
                          chart={chart}
                          chartStyle={chartStyle}
                          readingDepth={readingDepth}
                          highlightedPlanet={highlightedPlanet}
                          onHighlightPlanet={setHighlightedPlanet}
                          onInspectPlanet={setInspectedPlanet}
                          onExportPdf={openPdfExport}
                        />
                      )}
                      {tab === "planets" && (
                        <PlanetaryPositionsTab
                          chart={chart}
                          chartStyle={chartStyle}
                          readingDepth={readingDepth}
                          highlightedPlanet={highlightedPlanet}
                          onHighlightPlanet={setHighlightedPlanet}
                          onInspectPlanet={setInspectedPlanet}
                          onExportPdf={openPdfExport}
                        />
                      )}
                      {tab === "nakshatra" && (
                        <NakshatraTab
                          chart={chart}
                          chartStyle={chartStyle}
                          readingDepth={readingDepth}
                          highlightedPlanet={highlightedPlanet}
                          onHighlightPlanet={setHighlightedPlanet}
                          onInspectPlanet={setInspectedPlanet}
                          onExportPdf={openPdfExport}
                        />
                      )}
                      {tab === "today" && (
                        <>
                          <ModuleExportBar moduleId="today" label="Today & Transits" subtitle="Daily Chandrabala/Tarabala score & Muhurta windows" onExportPdf={openPdfExport} />
                          <TodayTransitsTab birth={birth} initialDate={orreryDate} />
                        </>
                      )}
                      {tab === "playbook" && (
                        <>
                          <ModuleExportBar moduleId="playbook" label="Remedies & Life Playbook" subtitle="Personalized guidance, gemstone safety checks, wealth & career strategy" onExportPdf={openPdfExport} />
                          <PlaybookTab
                            chart={chart}
                            birth={birth}
                            selectedDate={orreryDate}
                            readingDepth={readingDepth}
                            onJumpToDate={(iso) => { setOrreryDate(iso); selectTab("dashas"); }}
                            onResetToday={() => setOrreryDate(getTodayIso())}
                          />
                        </>
                      )}
                      {tab === "dashas" && (
                        <>
                          <ModuleExportBar moduleId="dashas" label="Orrery & Dashas" subtitle="Vimshottari cycles, timeline & live aspect geometry" onExportPdf={openPdfExport} />
                          <DashasTab
                            chart={chart}
                            birth={birth}
                            refDate={orreryDate}
                            onRefDateChange={setOrreryDate}
                            highlightedPlanet={highlightedPlanet}
                            onHighlightPlanet={setHighlightedPlanet}
                            onInspectPlanet={setInspectedPlanet}
                          />
                        </>
                      )}
                      {tab === "panchanga" && (
                        <>
                          <ModuleExportBar moduleId="panchanga" label="Panchang & Muhurta" subtitle="Five limbs, sunrise/sunset & daily windows" onExportPdf={openPdfExport} />
                          <PanchangaTab chart={chart} birth={birth} />
                        </>
                      )}
                      {tab === "vargas" && (
                        <>
                          <ModuleExportBar moduleId="vargas" label="Shodashvarga (D1–D60)" subtitle="Divisional charts & Vimshopaka Bala" onExportPdf={openPdfExport} />
                          <VargasTab chart={chart} chartStyle={chartStyle} />
                        </>
                      )}
                      {tab === "strength" && (
                        <>
                          <ModuleExportBar moduleId="strength" label="Shadbala & Ashtakavarga" subtitle="Six-fold strength & SAV 337 invariant" onExportPdf={openPdfExport} />
                          <StrengthTab
                            chart={chart}
                            highlightedPlanet={highlightedPlanet}
                            onHighlightPlanet={setHighlightedPlanet}
                            onInspectPlanet={setInspectedPlanet}
                          />
                        </>
                      )}
                      {tab === "jaimini" && (
                        <>
                          <ModuleExportBar moduleId="jaimini" label="Jaimini Sutras" subtitle="Chara Karakas, Karakamsa & Arudha Padas" onExportPdf={openPdfExport} />
                          <JaiminiTab chart={chart} chartStyle={chartStyle} />
                        </>
                      )}
                      {tab === "kp" && (
                        <>
                          <ModuleExportBar moduleId="kp" label="KP System" subtitle="Placidus cusps & 249-sub stellar lords" onExportPdf={openPdfExport} />
                          <KpTab chart={chart} />
                        </>
                      )}
                      {tab === "yogas" && (
                        <>
                          <ModuleExportBar moduleId="yogas" label="Yogas & Doshas" subtitle="Classical combinations & Bhanga cancellations" onExportPdf={openPdfExport} />
                          <YogasTab chart={chart} />
                        </>
                      )}
                      {tab === "traditions" && (
                        <>
                          <ModuleExportBar moduleId="traditions" label="Nadi · Tajika · Lal Kitab" subtitle="Bhrigu trines, Sahams & Pakka Ghar" onExportPdf={openPdfExport} />
                          <TraditionsTab chart={chart} birth={birth} chartStyle={chartStyle} />
                        </>
                      )}
                      {tab === "gochara" && (
                        <>
                          <ModuleExportBar moduleId="gochara" label="Prashna & Gochar" subtitle="Horary chart & multi-day Muhurta scanner" onExportPdf={openPdfExport} />
                          <ToolsTab mode="gochara_prashna" chart={chart} birth={birth} chartStyle={chartStyle} savedProfiles={savedProfiles} />
                        </>
                      )}
                      {(tab === "milan" || tab === "synastry") && (
                        <SynastryTab
                          birth={birth}
                          savedProfiles={savedProfiles}
                          readingDepth={readingDepth}
                          initialView={tab === "milan" ? "milan" : "synastry"}
                          onSwitchView={(v) => selectTab(v)}
                          partnerB={partnerBState.birth}
                          brideIs={partnerBState.brideIs}
                          onPartnerBChange={(b, mode, brideIs) => setPartnerBState({ birth: b, mode, brideIs: brideIs ?? partnerBState.brideIs })}
                          onSwapPartners={() => {
                            const oldA = birth;
                            const oldB = partnerBState.birth;
                            const flippedBride: "auto" | "a" | "b" =
                              partnerBState.brideIs === "auto"
                                ? "auto"
                                : partnerBState.brideIs === "a" ? "b" : "a";
                            setBirth(oldB);
                            setPartnerBState((prev) => ({ ...prev, birth: oldA, brideIs: flippedBride }));
                            calculate(oldB);
                          }}
                          result={synastryResult}
                          onResultChange={setSynastryResult}
                          onExportPdf={openPdfExport}
                        />
                      )}
                      {tab === "yearahead" && (
                        <>
                          <ModuleExportBar moduleId="yearahead" label="Year Ahead (Varshaphala)" subtitle="Tajika Solar Return & 12-month Mudda Dasha" onExportPdf={openPdfExport} />
                          <YearAheadTab chart={chart} birth={birth} chartStyle={chartStyle} />
                        </>
                      )}
                      {tab === "readings" && (
                        <ReadingsAiTab
                          chart={chart}
                          birth={birth}
                          readingDepth={readingDepth}
                          onHistoryChange={setAiHistory}
                          onExportPdf={openPdfExport}
                        />
                      )}
                      {tab === "glossary" && (
                        <GlossaryTab readingDepth={readingDepth} onExportPdf={openPdfExport} />
                      )}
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
          {railTip && railCollapsed && createPortal(
            <div className="rail-tooltip" role="tooltip" style={{ left: railTip.x, top: railTip.y }}>
              {railTip.label}
            </div>,
            document.body,
          )}
          <PlanetInspectorDrawer
            planet={inspectedPlanet}
            onClose={() => setInspectedPlanet(null)}
            chart={chart}
            readingDepth={readingDepth}
            onOpenPlaybook={() => selectTab("playbook")}
            onOpenVargas={() => selectTab("vargas")}
          />
          <ExportPdfModal
            open={pdfModal.open}
            onClose={() => setPdfModal((p) => ({ ...p, open: false }))}
            birth={birth}
            initialModule={pdfModal.moduleId}
            readingDepth={readingDepth}
            chartStyle={chartStyle}
            dateIso={orreryDate}
            partnerB={synastryResult ? partnerBState.birth : null}
            synastryMode={partnerBState.mode}
            brideIs={partnerBState.brideIs}
            aiHistory={aiHistory}
            onToast={pushToast}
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
            onNavigateTab={selectTab}
            onLoadProfile={(p) => { setBirth(p.birth); calculate(p.birth); }}
            onJumpDate={(iso) => setOrreryDate(iso)}
          />
        </div>
      </MotionConfig>
    </ErrorBoundary>
  );
}

export default App;
