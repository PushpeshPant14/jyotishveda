import React, { useEffect, useMemo, useState } from "react";
import { createPortal } from "react-dom";
import { AnimatePresence, motion } from "framer-motion";
import { Bookmark, ChevronDown, MapPin, RefreshCw, SlidersHorizontal, X } from "lucide-react";
import type { BirthInput } from "../types";
import { GlassDatePicker, GlassTimePicker } from "./GlassPickers";
import { type GeoLocationResult, LocationAutocomplete } from "./LocationAutocomplete";

interface Props {
  birth: BirthInput;
  onChange: (next: BirthInput) => void;
  onCalculate: (next?: BirthInput) => void;
  onSaveProfile: (b: BirthInput) => void;
  loading: boolean;
  ayanamsaOptions: { id: string; label: string; note: string }[];
  houseOptions: { id: string; label: string; note: string }[];
}

export const BirthFormBar: React.FC<Props> = ({
  birth,
  onChange,
  onCalculate,
  onSaveProfile,
  loading,
  ayanamsaOptions,
  houseOptions,
}) => {
  const [open, setOpen] = useState(false);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [tzOffsetHint, setTzOffsetHint] = useState<string>("");

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      if (document.querySelector(".glass-picker-pop, .glass-picker-sheet, .city-dropdown-portal")) return;
      setOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  const dateValue = `${String(birth.year).padStart(4, "0")}-${String(birth.month).padStart(2, "0")}-${String(birth.day).padStart(2, "0")}`;
  const timeValue = `${String(birth.hour).padStart(2, "0")}:${String(birth.minute).padStart(2, "0")}`;

  const shortDate = useMemo(() => {
    try {
      const dt = new Date(birth.year, birth.month - 1, birth.day);
      return new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" }).format(dt);
    } catch {
      return dateValue;
    }
  }, [birth.year, birth.month, birth.day, dateValue]);

  const shortCity = useMemo(() => {
    const raw = birth.location_label || `${birth.lat.toFixed(1)}, ${birth.lon.toFixed(1)}`;
    return raw.split(",")[0].trim();
  }, [birth.location_label, birth.lat, birth.lon]);

  const handleDateChange = (val: string) => {
    const parts = val.split("-").map(Number);
    if (parts.length === 3 && !parts.some(isNaN)) {
      onChange({ ...birth, year: parts[0], month: parts[1], day: parts[2] });
    }
  };

  const handleSelectLocation = (loc: GeoLocationResult) => {
    setTzOffsetHint(`${loc.tz} · ${loc.utc_offset}`);
    onChange({
      ...birth,
      lat: loc.lat,
      lon: loc.lon,
      tz_name: loc.tz,
      location_label: loc.display_name,
    });
  };

  const useRightNow = () => {
    const now = new Date();
    const next: BirthInput = {
      ...birth,
      name: "Current Moment",
      year: now.getFullYear(),
      month: now.getMonth() + 1,
      day: now.getDate(),
      hour: now.getHours(),
      minute: now.getMinutes(),
      second: 0,
      birth_time_known: true,
    };
    onChange(next);
    onCalculate(next);
    setOpen(false);
  };

  return (
    <>
      <button
        type="button"
        className={`birth-chip-trigger ${open ? "open" : ""}`}
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
        aria-haspopup="dialog"
        title="Edit birth details, city, or Ayanamsa school"
      >
        <span className="birth-chip-name">
          {birth.name}
          {birth.gender === "male" ? " · M" : birth.gender === "female" ? " · F" : ""}
        </span>
        <span className="meta-sep" aria-hidden="true">·</span>
        <span className="birth-chip-meta num">
          {shortDate}{birth.birth_time_known ? `, ${timeValue}` : " (time unknown)"}
        </span>
        <span className="meta-sep" aria-hidden="true">·</span>
        <span className="birth-chip-meta" style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
          <MapPin size={12} aria-hidden="true" />
          {shortCity}
        </span>
        <ChevronDown
          size={14}
          style={{
            flexShrink: 0,
            color: "var(--text-faint)",
            transform: open ? "rotate(180deg)" : "none",
            transition: "transform 0.2s var(--spring)",
          }}
          aria-hidden="true"
        />
      </button>

      {createPortal(
        <AnimatePresence>
          {open && (
            <div className="no-print" style={{ position: "fixed", inset: 0, zIndex: 2070 }}>
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                transition={{ duration: 0.16 }}
                className="drawer-backdrop"
                onClick={() => setOpen(false)}
              />
              <div className="birth-popover-wrap">
                <motion.div
                  initial={{ opacity: 0, y: -10, scale: 0.985 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  exit={{ opacity: 0, y: -8, scale: 0.985 }}
                  transition={{ type: "spring", stiffness: 380, damping: 32 }}
                  className="birth-popover-panel"
                  role="dialog"
                  aria-modal="true"
                  aria-label="Edit Birth Details"
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, marginBottom: 16, flexWrap: "wrap" }}>
                    <div>
                      <h2 style={{ fontSize: "1.2rem", color: "var(--primary)", margin: 0 }}>Birth Details</h2>
                      <div style={{ fontSize: "0.8125rem", color: "var(--text-muted)", marginTop: 2 }}>
                        Search any birthplace worldwide — optional gender auto-sets Bride/Groom direction &amp; Karaka focus (never alters ephemeris math)
                      </div>
                    </div>
                    <div className="toolbar-group">
                      <button type="button" className="btn btn-sm" onClick={useRightNow} title="Cast chart for current moment">
                        Now
                      </button>
                      <button type="button" className="btn btn-sm" onClick={() => setShowAdvanced((v) => !v)} aria-expanded={showAdvanced}>
                        <SlidersHorizontal size={13} aria-hidden="true" /> School / Advanced
                      </button>
                      <button type="button" className="btn btn-sm" onClick={() => onSaveProfile(birth)}>
                        <Bookmark size={13} aria-hidden="true" /> Save
                      </button>
                      <button type="button" className="btn btn-icon" aria-label="Close birth details" onClick={() => setOpen(false)}>
                        <X size={15} />
                      </button>
                    </div>
                  </div>

                  <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
                    <div className="birth-form-grid">
                      <div className="field">
                        <label htmlFor="birth-name-input">Name (Optional)</label>
                        <input
                          id="birth-name-input"
                          className="input"
                          value={birth.name}
                          onChange={(e) => onChange({ ...birth, name: e.target.value })}
                          placeholder="Chart name"
                        />
                      </div>

                      <div className="field">
                        <label>Date of Birth</label>
                        <GlassDatePicker value={dateValue} onChange={handleDateChange} ariaLabel="Date of Birth" />
                      </div>

                      <div className="field">
                        <label>Exact Time (Local)</label>
                        <GlassTimePicker
                          hour={birth.hour}
                          minute={birth.minute}
                          disabled={!birth.birth_time_known}
                          onChange={(h, m) => onChange({ ...birth, hour: h, minute: m, second: 0 })}
                          ariaLabel="Birth Time"
                        />
                      </div>

                      <LocationAutocomplete
                        id="birth-city-input"
                        label="Birthplace (City / Village / Country)"
                        value={birth.location_label || ""}
                        dateIso={dateValue}
                        tzBadge={tzOffsetHint || birth.tz_name || undefined}
                        onSelect={handleSelectLocation}
                      />

                      <div className="field">
                        <label htmlFor="birth-gender-select">Gender (Optional)</label>
                        <select
                          id="birth-gender-select"
                          className="select"
                          value={birth.gender || "unspecified"}
                          onChange={(e) => onChange({ ...birth, gender: e.target.value as "unspecified" | "male" | "female" })}
                        >
                          <option value="unspecified">Prefer not to specify</option>
                          <option value="male">Male (Groom / Purusha Jataka)</option>
                          <option value="female">Female (Bride / Stri Jataka)</option>
                        </select>
                      </div>
                    </div>

                    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 12 }}>
                      <label style={{ display: "inline-flex", alignItems: "center", gap: 8, fontSize: "0.84rem", fontWeight: 550, color: "var(--text-muted)", cursor: "pointer" }}>
                        <input
                          type="checkbox"
                          checked={!birth.birth_time_known}
                          onChange={(e) => onChange({ ...birth, birth_time_known: !e.target.checked })}
                        />
                        Birth time unknown (sign-only reference — houses & Dashas withheld)
                      </label>

                      <div style={{ display: "flex", gap: 8 }}>
                        <button type="button" className="btn" onClick={() => setOpen(false)}>Cancel</button>
                        <button
                          type="button"
                          className="btn btn-primary"
                          disabled={loading}
                          onClick={() => {
                            onCalculate();
                            setOpen(false);
                          }}
                        >
                          {loading ? <span className="loading-pulse" /> : <RefreshCw size={14} aria-hidden="true" />}
                          Calculate Chart
                        </button>
                      </div>
                    </div>

                    <AnimatePresence initial={false}>
                      {showAdvanced && (
                        <motion.div
                          initial={{ opacity: 0, height: 0 }}
                          animate={{ opacity: 1, height: "auto" }}
                          exit={{ opacity: 0, height: 0 }}
                          transition={{ type: "spring", stiffness: 360, damping: 34 }}
                          style={{ overflow: "hidden" }}
                        >
                          <div
                            style={{
                              background: "var(--glass-bg-soft)",
                              border: "1px solid var(--glass-border-outer)",
                              borderRadius: 14,
                              padding: 14,
                              display: "grid",
                              gridTemplateColumns: "repeat(auto-fit, minmax(175px, 1fr))",
                              gap: 11,
                            }}
                          >
                            <div className="field">
                              <label>Ayanamsa</label>
                              <select className="select" value={birth.ayanamsa} onChange={(e) => onChange({ ...birth, ayanamsa: e.target.value })}>
                                {ayanamsaOptions.map((o) => <option key={o.id} value={o.id}>{o.label}</option>)}
                              </select>
                            </div>
                            <div className="field">
                              <label>House System (D1)</label>
                              <select className="select" value={birth.house_system} onChange={(e) => onChange({ ...birth, house_system: e.target.value as any })}>
                                {houseOptions.map((o) => <option key={o.id} value={o.id}>{o.label}</option>)}
                              </select>
                            </div>
                            <div className="field">
                              <label>Rahu / Ketu Nodes</label>
                              <select className="select" value={birth.node_mode} onChange={(e) => onChange({ ...birth, node_mode: e.target.value as any })}>
                                <option value="mean">Mean Node (Classical Default)</option>
                                <option value="true">True Node (Oscillating)</option>
                              </select>
                            </div>
                            <div className="field">
                              <label>D2 Hora Tradition</label>
                              <select className="select" value={birth.hora_mode} onChange={(e) => onChange({ ...birth, hora_mode: e.target.value as any })}>
                                <option value="parashari">Parashari (Sun/Moon)</option>
                                <option value="kashinath">Kashinath / Jagannatha</option>
                              </select>
                            </div>
                            <div className="field">
                              <label>Dasha Year Length</label>
                              <select className="select" value={String(birth.dasha_year_days)} onChange={(e) => onChange({ ...birth, dasha_year_days: Number(e.target.value) })}>
                                <option value="365.2425">365.2425 days (Gregorian)</option>
                                <option value="365.25">365.25 days (Julian Year)</option>
                                <option value="360">360 days (Savana Year)</option>
                              </select>
                            </div>
                            <div className="field">
                              <label>Manual Latitude (°N)</label>
                              <input className="input num" type="number" step="0.0001" value={birth.lat} onChange={(e) => onChange({ ...birth, lat: Number(e.target.value), tz_name: undefined })} />
                            </div>
                            <div className="field">
                              <label>Manual Longitude (°E)</label>
                              <input className="input num" type="number" step="0.0001" value={birth.lon} onChange={(e) => onChange({ ...birth, lon: Number(e.target.value), tz_name: undefined })} />
                            </div>
                            <div className="field">
                              <label>Timezone Override (IANA)</label>
                              <input className="input num" value={birth.tz_name || ""} placeholder="Auto-detect" onChange={(e) => onChange({ ...birth, tz_name: e.target.value || undefined })} />
                            </div>
                            <div className="field">
                              <label>Rahu/Ketu 5/9 Aspects</label>
                              <select className="select" value={birth.include_node_aspects ? "yes" : "no"} onChange={(e) => onChange({ ...birth, include_node_aspects: e.target.value === "yes" })}>
                                <option value="yes">Enabled (5, 7, 9)</option>
                                <option value="no">7th Only</option>
                              </select>
                            </div>
                            <div className="field">
                              <label>DST Fall-back Fold</label>
                              <select className="select" value={String(birth.dst_fold)} onChange={(e) => onChange({ ...birth, dst_fold: Number(e.target.value) })}>
                                <option value="0">First occurrence (DST)</option>
                                <option value="1">Second occurrence (Standard)</option>
                              </select>
                            </div>
                          </div>
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>
                </motion.div>
              </div>
            </div>
          )}
        </AnimatePresence>,
        document.body,
      )}
    </>
  );
};
