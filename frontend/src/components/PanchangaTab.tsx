import React, { useState } from "react";
import { CalendarClock, Search, Sun } from "lucide-react";
import { API_BASE, type BirthInput, formatShortTime } from "../types";
import { GlassDatePicker } from "./GlassPickers";

interface Props {
  chart: any;
  birth: BirthInput;
}

export const PanchangaTab: React.FC<Props> = ({ chart, birth }) => {
  const { panchanga } = chart;
  const [scanStart, setScanStart] = useState("2027-01-01");
  const [scanDays, setScanDays] = useState(7);
  const [muhurtaRes, setMuhurtaRes] = useState<any>(null);
  const [scanning, setScanning] = useState(false);

  const runScan = async () => {
    setScanning(true);
    try {
      const r = await fetch(`${API_BASE}/api/muhurta`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          start_date_iso: scanStart,
          days: scanDays,
          lat: birth.lat,
          lon: birth.lon,
          tz_name: chart.meta.timezone,
          birth,
          ayanamsa: birth.ayanamsa,
        }),
      });
      setMuhurtaRes(await r.json());
    } finally {
      setScanning(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
      {/* Five Limbs */}
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title"><Sun size={18} /> Birth / Reference Panchanga (Five Limbs of Time)</h3>
            <p className="card-subtitle">
              {panchanga.calendar.samvatsara} Samvatsara (Shaka {panchanga.calendar.shaka_year} / Vikram {panchanga.calendar.vikram_year}) · {panchanga.calendar.amanta_masa} (Amanta) / {panchanga.calendar.purnimanta_masa} (Purnimanta) · {panchanga.calendar.ritu} · {panchanga.calendar.ayana}
            </p>
          </div>
          {panchanga.calendar.is_panchaka && <span className="badge badge-vermilion">Panchaka Active</span>}
        </div>
        <div className="grid-5">
          <div className="stat-tile">
            <div className="stat-label">1. Tithi</div>
            <div className="stat-val">{panchanga.tithi.name}</div>
            <div className="stat-sub">{panchanga.tithi.paksha}</div>
            <div className="stat-sub mono">Ends {formatShortTime(panchanga.tithi.end_local)} ({panchanga.tithi.remaining_pct}% left)</div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">2. Vara (Sunrise-based)</div>
            <div className="stat-val">{panchanga.vara.name}</div>
            <div className="stat-sub">{panchanga.vara.english}</div>
            <div className="stat-sub">Lord: {panchanga.vara.lord}</div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">3. Nakshatra</div>
            <div className="stat-val">{panchanga.nakshatra.name} P{panchanga.nakshatra.pada}</div>
            <div className="stat-sub">{panchanga.nakshatra.deity} · {panchanga.nakshatra.gana}</div>
            <div className="stat-sub mono">Ends {formatShortTime(panchanga.nakshatra.end_local)}</div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">4. Nitya Yoga</div>
            <div className="stat-val">{panchanga.yoga.name}</div>
            <div className="stat-sub">#{panchanga.yoga.index} of 27</div>
            <div className="stat-sub mono">Ends {formatShortTime(panchanga.yoga.end_local)}</div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">5. Karana</div>
            <div className="stat-val">{panchanga.karana.name}</div>
            <div className="stat-sub">{panchanga.karana.is_bhadra ? "Bhadra Caution" : "Standard"}</div>
            <div className="stat-sub mono">Ends {formatShortTime(panchanga.karana.end_local)}</div>
          </div>
        </div>
      </div>

      {/* Muhurta Windows */}
      <div className="card">
        <h3 className="card-title" style={{ marginBottom: 12 }}>Daily Auspicious & Inauspicious Windows</h3>
        <div className="grid-6">
          <div className="stat-tile" style={{ borderColor: "var(--emerald)" }}>
            <div className="stat-label">Brahma Muhurta</div>
            <div className="stat-val mono">{formatShortTime(panchanga.muhurta_windows.brahma_muhurta.start)}–{formatShortTime(panchanga.muhurta_windows.brahma_muhurta.end)}</div>
            <div className="stat-sub">Meditation & Study</div>
          </div>
          <div className="stat-tile" style={{ borderColor: "var(--emerald)" }}>
            <div className="stat-label">Abhijit Muhurta</div>
            <div className="stat-val mono">{formatShortTime(panchanga.muhurta_windows.abhijit_muhurta.start)}–{formatShortTime(panchanga.muhurta_windows.abhijit_muhurta.end)}</div>
            <div className="stat-sub">{panchanga.vara.weekday_index === 3 ? "Wed note" : "Midday peak"}</div>
          </div>
          <div className="stat-tile" style={{ borderColor: "var(--emerald)" }}>
            <div className="stat-label">Godhuli Muhurta</div>
            <div className="stat-val mono">{formatShortTime(panchanga.muhurta_windows.godhuli_muhurta.start)}–{formatShortTime(panchanga.muhurta_windows.godhuli_muhurta.end)}</div>
            <div className="stat-sub">Twilight grace</div>
          </div>
          <div className="stat-tile" style={{ borderColor: "var(--vermilion)" }}>
            <div className="stat-label">Rahu Kaal</div>
            <div className="stat-val mono">{formatShortTime(panchanga.muhurta_windows.rahu_kaal.start)}–{formatShortTime(panchanga.muhurta_windows.rahu_kaal.end)}</div>
            <div className="stat-sub">Avoid new starts</div>
          </div>
          <div className="stat-tile" style={{ borderColor: "var(--vermilion)" }}>
            <div className="stat-label">Yamaganda</div>
            <div className="stat-val mono">{formatShortTime(panchanga.muhurta_windows.yamaganda.start)}–{formatShortTime(panchanga.muhurta_windows.yamaganda.end)}</div>
            <div className="stat-sub">Inauspicious slot</div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">Gulika Kaal</div>
            <div className="stat-val mono">{formatShortTime(panchanga.muhurta_windows.gulika_kaal.start)}–{formatShortTime(panchanga.muhurta_windows.gulika_kaal.end)}</div>
            <div className="stat-sub">Saturnian segment</div>
          </div>
        </div>
      </div>

      {/* Day & Night Choghadiya */}
      <div className="grid-2">
        {(["day", "night"] as const).map((period) => (
          <div className="card" key={period}>
            <h3 className="card-title" style={{ marginBottom: 10 }}>
              {period === "day" ? "Day Choghadiya (Sunrise → Sunset)" : "Night Choghadiya (Sunset → Next Sunrise)"}
            </h3>
            <div className="table-wrap">
              <table className="data">
                <thead><tr><th>#</th><th>Name</th><th>Time Window</th><th>Quality</th></tr></thead>
                <tbody>
                  {panchanga.choghadiya[period].map((s: any) => (
                    <tr key={s.index}>
                      <td className="mono">{s.index}</td>
                      <td style={{ fontWeight: 700 }}>{s.name}</td>
                      <td className="mono">{formatShortTime(s.start)} – {formatShortTime(s.end)}</td>
                      <td>
                        <span className={`badge ${s.quality === "Excellent" || s.quality === "Auspicious" || s.quality === "Gainful" ? "badge-emerald" : s.quality.includes("Neutral") ? "badge-gold" : "badge-vermilion"}`}>
                          {s.quality}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ))}
      </div>

      {/* Multi-Day Personal Muhurta Scanner */}
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title"><CalendarClock size={18} /> Personal Muhurta Scanner</h3>
            <p className="card-subtitle">Scores upcoming dates using Panchanga + your natal Janma Nakshatra (Tara Bala) & Chandra Bala</p>
          </div>
          <div className="toolbar-group" style={{ width: "auto" }}>
            <GlassDatePicker value={scanStart} onChange={setScanStart} compact ariaLabel="Muhurta Scan Start Date" />
            <select className="select" value={String(scanDays)} onChange={(e) => setScanDays(Number(e.target.value))}>
              <option value="5">5 days</option>
              <option value="7">7 days</option>
              <option value="14">14 days</option>
            </select>
            <button className="btn btn-primary btn-sm" onClick={runScan} disabled={scanning}>
              <Search size={13} /> {scanning ? "Scanning..." : "Scan Days"}
            </button>
          </div>
        </div>
        {muhurtaRes && (
          <div className="table-wrap">
            <table className="data">
              <thead><tr><th>Date</th><th>Tithi</th><th>Nakshatra</th><th>Tara Bala</th><th>Chandra</th><th>Abhijit</th><th>Rahu Kaal</th><th>Score</th></tr></thead>
              <tbody>
                {muhurtaRes.days.map((d: any) => (
                  <tr key={d.date}>
                    <td className="mono"><strong>{d.date}</strong> <span style={{ color: "var(--text-faint)" }}>{d.weekday.slice(0, 3)}</span></td>
                    <td>{d.tithi}</td>
                    <td>{d.nakshatra}</td>
                    <td>{d.tara_bala || "—"}</td>
                    <td>{d.chandra_bala_ok === null ? "—" : d.chandra_bala_ok ? <span className="badge badge-emerald">Good</span> : <span className="badge badge-vermilion">Avoid</span>}</td>
                    <td className="mono">{formatShortTime(d.abhijit_muhurta.start)}–{formatShortTime(d.abhijit_muhurta.end)}</td>
                    <td className="mono">{formatShortTime(d.rahu_kaal.start)}–{formatShortTime(d.rahu_kaal.end)}</td>
                    <td>
                      <span className={`badge ${d.score >= 75 ? "badge-emerald" : d.score >= 55 ? "badge-gold" : "badge-vermilion"} mono`}>
                        {d.score}/100 · {d.rating}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Planetary Horas */}
      <div className="card">
        <h3 className="card-title" style={{ marginBottom: 10 }}>24 Planetary Horas (Chaldean Order)</h3>
        <div className="grid-6">
          {panchanga.horas.map((h: any) => (
            <div key={h.index} className="stat-tile" style={{ padding: "7px 10px" }}>
              <div className="stat-label">{h.period} #{h.index}</div>
              <div style={{ fontWeight: 700, fontSize: "0.86rem" }}>{h.lord}</div>
              <div className="stat-sub mono">{formatShortTime(h.start)}–{formatShortTime(h.end)}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
