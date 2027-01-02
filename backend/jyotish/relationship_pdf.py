"""Self-contained Relationship Dossier PDF Renderer (Kundali Milan, Synastry Overlay & Combined).

Renders completely uncollapsed, offline-readable vector PDFs using fpdf2:
- Page 1: Dual Birth Profile cards + Executive Synthesis + Reference Guide to Terms
- Astrologer Verification Block: side-by-side D1 & D9 vector charts + comparative planetary table
- Kundali Milan: all 8 Ashtakoota Kootas expanded, Manglik + Bhanga pass/fail, planet-by-planet
  Papa Samyam, Nadi/Bhakoot/Rajju/Vedha, Jaimini/D9/UL-2nd, 5-year Dasha & Sade Sati sync, 10 Poruthams
- Synastry Overlay: vector Dual-Ring Orrery, 6 Dimensions with drivers, Inter-Chart Planetary Yogas,
  Mutual Life-Domain Impact Matrix (A→B & B→A), BOTH House Overlay directions, unfiltered Aspect Table,
  Vedic Graha Drishti table, Tara-Bala cross-check, Composite Midpoints, Key Alignment Conversations
"""

from __future__ import annotations

import math
from typing import Any, Callable, Dict, List

AMBER = (146, 68, 12)
CREAM = (248, 244, 236)
CREAM_SOFT = (252, 250, 245)
GOLD = (140, 86, 5)
GOLD_LIGHT = (232, 214, 178)
INK = (24, 29, 44)
MUTED = (76, 84, 104)
NAVY = (20, 34, 67)
RULE = (212, 200, 178)
SAGE = (20, 94, 54)
WHITE = (255, 255, 255)
PLANET_SHORT = {
    "Sun": "Su", "Moon": "Mo", "Mars": "Ma", "Mercury": "Me",
    "Jupiter": "Ju", "Venus": "Ve", "Saturn": "Sa", "Rahu": "Ra",
    "Ketu": "Ke", "Ascendant": "As",
}
SIGN_ABBR = ["Ar", "Ta", "Ge", "Cn", "Le", "Vi", "Li", "Sc", "Sg", "Cp", "Aq", "Pi"]

RELATIONSHIP_GLOSSARY = [
    ("Ashtakoota", "Classical 8-factor, 36-point lunar matching framework covering rhythm, rapport, temperament & longevity symbolism."),
    ("Dosha & Bhanga", "Dosha flags a traditional friction marker; Bhanga checks classical rules that cancel or reduce it."),
    ("Papa Samyam", "Weighted balance of Mars (1.0), Saturn (1.0), Rahu (0.75), Ketu (0.75) & Sun (0.5) in sensitive houses."),
    ("Orb", "Exact degree distance from a geometric aspect angle (e.g., 0.24° is felt far more strongly than 5.50°)."),
    ("House Overlay", "Where one person's planet falls inside the other person's birth house — showing activated life domains."),
    ("Cross-Chart Yoga", "A classical planetary combination formed between both charts together (positive tailwind or friction pattern)."),
    ("Darakaraka (DK)", "Jaimini's lowest-degree planet, indicating key partnership qualities and relational expectations."),
    ("Upapada (UL)", "Jaimini Arudha of the 12th house symbolizing partnership structure; its 2nd house gauges sustenance."),
]


