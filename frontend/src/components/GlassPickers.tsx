import React, { useEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Calendar, ChevronLeft, ChevronRight, Clock, X } from "lucide-react";

const MONTHS = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];
const MONTHS_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const WEEKDAYS = ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"];

function pad2(n: number): string {
  return String(n).padStart(2, "0");
}

function daysInMonth(year: number, month0: number): number {
  return new Date(Date.UTC(year, month0 + 1, 0)).getUTCDate();
}

function firstWeekday(year: number, month0: number): number {
  return new Date(Date.UTC(year, month0, 1)).getUTCDay();
}

function parseIsoDate(iso: string): { y: number; m0: number; d: number } {
  const parts = (iso || "").split("-").map(Number);
  if (parts.length === 3 && !parts.some(isNaN) && parts[1] >= 1 && parts[1] <= 12) {
    return { y: parts[0], m0: parts[1] - 1, d: Math.max(1, Math.min(31, parts[2])) };
  }
  const now = new Date();
  return { y: now.getFullYear(), m0: now.getMonth(), d: now.getDate() };
}

function useIsMobile(breakpoint = 640): boolean {
  const [isMobile, setIsMobile] = useState(() =>
    typeof window !== "undefined" ? window.innerWidth < breakpoint : false,
  );
  useEffect(() => {
    const mq = window.matchMedia(`(max-width: ${breakpoint - 1}px)`);
    const update = () => setIsMobile(mq.matches);
    update();
    mq.addEventListener("change", update);
    return () => mq.removeEventListener("change", update);
  }, [breakpoint]);
  return isMobile;
}

interface DatePickerProps {
  value: string; // YYYY-MM-DD
  onChange: (iso: string) => void;
  minYear?: number;
  maxYear?: number;
  disabled?: boolean;
  compact?: boolean;
  ariaLabel?: string;
}