def _polar(cx: float, cy: float, r: float, lon_deg: float) -> tuple[float, float]:
    rad = math.radians(lon_deg - 90.0)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def _draw_synastry_orrery(pdf: Any, syn: Dict[str, Any], cx: float, cy: float, size: float) -> None:
    """Crisp vector Dual-Ring Synastry Orrery with zodiac rim, both Lagna markers & harmony/tension chords."""
    ov = syn["overlay_planets"]
    r_outer = size * 0.46
    r_sign = size * 0.39
    r_b = size * 0.32
    r_a = size * 0.22
    off = -(ov.get("asc_a") or 0) * 30.0

    # Deep observatory dial background
    pdf.set_fill_color(14, 20, 38)
    pdf.set_draw_color(*GOLD_LIGHT)
    pdf.set_line_width(0.4)
    pdf.circle(cx, cy, r_outer + 2.0, "DF")

    # Zodiac spokes & labels
    pdf.set_draw_color(68, 78, 108)
    pdf.set_line_width(0.2)
    for i in range(12):
        ang = i * 30.0 + off
        x1, y1 = _polar(cx, cy, r_sign, ang)
        x2, y2 = _polar(cx, cy, r_outer, ang)
        pdf.line(x1, y1, x2, y2)
        lx, ly = _polar(cx, cy, (r_outer + r_sign) / 2.0, ang + 15.0)
        pdf.set_xy(lx - 4, ly - 1.8)
        pdf.set_font(pdf.base_font, "B", 6.2)
        pdf.set_text_color(230, 198, 122)
        pdf.cell(8, 3.6, SIGN_ABBR[i], align="C")

    # Inner rings
    pdf.set_draw_color(205, 168, 92)
    pdf.set_line_width(0.25)
    pdf.circle(cx, cy, r_b, "D")
    pdf.set_draw_color(148, 168, 210)
    pdf.circle(cx, cy, r_a, "D")

    # Aspect chords (top 18 tightest)
    for asp in (syn.get("synastry_aspects") or [])[:18]:
        ax, ay = _polar(cx, cy, r_a, asp["lon_a"] + off)
        bx, by = _polar(cx, cy, r_b, asp["lon_b"] + off)
        if asp["nature"] == "harmony":
            pdf.set_draw_color(52, 186, 128)
        else:
            pdf.set_draw_color(224, 146, 56)
        pdf.set_line_width(0.45 if asp["orb"] <= 2.0 else 0.22)
        pdf.line(ax, ay, bx, by)

    # Person A solid nodes
    for p, pd in (ov.get("a") or {}).items():
        px, py = _polar(cx, cy, r_a, pd["lon"] + off)
        pdf.set_fill_color(38, 66, 128)
        pdf.set_draw_color(248, 244, 236)
        pdf.set_line_width(0.25)
        pdf.circle(px, py, 2.5, "DF")
        pdf.set_xy(px - 3, py - 1.4)
        pdf.set_font(pdf.base_font, "B", 4.8)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(6, 2.8, PLANET_SHORT.get(p, p[:2]), align="C")

    # Person B ringed nodes
    for p, pd in (ov.get("b") or {}).items():
        px, py = _polar(cx, cy, r_b, pd["lon"] + off)
        pdf.set_fill_color(14, 20, 38)
        pdf.set_draw_color(230, 194, 110)
        pdf.set_line_width(0.42)
        pdf.circle(px, py, 2.5, "DF")
        pdf.set_xy(px - 3, py - 1.4)
        pdf.set_font(pdf.base_font, "B", 4.8)
        pdf.set_text_color(244, 214, 138)
        pdf.cell(6, 2.8, PLANET_SHORT.get(p, p[:2]), align="C")

    # Lagna markers drawn on top so chords never hide AsA / AsB
    if ov.get("asc_a_known") and ov.get("asc_a_lon") is not None:
        lx, ly = _polar(cx, cy, r_a - 5.2, ov["asc_a_lon"] + off)
        pdf.set_fill_color(230, 194, 110)
        pdf.circle(lx, ly, 1.7, "F")
        pdf.set_xy(lx - 4.5, ly + 1.8)
        pdf.set_font(pdf.base_font, "B", 4.6)
        pdf.set_text_color(246, 224, 160)
        pdf.cell(9, 2.4, "AsA", align="C")
    if ov.get("asc_b_known") and ov.get("asc_b_lon") is not None:
        lx, ly = _polar(cx, cy, r_b + 4.8, ov["asc_b_lon"] + off)
        pdf.set_fill_color(120, 190, 240)
        pdf.circle(lx, ly, 1.7, "F")
        pdf.set_xy(lx - 4.5, ly - 4.2)
        pdf.set_font(pdf.base_font, "B", 4.6)
        pdf.set_text_color(180, 220, 250)
        pdf.cell(9, 2.4, "AsB", align="C")

    # Center hub
    pdf.set_fill_color(10, 15, 28)
    pdf.set_draw_color(214, 178, 108)
    pdf.set_line_width(0.3)
    pdf.circle(cx, cy, size * 0.11, "DF")
    hc = syn["aspect_counts"]["harmony"]
    tc = syn["aspect_counts"]["tension"]
    pdf.set_xy(cx - 10, cy - 3.6)
    pdf.set_font(pdf.base_font, "B", 9.0)
    pdf.set_text_color(250, 238, 206)
    pdf.cell(20, 4.2, f"{hc} : {tc}", align="C")
    pdf.set_xy(cx - 10, cy + 1.0)
    pdf.set_font(pdf.base_font, "", 4.8)
    pdf.set_text_color(186, 198, 224)
    pdf.cell(20, 2.6, "FLOW : EDGE", align="C")


def _dual_profile_cards(pdf: Any, syn: Dict[str, Any]) -> None:
    prof_a = syn["profiles"]["a"]
    prof_b = syn["profiles"]["b"]
    y0 = pdf.get_y()
    card_w = 89.0
    card_h = 56.0
    if y0 + card_h > 274:
        pdf.add_page()
        y0 = pdf.get_y()

    for idx, prof in enumerate((prof_a, prof_b)):
        x = 14 + idx * 93.0
        pdf.set_fill_color(*CREAM_SOFT)
        pdf.set_draw_color(*GOLD_LIGHT)
        pdf.set_line_width(0.35)
        pdf.rect(x, y0, card_w, card_h, "DF")
        pdf.set_fill_color(*NAVY if idx == 0 else GOLD)
        pdf.rect(x, y0, card_w, 7.0, "F")
        pdf.set_xy(x + 3, y0 + 1.2)
        pdf.set_font(pdf.base_font, "B", 8.5)
        pdf.set_text_color(*WHITE)
        role = "Person A" if idx == 0 else "Person B"
        g_lbl = prof.get("gender", "unspecified").title()
        g_suffix = f" ({g_lbl})" if g_lbl in ("Male", "Female") else ""
        pdf.cell(card_w - 6, 4.6, pdf._safe(f"{role}: {prof['name']}{g_suffix}")[:44])
        lines = [
            ("Birth", prof["input_local"] + ("" if prof["birth_time_known"] else " (Time Unknown)")),
            ("Place", f"{prof['location']} ({prof['coords']})"),
            ("TZ / Ayanamsa", f"{prof['timezone']} · {prof['ayanamsa']}"),
            ("Lagna", prof["lagna"]),
            ("Moon", f"{prof['moon']} · {prof['nakshatra']}"),
            ("Traits", f"Gana {prof['gana']} · Nadi {prof['nadi']}"),
            ("Yoni", prof["yoni"]),
            ("Active Dasha", prof["active_dasha"]),
        ]
        ly = y0 + 9.0
        for k, v in lines:
            pdf.set_xy(x + 2.8, ly)
            pdf.set_font(pdf.base_font, "B", 6.2)
            pdf.set_text_color(*GOLD)
            pdf.cell(20, 4.3, pdf._safe(k))
            pdf.set_font(pdf.base_font, "", 6.4)
            pdf.set_text_color(*INK)
            pdf.cell(card_w - 25, 4.3, pdf._safe(v)[:46])
            ly += 5.6
    pdf.set_y(y0 + card_h + 3.5)