export const GlassDatePicker: React.FC<DatePickerProps> = ({
  value,
  onChange,
  minYear = 1200,
  maxYear = 2400,
  disabled = false,
  compact = false,
  ariaLabel = "Select date",
}) => {
  const parsed = useMemo(() => parseIsoDate(value), [value]);
  const [open, setOpen] = useState(false);
  const [view, setView] = useState<"days" | "months" | "years">("days");
  const [viewYear, setViewYear] = useState(parsed.y);
  const [viewMonth0, setViewMonth0] = useState(parsed.m0);
  const [yearPageStart, setYearPageStart] = useState(Math.floor(parsed.y / 12) * 12);
  const [typedIso, setTypedIso] = useState(value);
  const [popPos, setPopPos] = useState<{ left: number; top: number; flipUp: boolean } | null>(null);

  const popRef = useRef<HTMLDivElement>(null);
  const rootRef = useRef<HTMLDivElement>(null);
  const btnRef = useRef<HTMLButtonElement>(null);
  const isMobile = useIsMobile(640);

  useEffect(() => {
    if (!open) return;
    const reposition = () => {
      if (!btnRef.current) return;
      const r = btnRef.current.getBoundingClientRect();
      const popW = 304;
      const popH = 385;
      const flipUp = window.innerHeight - r.bottom < popH && r.top > popH;
      setPopPos({
        left: Math.max(12, Math.min(window.innerWidth - popW - 12, r.left)),
        top: flipUp ? Math.max(12, r.top - popH - 8) : Math.min(window.innerHeight - popH - 12, r.bottom + 8),
        flipUp,
      });
    };
    window.addEventListener("resize", reposition);
    window.addEventListener("scroll", reposition, true);
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    const onDown = (e: MouseEvent) => {
      const target = e.target as Node;
      if (!isMobile && rootRef.current && !rootRef.current.contains(target) && (!popRef.current || !popRef.current.contains(target))) {
        setOpen(false);
      }
    };
    document.addEventListener("keydown", onKey);
    document.addEventListener("mousedown", onDown);
    return () => {
      window.removeEventListener("resize", reposition);
      window.removeEventListener("scroll", reposition, true);
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("mousedown", onDown);
    };
  }, [open, isMobile]);

  const toggleOpen = () => {
    if (disabled) return;
    if (!open && btnRef.current) {
      const r = btnRef.current.getBoundingClientRect();
      const popW = 304;
      const popH = 380;
      const flipUp = window.innerHeight - r.bottom < popH && r.top > popH;
      const left = Math.max(12, Math.min(window.innerWidth - popW - 12, r.left));
      const top = flipUp ? Math.max(12, r.top - popH - 8) : r.bottom + 8;
      setPopPos({ left, top, flipUp });
      setView("days");
      setViewYear(parsed.y);
      setViewMonth0(parsed.m0);
      setYearPageStart(Math.floor(parsed.y / 12) * 12);
      setTypedIso(value);
    }
    setOpen((v) => !v);
  };

  const commitDate = (y: number, m0: number, d: number) => {
    const safeY = Math.max(minYear, Math.min(maxYear, y));
    const maxD = daysInMonth(safeY, m0);
    const iso = `${String(safeY).padStart(4, "0")}-${pad2(m0 + 1)}-${pad2(Math.min(d, maxD))}`;
    onChange(iso);
    setTypedIso(iso);
    setOpen(false);
  };

  const shiftMonth = (delta: number) => {
    let m = viewMonth0 + delta;
    let y = viewYear;
    if (m < 0) {
      m = 11;
      y -= 1;
    } else if (m > 11) {
      m = 0;
      y += 1;
    }
    if (y >= minYear && y <= maxYear) {
      setViewYear(y);
      setViewMonth0(m);
    }
  };

  // Build 42-cell calendar grid
  const cells = useMemo(() => {
    const startDow = firstWeekday(viewYear, viewMonth0);
    const total = daysInMonth(viewYear, viewMonth0);
    const prevM0 = (viewMonth0 + 11) % 12;
    const prevY = viewMonth0 === 0 ? viewYear - 1 : viewYear;
    const prevTotal = daysInMonth(prevY, prevM0);

    const out: { y: number; m0: number; d: number; outside: boolean }[] = [];
    for (let i = startDow - 1; i >= 0; i--) {
      out.push({ y: prevY, m0: prevM0, d: prevTotal - i, outside: true });
    }
    for (let d = 1; d <= total; d++) {
      out.push({ y: viewYear, m0: viewMonth0, d, outside: false });
    }
    const nextM0 = (viewMonth0 + 1) % 12;
    const nextY = viewMonth0 === 11 ? viewYear + 1 : viewYear;
    let nd = 1;
    while (out.length < 42) {
      out.push({ y: nextY, m0: nextM0, d: nd++, outside: true });
    }
    return out;
  }, [viewYear, viewMonth0]);

  const [today] = useState(() => new Date());
  const isToday = (y: number, m0: number, d: number) =>
    y === today.getFullYear() && m0 === today.getMonth() && d === today.getDate();

  const handleTypedSubmit = () => {
    const m = typedIso.trim().match(/^(\d{4})-(\d{1,2})-(\d{1,2})$/);
    if (m) {
      const yy = Number(m[1]);
      const mm = Number(m[2]) - 1;
      const dd = Number(m[3]);
      if (yy >= minYear && yy <= maxYear && mm >= 0 && mm <= 11 && dd >= 1 && dd <= daysInMonth(yy, mm)) {
        commitDate(yy, mm, dd);
      }
    }
  };

  const displayLabel = `${pad2(parsed.d)} ${MONTHS_SHORT[parsed.m0]} ${parsed.y}`;

  const popoverBody = (
    <div
      ref={popRef}
      className={isMobile ? "glass-picker-sheet" : "glass-picker-pop"}
      style={!isMobile && popPos ? { left: popPos.left, top: popPos.top } : undefined}
      onClick={(e) => e.stopPropagation()}
    >
      {/* Header */}
      <div className="picker-header">
        <button
          type="button"
          className="picker-nav-btn"
          aria-label="Previous"
          onClick={() => {
            if (view === "days") shiftMonth(-1);
            else if (view === "months") setViewYear((y) => Math.max(minYear, y - 1));
            else setYearPageStart((s) => Math.max(minYear, s - 12));
          }}
        >
          <ChevronLeft size={16} />
        </button>

        <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
          <button
            type="button"
            className={`picker-title-pill ${view === "months" ? "active" : ""}`}
            onClick={() => setView((v) => (v === "months" ? "days" : "months"))}
          >
            {MONTHS[viewMonth0]}
          </button>
          <button
            type="button"
            className={`picker-title-pill mono ${view === "years" ? "active" : ""}`}
            onClick={() => {
              setYearPageStart(Math.floor(viewYear / 12) * 12);
              setView((v) => (v === "years" ? "days" : "years"));
            }}
          >
            {view === "years" ? `${yearPageStart}–${yearPageStart + 11}` : viewYear}
          </button>
        </div>

        <button
          type="button"
          className="picker-nav-btn"
          aria-label="Next"
          onClick={() => {
            if (view === "days") shiftMonth(1);
            else if (view === "months") setViewYear((y) => Math.min(maxYear, y + 1));
            else setYearPageStart((s) => Math.min(maxYear - 11, s + 12));
          }}
        >
          <ChevronRight size={16} />
        </button>

        {isMobile && (
          <button type="button" className="picker-nav-btn" onClick={() => setOpen(false)} aria-label="Close">
            <X size={16} />
          </button>
        )}
      </div>

      {/* Days View */}
      {view === "days" && (
        <>
          <div className="picker-weekdays">
            {WEEKDAYS.map((wd) => <div key={wd}>{wd}</div>)}
          </div>
          <div className="picker-days-grid">
            {cells.map((c, idx) => {
              const selected = !c.outside && c.y === parsed.y && c.m0 === parsed.m0 && c.d === parsed.d;
              const today = isToday(c.y, c.m0, c.d);
              return (
                <button
                  type="button"
                  key={`${c.y}-${c.m0}-${c.d}-${idx}`}
                  className={`picker-day ${c.outside ? "outside" : ""} ${selected ? "selected" : ""} ${today ? "today" : ""}`}
                  onClick={() => commitDate(c.y, c.m0, c.d)}
                >
                  {c.d}
                </button>
              );
            })}
          </div>
        </>
      )}

      {/* Months View */}
      {view === "months" && (
        <div className="picker-months-grid">
          {MONTHS_SHORT.map((lbl, idx) => (
            <button
              type="button"
              key={lbl}
              className={`picker-grid-cell ${idx === viewMonth0 ? "selected" : ""}`}
              onClick={() => { setViewMonth0(idx); setView("days"); }}
            >
              {lbl}
            </button>
          ))}
        </div>
      )}

      {/* Years View (12-year grid + instant quick-jump input!) */}
      {view === "years" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap", justifyContent: "center" }}>
            {[1960, 1980, 1990, 2000, 2027].map((yr) => (
              <button
                type="button"
                key={yr}
                className="picker-chip mono"
                onClick={() => { setViewYear(yr); setYearPageStart(Math.floor(yr / 12) * 12); setView("months"); }}
              >
                {yr}
              </button>
            ))}
          </div>
          <div className="picker-months-grid">
            {Array.from({ length: 12 }, (_, i) => yearPageStart + i).map((yr) => (
              <button
                type="button"
                key={yr}
                disabled={yr < minYear || yr > maxYear}
                className={`picker-grid-cell mono ${yr === viewYear ? "selected" : ""}`}
                onClick={() => { setViewYear(yr); setView("months"); }}
              >
                {yr}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Footer: Direct type + Today shortcut */}
      <div className="picker-footer">
        <input
          className="input mono"
          style={{ width: 122, padding: "4px 8px", fontSize: "0.75rem" }}
          value={typedIso}
          placeholder="YYYY-MM-DD"
          onChange={(e) => setTypedIso(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleTypedSubmit()}
          onBlur={handleTypedSubmit}
        />
        <div style={{ display: "flex", gap: 5 }}>
          <button
            type="button"
            className="picker-chip"
            onClick={() => commitDate(today.getFullYear(), today.getMonth(), today.getDate())}
          >
            Today
          </button>
          <button type="button" className="picker-chip" onClick={() => setOpen(false)}>Done</button>
        </div>
      </div>
    </div>
  );

  return (
    <div ref={rootRef} className="picker-anchor">
      <button
        ref={btnRef}
        type="button"
        disabled={disabled}
        aria-label={ariaLabel}
        className={`picker-trigger mono ${compact ? "compact" : ""} ${open ? "open" : ""}`}
        onClick={toggleOpen}
      >
        <Calendar size={compact ? 13 : 14} style={{ color: "var(--gold)", flexShrink: 0 }} />
        <span>{displayLabel}</span>
      </button>

      {open &&
        createPortal(
          isMobile ? (
            <div className="drawer-backdrop" onClick={() => setOpen(false)} style={{ display: "grid", placeItems: "end center", padding: 12 }}>
              {popoverBody}
            </div>
          ) : (
            popoverBody
          ),
          document.body,
        )}
    </div>
  );
};

interface TimePickerProps {
  hour: number;
  minute: number;
  onChange: (hour24: number, minute: number) => void;
  disabled?: boolean;
  ariaLabel?: string;
}

export const GlassTimePicker: React.FC<TimePickerProps> = ({
  hour,
  minute,
  onChange,
  disabled = false,
  ariaLabel = "Select time",
}) => {
  const [open, setOpen] = useState(false);
  const [is24h, setIs24h] = useState(false);
  const [popPos, setPopPos] = useState<{ left: number; top: number } | null>(null);
  const popRef = useRef<HTMLDivElement>(null);
  const rootRef = useRef<HTMLDivElement>(null);
  const btnRef = useRef<HTMLButtonElement>(null);
  const isMobile = useIsMobile(640);

  useEffect(() => {
    if (!open) return;
    const reposition = () => {
      if (!btnRef.current) return;
      const r = btnRef.current.getBoundingClientRect();
      const popW = 280;
      const popH = 310;
      const flipUp = window.innerHeight - r.bottom < popH && r.top > popH;
      setPopPos({
        left: Math.max(12, Math.min(window.innerWidth - popW - 12, r.left)),
        top: flipUp ? Math.max(12, r.top - popH - 8) : Math.min(window.innerHeight - popH - 12, r.bottom + 8),
      });
    };
    window.addEventListener("resize", reposition);
    window.addEventListener("scroll", reposition, true);
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") setOpen(false); };
    const onDown = (e: MouseEvent) => {
      const target = e.target as Node;
      if (!isMobile && rootRef.current && !rootRef.current.contains(target) && (!popRef.current || !popRef.current.contains(target))) setOpen(false);
    };
    document.addEventListener("keydown", onKey);
    document.addEventListener("mousedown", onDown);
    return () => {
      window.removeEventListener("resize", reposition);
      window.removeEventListener("scroll", reposition, true);
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("mousedown", onDown);
    };
  }, [open, isMobile]);

  const toggleOpen = () => {
    if (disabled) return;
    if (!open && btnRef.current) {
      const r = btnRef.current.getBoundingClientRect();
      const popW = 280;
      const popH = 310;
      const flipUp = window.innerHeight - r.bottom < popH && r.top > popH;
      setPopPos({
        left: Math.max(12, Math.min(window.innerWidth - popW - 12, r.left)),
        top: flipUp ? Math.max(12, r.top - popH - 8) : r.bottom + 8,
      });
    }
    setOpen((v) => !v);
  };

  const isPM = hour >= 12;
  const h12 = hour % 12 === 0 ? 12 : hour % 12;
  const display = is24h ? `${pad2(hour)}:${pad2(minute)}` : `${pad2(h12)}:${pad2(minute)} ${isPM ? "PM" : "AM"}`;

  const setHour12 = (newH12: number, pm: boolean) => {
    const h24 = (newH12 % 12) + (pm ? 12 : 0);
    onChange(h24, minute);
  };

  const popoverBody = (
    <div
      ref={popRef}
      className={isMobile ? "glass-picker-sheet" : "glass-picker-pop"}
      style={!isMobile && popPos ? { left: popPos.left, top: popPos.top, width: 280 } : undefined}
      onClick={(e) => e.stopPropagation()}
    >
      <div className="picker-header" style={{ marginBottom: 8 }}>
        <div className="seg">
          <button type="button" className={!is24h ? "active" : ""} onClick={() => setIs24h(false)}>12h</button>
          <button type="button" className={is24h ? "active" : ""} onClick={() => setIs24h(true)}>24h</button>
        </div>
        {!is24h && (
          <div className="seg">
            <button type="button" className={!isPM ? "active" : ""} onClick={() => setHour12(h12, false)}>AM</button>
            <button type="button" className={isPM ? "active" : ""} onClick={() => setHour12(h12, true)}>PM</button>
          </div>
        )}
        {isMobile && (
          <button type="button" className="picker-nav-btn" onClick={() => setOpen(false)} aria-label="Close"><X size={16} /></button>
        )}
      </div>

      {/* Scrollable Hour / Minute Columns */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
        <div>
          <div className="stat-label" style={{ textAlign: "center", marginBottom: 4 }}>Hour</div>
          <div className="picker-scroll-col">
            {(is24h ? Array.from({ length: 24 }, (_, i) => i) : Array.from({ length: 12 }, (_, i) => i + 1)).map((hv) => {
              const sel = is24h ? hv === hour : hv === h12;
              return (
                <button
                  type="button"
                  key={hv}
                  className={`picker-scroll-item mono ${sel ? "selected" : ""}`}
                  onClick={() => (is24h ? onChange(hv, minute) : setHour12(hv, isPM))}
                >
                  {pad2(hv)}
                </button>
              );
            })}
          </div>
        </div>
        <div>
          <div className="stat-label" style={{ textAlign: "center", marginBottom: 4 }}>Minute</div>
          <div className="picker-scroll-col">
            {Array.from({ length: 60 }, (_, m) => (
              <button
                type="button"
                key={m}
                className={`picker-scroll-item mono ${m === minute ? "selected" : ""}`}
                onClick={() => onChange(hour, m)}
              >
                {pad2(m)}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="picker-footer" style={{ marginTop: 10 }}>
        <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
          <button type="button" className="picker-chip mono" onClick={() => onChange(6, 0)}>06:00</button>
          <button type="button" className="picker-chip mono" onClick={() => onChange(12, 0)}>12:00</button>
          <button type="button" className="picker-chip mono" onClick={() => onChange(18, 0)}>18:00</button>
        </div>
        <button type="button" className="picker-chip" onClick={() => setOpen(false)}>Done</button>
      </div>
    </div>
  );

  return (
    <div ref={rootRef} className="picker-anchor">
      <button
        ref={btnRef}
        type="button"
        disabled={disabled}
        aria-label={ariaLabel}
        className={`picker-trigger mono ${open ? "open" : ""}`}
        onClick={toggleOpen}
      >
        <Clock size={14} style={{ color: "var(--gold)", flexShrink: 0 }} />
        <span>{display}</span>
      </button>

      {open &&
        createPortal(
          isMobile ? (
            <div className="drawer-backdrop" onClick={() => setOpen(false)} style={{ display: "grid", placeItems: "end center", padding: 12 }}>
              {popoverBody}
            </div>
          ) : (
            popoverBody
          ),
          document.body,
        )}
    </div>
  );
};