def render_relationship_pdf(
    pdf: Any,
    syn: Dict[str, Any],
    *,
    scope: str,  # "milan" | "synastry" | "relationship_dossier" | "complete"
    chart_style: str,
    include_charts: bool,
    include_tables: bool,
    draw_vedic_chart: Callable[..., None],
    gen_ts: str,
) -> None:
    """Render full uncollapsed relationship analysis sections onto `pdf`."""
    want_milan = scope in ("milan", "relationship_dossier", "complete")
    want_syn = scope in ("synastry", "relationship_dossier", "complete")
    lbl_a = syn["labels"]["a"]
    lbl_b = syn["labels"]["b"]
    mode = syn.get("mode", "romance")
    mode_lbl = syn.get("mode_label", mode.title())
    is_romance_lens = mode == "romance" or want_milan

    title_map = {
        "milan": "Kundali Milan — Traditional Compatibility Report",
        "synastry": f"Synastry Overlay Report ({mode_lbl} Lens)",
        "relationship_dossier": f"Combined Relationship Dossier ({mode_lbl} Lens)",
        "complete": f"Kundali Milan & Synastry Analysis ({mode_lbl} Lens)",
    }
    pdf.section_heading(title_map.get(scope, title_map["relationship_dossier"]), f"{lbl_a} × {lbl_b}  ·  Generated {gen_ts}  ·  {chart_style.title()} Indian Charts")

    # ── Page 1: Dual Birth Profile Cards + Executive Synthesis + Reference Glossary
    _dual_profile_cards(pdf, syn)

    sc_head = (
        f"Ashtakoota Score: {syn['total_score']} / 36 ({syn['verdict']})  ·  Dashakoota: {syn['poruthams_matched']}/10 ({syn.get('essential_poruthams_matched', 0)}/5 Essential)"
        if want_milan
        else f"Inter-Chart Aspect Balance: {syn['aspect_counts']['harmony']} Supportive / {syn['aspect_counts']['tension']} Friction ({mode_lbl} Lens)"
    )
    pdf.callout(
        sc_head,
        f"Core Alignment & Strengths: {syn['summary_cards']['click']}\n"
        f"Friction Points & Risk Dynamics: {syn['summary_cards']['patience']}\n"
        f"Practical Alignment Strategy: {syn['summary_cards']['thrive']}",
        accent=SAGE if syn["total_score"] >= 24 else GOLD,
    )

    if scope != "complete":
        pdf.section_heading("Reference Guide to Terms", "Plain-language definitions so both everyday readers and astrologers can verify every metric")
        pdf.data_table(["Term", "Meaning"], [[t, m] for t, m in RELATIONSHIP_GLOSSARY], [38, 144], font_size=6.8)

    # ── Astrologer Verification Block (Side-by-side D1 & D9 + Comparative Table on ONE clean page)
    if scope in ("milan", "synastry", "relationship_dossier") and include_charts:
        pdf.add_page()
        pdf.section_heading("Astrologer Verification Block — D1 & D9 Charts", f"Rendered in {chart_style.title()} Indian style directly from Swiss Ephemeris 3 (DE441) sidereal longitudes")
        for prof in (syn["profiles"]["a"], syn["profiles"]["b"]):
            y_ch = pdf.get_y()
            if y_ch + 74 > 274:
                pdf.add_page()
                y_ch = pdf.get_y()
            draw_vedic_chart(
                pdf, 24, y_ch, 64, f"{prof['name'][:22]} — D1 Rashi",
                prof["lagna"], prof["lagna_sign_id"], prof["d1_placements"], style=chart_style,
            )
            if prof["birth_time_known"] and prof["d9_placements"]:
                draw_vedic_chart(
                    pdf, 120, y_ch, 64, f"{prof['name'][:22]} — D9 Navamsa",
                    f"D9 Asc: {prof['d9_placements'].get('Ascendant', {}).get('sign', '—')}",
                    prof["d9_asc_sign_id"], prof["d9_placements"], style=chart_style,
                )
            else:
                pdf.set_xy(120, y_ch + 30)
                pdf.set_font(pdf.base_font, "", 8.0)
                pdf.set_text_color(*MUTED)
                pdf.multi_cell(64, 4.5, "D9 Navamsa withheld — exact birth time unknown (Moon-only matching).", align="L")
            pdf.set_y(y_ch + 76)

        if include_tables:
            ta = {r["planet"]: r for r in syn["profiles"]["a"]["table"]}
            tb = {r["planet"]: r for r in syn["profiles"]["b"]["table"]}
            planets_order = ["Ascendant", "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
            comp_rows = []
            for p in planets_order:
                ra, rb = ta.get(p), tb.get(p)
                if not ra and not rb:
                    continue
                fa = f"{ra['sign']} {ra['dms']} · {ra['nakshatra']}{' (R)' if ra['rx'] else ''} · {ra['house']} · D9 {ra['d9_sign']}" if ra else "Time Unknown"
                fb = f"{rb['sign']} {rb['dms']} · {rb['nakshatra']}{' (R)' if rb['rx'] else ''} · {rb['house']} · D9 {rb['d9_sign']}" if rb else "Time Unknown"
                comp_rows.append([p, fa, fb])
            pdf.section_heading("Comparative Planetary Positions", "Side-by-side sidereal longitudes, Nakshatra Padas, houses & D9 Navamsa signs")
            pdf.data_table(["Body", f"{lbl_a[:26]}", f"{lbl_b[:26]}"], comp_rows, [22, 80, 80], font_size=6.1)

    # ── KUNDALI MILAN SECTION (UNCOLLAPSED) ─────────────────────────────────
    if want_milan:
        pdf.add_page()
        dr = syn.get("directional_roles") or {}
        pdf.section_heading(
            "Ashtakoota Guna Milan — All 8 Factors Expanded",
            dr.get("note", f"Total: {syn['total_score']}/36 · Traditional lunar compatibility rules"),
        )
        k_rows = [
            [
                f"{k['koota']} ({k['score']}/{k['max']})\n{k.get('status', '')}",
                f"{k['a']} vs {k['b']}",
                k.get("plain_meaning", k["note"]),
                f"{k.get('interpretation', k['note'])}"
                + (f"\nNote: {k['rule_diff_note']}" if k.get("rule_diff_note") else "")
                + (f"\nTip: {k['action_tip']}" if k.get("action_tip") else ""),
            ]
            for k in syn["ashtakoota"]
        ]
        pdf.data_table(["Koota & Status", "Pair Factors (A vs B)", "What It Measures", "Pair Result & Guidance"], k_rows, [28, 34, 48, 72], font_size=6.2)

        # Manglik + Explicit Bhanga Pass/Fail Audit
        ds = syn["dosha_summary"]
        ma, mb = ds["manglik_refs_a"], ds["manglik_refs_b"]
        pdf.section_heading("Manglik (Kuja) Dosha, Bhanga & Papa Samyam Audit", "Evaluated uniformly across Lagna, Moon & Venus references with explicit pass/fail rules")
        pdf.callout(f"Reconciled Verdict: {lbl_a} — {ds['kuja_a']}  |  {lbl_b} — {ds['kuja_b']}", ds["kuja_balance"], accent=SAGE if ds.get("kuja_mutual_cancelled") else GOLD)
        ref_rows = [
            ["From Lagna", f"H{ma['from_lagna_house']} ({'Active' if ma['from_lagna_active'] else 'Clear'})" if ma["has_lagna"] else "Time unknown", f"H{mb['from_lagna_house']} ({'Active' if mb['from_lagna_active'] else 'Clear'})" if mb["has_lagna"] else "Time unknown"],
            ["From Moon", f"H{ma['from_moon_house']} ({'Active' if ma['from_moon_active'] else 'Clear'})", f"H{mb['from_moon_house']} ({'Active' if mb['from_moon_active'] else 'Clear'})"],
            ["From Venus", f"H{ma['from_venus_house']} ({'Active' if ma['from_venus_active'] else 'Clear'})", f"H{mb['from_venus_house']} ({'Active' if mb['from_venus_active'] else 'Clear'})"],
            ["Papa Samyam (Lagna+Moon)", str(ma["papa_samyam"]), str(mb["papa_samyam"])],
            ["Papa Samyam (incl. Venus)", str(ma.get("papa_samyam_all3", ma["papa_samyam"])), str(mb.get("papa_samyam_all3", mb["papa_samyam"]))],
        ]
        pdf.data_table(["Reference", lbl_a[:28], lbl_b[:28]], ref_rows, [54, 64, 64], font_size=6.7)

        bh_rows = []
        for idx, ra in enumerate(ma.get("bhanga_rules") or []):
            rb = (mb.get("bhanga_rules") or [])[idx] if idx < len(mb.get("bhanga_rules") or []) else None
            bh_rows.append([
                ra["rule"],
                f"{'PASS' if ra['passed'] else 'No'} — {ra['detail']}",
                f"{'PASS' if rb['passed'] else 'No'} — {rb['detail']}" if rb else "—",
            ])
        if bh_rows:
            pdf.data_table(["Bhanga Cancellation Rule", lbl_a[:28], lbl_b[:28]], bh_rows, [46, 68, 68], font_size=6.2)

        # Planet-by-Planet Papa Samyam Table
        papa_rows = []
        pa_map = {r["planet"]: r for r in ma.get("papa_rows") or []}
        pb_map = {r["planet"]: r for r in mb.get("papa_rows") or []}
        for pl in ("Mars", "Saturn", "Rahu", "Ketu", "Sun"):
            ra, rb = pa_map.get(pl, {}), pb_map.get(pl, {})
            papa_rows.append([
                f"{pl} ({ra.get('base_weight', 0)})",
                f"L:{ra.get('lagna_weight', 0)} M:{ra.get('moon_weight', 0)} V:{ra.get('venus_weight', 0)} = {ra.get('row_total', 0)}",
                f"L:{rb.get('lagna_weight', 0)} M:{rb.get('moon_weight', 0)} V:{rb.get('venus_weight', 0)} = {rb.get('row_total', 0)}",
            ])
        pdf.data_table(["Planet (Weight)", f"{lbl_a[:20]} (L/M/V)", f"{lbl_b[:20]} (L/M/V)"], papa_rows, [38, 72, 72], font_size=6.6)

        # Nadi / Bhakoot / Rajju / Vedha quick summary
        pdf.data_table(
            ["Check", "Status", "Explanation"],
            [
                ["Nadi", "Clear" if not ds["nadi_dosha"] else ("Mitigated" if ds["nadi_cancellation"] else "Review"), ds["nadi_cancellation"] or ("Different Nadis — favored." if not ds["nadi_dosha"] else "Same Nadi — symbolic only, not a medical verdict.")],
                ["Bhakoot", "Clear" if not ds["bhakoot_dosha"] else ("Cancelled" if ds["bhakoot_cancellation"] else "Review"), ds["bhakoot_cancellation"] or ("Constructive lunar axis." if not ds["bhakoot_dosha"] else "Divergent lunar axis; align daily routines early.")],
                ["Rajju & Vedha", "Both Clear" if not ds["same_rajju"] and not ds["vedha_present"] else "Review", f"Rajju: {'Same group' if ds['same_rajju'] else 'Different groups (clear)'} · Vedha: {'Present' if ds['vedha_present'] else 'None'}"],
            ],
            [30, 26, 126], font_size=6.6,
        )

        # Jaimini, D9 & UL 2nd Mirror
        d9c = syn.get("d9_check") or {}
        jm = syn.get("jaimini_mirror") or {}
        if d9c.get("available"):
            ul2_a = jm.get("ul_a_2nd") or {}
            ul2_b = jm.get("ul_b_2nd") or {}
            pdf.callout(
                "Jaimini & D9 Marriage Mirror",
                f"D9 Asc: {d9c['d9_asc_pair']}  ·  D9 Venus: {d9c['venus_a']} ({d9c.get('venus_a_dignity', '')}) × {d9c['venus_b']} ({d9c.get('venus_b_dignity', '')})\n"
                f"D9 Jupiter: {d9c.get('jupiter_a', '—')} ({d9c.get('jupiter_a_dignity', '')}) × {d9c.get('jupiter_b', '—')} ({d9c.get('jupiter_b_dignity', '')})  ·  7th Lords: {d9c['seventh_lords']}\n"
                + (f"{jm.get('ul_axis_note', '')}  ·  2nd from UL: {lbl_a} {ul2_a.get('sign', '—')} ({ul2_a.get('lord', '—')}) / {lbl_b} {ul2_b.get('sign', '—')} ({ul2_b.get('lord', '—')})\n" if jm.get("available") else "")
                + (f"{jm['spouse_karaka_a']['summary']}\n{jm['spouse_karaka_b']['summary']}\n" if jm.get("spouse_karaka_a") and jm.get("spouse_karaka_b") else "")
                + ("\n".join(jm.get("notes") or [])),
                accent=NAVY,
            )

        # 5-Year Dasha & Sade Sati Sync Table
        dsync = syn.get("dasha_sync") or {}
        if dsync.get("available") and dsync.get("timeline_5y"):
            pdf.section_heading("5-Year Dual-Track Vimshottari Dasha & Sade Sati Sync", dsync.get("sync_note", ""))
            d_rows = [
                [
                    b["label"],
                    f"{b['a_period']} ({b['a_season']})" + (f" · {b['sade_sati_a']}" if b.get("sade_sati_a") else ""),
                    f"{b['b_period']} ({b['b_season']})" + (f" · {b['sade_sati_b']}" if b.get("sade_sati_b") else ""),
                    b["sync_tag"] + (" [Sade Sati Overlap]" if b.get("sade_sati_overlap") else ""),
                ]
                for b in dsync["timeline_5y"]
            ]
            pdf.data_table(["Window", f"{lbl_a[:22]}", f"{lbl_b[:22]}", "Sync Status"], d_rows, [22, 58, 58, 44], font_size=6.3)

        # All 10 South Indian Dashakoota Poruthams (always start cleanly on fresh page if near bottom)
        if pdf.get_y() > 165:
            pdf.add_page()
        pdf.section_heading(f"South Indian Dashakoota — {syn['poruthams_matched']}/10 Poruthams ({syn.get('essential_poruthams_matched', 0)}/5 Essential)", "Essential Poruthams (Dina, Gana, Yoni, Rashi, Rajju) are explicitly marked")
        p_rows = [
            [
                f"{p['name']}" + (" [Essential]" if p.get("essential") else ""),
                "Supportive" if p["match"] else "Review",
                p["detail"],
                p.get("explanation", ""),
            ]
            for p in syn["dashakoota"]
        ]
        pdf.data_table(["Porutham", "Status", "Detail", "Explanation"], p_rows, [44, 22, 42, 74], font_size=6.2)

    # ── SYNASTRY OVERLAY SECTION (UNCOLLAPSED) ──────────────────────────────
    if want_syn:
        pdf.add_page()
        pdf.section_heading(f"Synastry Overlay — Dual-Ring Orrery & 6 Dimensions ({mode_lbl})", "Outer ringed nodes = Person B · Inner solid nodes = Person A · Emerald = Supportive · Amber = Friction")
        y_or = pdf.get_y()
        if y_or + 98 > 274:
            pdf.add_page()
            y_or = pdf.get_y()
        _draw_synastry_orrery(pdf, syn, 56, y_or + 44, 86)

        # 6 Relationship Dimensions + exact drivers beside the Orrery
        dy = y_or + 2
        for dim in syn.get("relationship_dimensions") or []:
            pdf.set_xy(106, dy)
            pdf.set_font(pdf.base_font, "B", 7.4)
            pdf.set_text_color(*NAVY)
            pdf.cell(68, 4.0, pdf._safe(dim["label"]))
            pdf.set_font(pdf.base_font, "B", 7.4)
            pdf.set_text_color(*(SAGE if dim["score"] >= 72 else GOLD))
            pdf.cell(20, 4.0, f"{dim['score']}/100", align="R")
            pdf.set_fill_color(*CREAM)
            pdf.rect(106, dy + 4.3, 88, 2.3, "F")
            pdf.set_fill_color(*(SAGE if dim["score"] >= 72 else GOLD))
            pdf.rect(106, dy + 4.3, 88 * (dim["score"] / 100.0), 2.3, "F")
            drv_txt = " · ".join(f"{d['label']} ({d['impact']})" for d in (dim.get("drivers") or [])[:3])
            pdf.set_xy(106, dy + 7.2)
            pdf.set_font(pdf.base_font, "", 5.5)
            pdf.set_text_color(*MUTED)
            pdf.multi_cell(88, 2.8, pdf._safe(drv_txt[:115]))
            dy += 14.5
        pdf.set_y(max(y_or + 92, dy + 3))

        # Inter-Chart Planetary Yogas & Pressure Patterns
        iy = syn.get("interchart_yogas") or []
        if iy:
            pdf.section_heading("Inter-Chart Planetary Yogas & Pressure Patterns", "Cross-chart combinations showing positive amplification, mixed catalysts & challenging patterns")
            y_rows = [
                [
                    f"{y['name']}\n[{y['polarity']}]",
                    y["trigger"],
                    y["impact"],
                    y.get("mitigation") or "Reinforce intentionally.",
                ]
                for y in iy
            ]
            pdf.data_table(["Combination", "Exact Planetary Trigger", "Impact", "Mitigation / Practice"], y_rows, [38, 48, 52, 44], font_size=6.2)

        # Mutual Life-Domain Impact Matrix (A->B & B->A)
        mi = syn.get("mutual_impact") or []
        if mi:
            pdf.section_heading("Mutual Life-Domain Impact Matrix (A→B & B→A)", f"Balanced positive drivers vs. watch-outs adapted to the {mode_lbl} lens")
            m_rows = [
                [
                    f"{m['domain']}\n({m['net_dynamic']})",
                    f"A→B: {m['a_to_b']}\nB→A: {m['b_to_a']}",
                    f"Positive: {m['positive']}\nWatch-Out: {m['watch_out']}",
                ]
                for m in mi
            ]
            pdf.data_table(["Life Domain", "Directional Impact", "Positive vs. Watch-Out"], m_rows, [38, 76, 68], font_size=6.0)

        # Both House Overlay Directions (Uncollapsed!)
        ho = syn.get("house_overlays") or {}
        if ho.get("b_in_a") or ho.get("a_in_b"):
            pdf.add_page()
            pdf.section_heading("House Overlays — Mutual Life-Domain Activation", "Both directions included completely (requires known birth times)")
            if ho.get("b_in_a"):
                pdf.data_table(
                    [f"{lbl_b[:14]} Planet", "House in A", "Polarity", "Interpretation"],
                    [[f"{o['planet']} ({o['sign']})", f"H{o['house']}", o.get("polarity", "—"), o["meaning"]] for o in ho["b_in_a"]],
                    [30, 18, 22, 112], font_size=6.2,
                )
            if ho.get("a_in_b"):
                pdf.data_table(
                    [f"{lbl_a[:14]} Planet", "House in B", "Polarity", "Interpretation"],
                    [[f"{o['planet']} ({o['sign']})", f"H{o['house']}", o.get("polarity", "—"), o["meaning"]] for o in ho["a_in_b"]],
                    [30, 18, 22, 112], font_size=6.2,
                )

        # Complete Unfiltered Degree Aspect Table (clean page start — keeps all aspects + Vedic Drishti + Disclaimer together!)
        if pdf.get_y() > 150:
            pdf.add_page()
        pdf.section_heading(f"Complete Inter-Chart Aspect Table ({len(syn['synastry_aspects'])} Aspects)", "Unfiltered degree/Tajika aspects sorted tightest-orb first (0.00° precision)")
        a_rows = [
            [a["planet_a"], f"{a['aspect']} ({'Support' if a['nature'] == 'harmony' else 'Edge'})", a["planet_b"], a.get("orb_str", f"{a['orb']:.2f}°"), a["meaning"]]
            for a in syn["synastry_aspects"]
        ]
        pdf.data_table([lbl_a[:16], "Aspect", lbl_b[:16], "Orb", "Relational Impact & Dynamic"], a_rows, [22, 34, 22, 16, 88], font_size=6.1)

        # Vedic Graha Drishti cross-check summary
        vd = syn.get("vedic_drishti") or []
        if vd:
            pdf.section_heading("Classical Vedic Graha Drishti Links", "Sign-based Parashari aspects (Yuti, 7th + Mars 4/8, Jupiter 5/9, Saturn 3/10)")
            vd_rows = [[v["planet_a"], v["aspect"], v["planet_b"], v.get("orb_str", f"{v['orb']:.2f}°"), v["meaning"]] for v in vd[:18]]
            pdf.data_table([lbl_a[:16], "Drishti", lbl_b[:16], "Sep", "Relational Impact & Dynamic"], vd_rows, [22, 32, 22, 16, 90], font_size=6.1)

        # Tara-Bala Cross-Check + Composite Midpoint Snapshot
        tb = syn.get("tara_bala") or {}
        comp = syn.get("composite_midpoints") or []
        if tb and comp:
            pdf.callout(
                "Bidirectional Nakshatra Tara-Bala Cross-Check",
                f"{lbl_a} → {lbl_b}: Tara #{tb['a_to_b']['count']} {tb['a_to_b']['name']} ({tb['a_to_b']['tone']})   |   "
                f"{lbl_b} → {lbl_a}: Tara #{tb['b_to_a']['count']} {tb['b_to_a']['name']} ({tb['b_to_a']['tone']})",
                accent=NAVY,
            )
            pdf.data_table(
                ["Composite Midpoint", "Sign", "Degree", "Longitude"],
                [[c["planet"], c["sign"], c["degree"], f"{c['longitude']:.2f}°"] for c in comp],
                [46, 46, 40, 50], font_size=6.6,
            )

        # Key Alignment Conversations
        cs = syn.get("conversation_starters") or []
        if cs:
            pdf.section_heading("Key Alignment Conversations", "Chart-driven discussion prompts tied directly to tightest friction markers & low-scoring Kootas")
            c_rows = []
            for idx, item in enumerate(cs, 1):
                if isinstance(item, dict):
                    c_rows.append([str(idx), item["question"], item.get("source", "")])
                else:
                    c_rows.append([str(idx), str(item), mode_lbl])
            pdf.data_table(["#", "Question to Align On", "Source Trigger"], c_rows, [10, 128, 44], font_size=6.6)

    # Disclaimer strip
    disc = syn["disclaimer"]
    if not is_romance_lens:
        disc = "Relationship dynamics reflect traditional Jyotish symbolism alongside practical communication habits — never a deterministic prediction."
    pdf.callout("Traditional Perspective vs. Science", disc, accent=AMBER)
