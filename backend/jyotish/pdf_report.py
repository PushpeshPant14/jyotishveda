"""Professional Vector PDF, JSON, and CSV Reporting Engine for JyotishVeda.

Built with fpdf2 + uharfbuzz for crisp multi-page layouts, genuine Devanagari
(Hindi & Sanskrit) Unicode text shaping, vector North/South/East Indian charts,
Shadbala & SAV bar charts, cover page, table of contents, and running headers/footers.
Works identically on Windows and Linux Docker without GTK/WeasyPrint dependencies.
"""

from __future__ import annotations

import csv
import io
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from fpdf import FPDF

from .constants import SEVEN_PLANETS, SIGN_NAMES

SIGN_ABBR = ["Ar", "Ta", "Ge", "Cn", "Le", "Vi", "Li", "Sc", "Sg", "Cp", "Aq", "Pi"]

# Brand Palette (Cream, Navy & Gold Observatory Identity)
NAVY = (20, 34, 67)
GOLD = (140, 86, 5)
GOLD_LIGHT = (232, 214, 178)
CREAM = (248, 244, 236)
CREAM_SOFT = (252, 250, 245)
INK = (24, 29, 44)
MUTED = (76, 84, 104)
SAGE = (20, 94, 54)
AMBER = (146, 68, 12)
RULE = (212, 200, 178)
WHITE = (255, 255, 255)

PLANET_SHORT = {
    "Sun": "Su", "Moon": "Mo", "Mars": "Ma", "Mercury": "Me",
    "Jupiter": "Ju", "Venus": "Ve", "Saturn": "Sa", "Rahu": "Ra",
    "Ketu": "Ke", "Ascendant": "As",
}

FONTS_DIR = Path(__file__).resolve().parent.parent / "data" / "fonts"

# Bilingual Labels (English + Hindi)
LABELS: Dict[str, Dict[str, str]] = {
    "en": {
        "brand": "JyotishVeda",
        "subtitle": "Vedic Astrology Observatory — Verified Ephemeris Report",
        "cover_note": "Computed deterministically with Swiss Ephemeris 3 (DE441). Zero LLM math.",
        "toc": "Contents",
        "generated": "Generated",
        "birth_profile": "Birth Profile & Calculation Methodology",
        "overview": "Executive Summary & Life-Domain Scorecards",
        "birth_chart": "Birth Charts (D1 Rashi & D9 Navamsa)",
        "planetary_positions": "Planetary Positions & States",
        "nakshatra": "Nakshatra & Lunar Profile",
        "strength": "Shadbala & Sarvashtakavarga (SAV 337)",
        "yogas": "Classical Yogas & Doshas",
        "dashas": "Vimshottari & Multi-System Dashas",
        "today": "Today's Cosmic Weather & Smart Muhurta",
        "panchanga": "Birth / Reference Panchanga & Muhurta",
        "yearahead": "Year Ahead — Solar Return (Varshaphala)",
        "vargas": "Shodashvarga Divisional Charts (D1–D60)",
        "jaimini": "Jaimini Sutras (Karakas & Arudha Padas)",
        "kp": "KP System (Placidus Cusps & 249 Sub-Lords)",
        "traditions": "Bhrigu Nadi & Lal Kitab",
        "gochara": "Transits (Gochara) & Horary",
        "synastry": "Kundali Milan & Synastry Analysis",
        "playbook": "Remedies, Do's/Don'ts, Wealth & Career Playbook",
        "readings": "Grounded Classical Interpretations",
        "ai_conversation": "AI Assistant Conversation & Grounded Notes",
        "glossary": "Beginner's Astrology Glossary",
        "references": "Classical References & Limitations",
        "disclaimer": (
            "Disclaimer: Astrology is a traditional cultural and reflective framework, not a substitute "
            "for medical, legal, financial, or psychological advice. Planetary positions use Swiss Ephemeris 3 "
            "(DE441, Astrodienst AG; AGPL-3.0). Verify exact birth times for house-level readings."
        ),
        "page": "Page",
        "of": "of",
    },
    "hi": {
        "brand": "ज्योतिषवेद (JyotishVeda)",
        "subtitle": "वैदिक ज्योतिष वेधशाला — सत्यापित पंचांग एवं कुंडली रिपोर्ट",
        "cover_note": "यह रिपोर्ट स्विस एफेमेरिस 3 (DE441) द्वारा पूर्णतः गणितीय रूप से तैयार की गई है।",
        "toc": "विषय सूची (Contents)",
        "generated": "रिपोर्ट तिथि",
        "birth_profile": "जन्म विवरण एवं गणना पद्धति",
        "overview": "मुख्य सारांश एवं जीवन क्षेत्र मूल्यांकन",
        "birth_chart": "जन्म कुंडली (D1 लग्न एवं D9 नवमांश)",
        "planetary_positions": "ग्रह स्थिति एवं बल विवरण",
        "nakshatra": "नक्षत्र एवं चंद्र परिचय",
        "strength": "षड्बल एवं सर्वाष्टकवर्ग (SAV 337)",
        "yogas": "प्रमुख योग एवं दोष विश्लेषण",
        "dashas": "विंशोत्तरी एवं अन्य दशा प्रणाली",
        "today": "आज का गोचर एवं शुभ मुहूर्त",
        "panchanga": "पंचांग एवं मुहूर्त विवरण",
        "yearahead": "वर्षफल (ताजिक सौर वर्ष कुंडली)",
        "vargas": "षोडशवर्ग कुंडलियाँ (D1–D60)",
        "jaimini": "जैमिनी सूत्र (चर कारक एवं आरूढ़ पद)",
        "kp": "केपी पद्धति (KP System)",
        "traditions": "भृगु नाड़ी एवं लाल किताब",
        "gochara": "गोचर एवं प्रश्न विश्लेषण",
        "synastry": "कुंडली मिलान एवं अनुकूलता",
        "playbook": "उपाय, कार्य-नीति, धन एवं करियर मार्गदर्शिका",
        "readings": "शास्त्रीय फलित एवं व्याख्या",
        "ai_conversation": "एआई ज्योतिष संवाद एवं टिप्पणियाँ",
        "glossary": "सरल ज्योतिष शब्दावली",
        "references": "संदर्भ ग्रंथ एवं सीमाएँ",
        "disclaimer": (
            "अस्वीकरण: ज्योतिष एक पारंपरिक सांस्कृतिक एवं चिंतनशील पद्धति है — यह चिकित्सकीय, कानूनी, "
            "वित्तीय या मनोवैज्ञानिक सलाह का विकल्प नहीं है। ग्रह गणना स्विस एफेमेरिस 3 (DE441) पर आधारित है।"
        ),
        "page": "पृष्ठ",
        "of": "/",
    },
}

MODULE_TITLES = {
    "complete": "Complete JyotishVeda Report",
    "overview": "Overview & Life Scorecards",
    "birth_chart": "Birth Charts (D1 & D9)",
    "planetary_positions": "Planetary Positions Table",
    "nakshatra": "Nakshatra Profile",
    "today": "Today's Weather & Muhurta",
    "dashas": "Dashas & Timing Report",
    "yearahead": "Year Ahead (Varshaphala)",
    "panchanga": "Panchanga & Muhurta",
    "vargas": "Shodashvarga (D1–D60)",
    "strength": "Shadbala & Ashtakavarga",
    "jaimini": "Jaimini Sutras",
    "kp": "KP System Report",
    "yogas": "Yogas & Doshas Report",
    "traditions": "Nadi, Tajika & Lal Kitab",
    "gochara": "Gochara & Transits",
    "milan": "Kundali Milan Report",
    "synastry": "Synastry Overlay Report",
    "relationship_dossier": "Combined Relationship Dossier",
    "playbook": "Remedies & Life Playbook",
    "readings": "Grounded Readings",
    "ai_conversation": "AI Conversation Export",
    "glossary": "Astrology Glossary",
}

PDF_GLOSSARY: List[tuple[str, str, str]] = [
    ("Lagna (लग्न)", "The zodiac sign rising on the eastern horizon at your exact birth minute; defines all 12 houses.", "जन्म के समय पूर्व क्षितिज पर उदय होने वाली राशि, जो जीवन के 12 भावों की दिशा तय करती है।"),
    ("Rashi (राशि)", "One of 12 zodiac signs (30° each) in the sidereal sky; Moon Rashi reflects emotional style.", "आकाश के 12 राशि खंड (प्रत्येक 30°); चंद्र राशि मन और भावनाओं के स्वभाव को दर्शाती है।"),
    ("Nakshatra (नक्षत्र)", "One of 27 lunar star mansions (13°20' each) giving finer nuance beyond zodiac sign.", "27 चंद्र तारामंडल जो राशि से भी सूक्ष्म मानसिक और व्यावहारिक प्रवृत्ति बताते हैं।"),
    ("Pada (पाद)", "One of four 3°20' quarters inside each Nakshatra; maps directly to D9 Navamsa.", "प्रत्येक नक्षत्र के चार चरण (3°20'), जो नवमांश (D9) कुंडली बनाते हैं।"),
    ("Bhava (भाव)", "One of the 12 life domains (self, wealth, career, partnerships, health, learning).", "कुंडली के 12 भाव जो धन, करियर, विवाह, स्वास्थ्य और ज्ञान जैसे क्षेत्रों का प्रतिनिधित्व करते हैं।"),
    ("Ayanamsa (अयनांश)", "The precession angle between tropical (seasonal) and sidereal (star-based) zodiacs.", "सायन और निरयण (तारों आधारित) राशियों के बीच का कोणीय अंतर; मानक: लाहिड़ी/चित्रापक्ष।"),
    ("Shadbala (षड्बल)", "Six-fold classical planetary strength score in Rupas compared against a BPHS minimum.", "ग्रहों की छह प्रकार की शक्ति का योग (रूप में), जिसकी तुलना न्यूनतम मानक से की जाती है।"),
    ("SAV / BAV (अष्टकवर्ग)", "Collective planetary support points per sign; SAV always sums strictly to 337.", "प्रत्येक राशि में ग्रहों का सामूहिक सहयोग स्कोर; सर्वाष्टकवर्ग का कुल योग सदैव 337 होता है।"),
    ("Vimshottari Dasha (विंशोत्तरी)", "120-year lunar timing cycle split into Mahadasha, Antardasha & Pratyantardasha.", "चंद्र नक्षत्र आधारित 120 वर्षीय समय चक्र (महादशा, अंतर्दशा, प्रत्यंतरदशा)।"),
    ("Graha Drishti (ग्रह दृष्टि)", "Planetary gaze/aspect casting influence onto other houses and planets.", "ग्रहों का अन्य भावों और ग्रहों पर पड़ने वाला प्रभावशाली अवलोकन।"),
    ("Navamsa (नवमांश D9)", "Key 9th divisional chart examining inner strength, dharma, and partnerships.", "धर्म, आंतरिक शक्ति और विवाह/साझेदारी देखने हेतु प्रमुख वर्ग कुंडली (D9)।"),
    ("Yogas & Doshas (योग/दोष)", "Classical planetary combinations indicating strengths or friction points with cancellations.", "ग्रहों के विशिष्ट संयोजन जो क्षमताएँ (योग) या ध्यान देने योग्य चुनौतियाँ (दोष) दर्शाते हैं।"),
    ("Manglik / Kuja (मांगलिक)", "Mars placement in specific houses from Lagna/Moon/Venus; always review cancellations.", "मंगल की विशेष भाव स्थिति; इसे सदैव भंग (निरस्तीकरण) नियमों के साथ देखना चाहिए।"),
    ("Rahu & Ketu (राहु/केतु)", "Lunar nodal points always 180° apart symbolizing ambition (Rahu) and focus/detachment (Ketu).", "सदैव 180° विपरीत छाया बिंदु; राहु महत्वाकांक्षा और केतु गहन विवेक/वैराग्य दर्शाता है।"),
    ("Retrograde / Combust (वक्री/अस्त)", "Apparent backward motion (speed < 0) or proximity within a planet's classical solar orb.", "वक्री: पृथ्वी से उल्टी दिखने वाली गति; अस्त: सूर्य के अत्यधिक निकट स्थिति।"),
]


class JyotishPDF(FPDF):
    """Custom FPDF subclass with Cream/Navy/Gold branding and HarfBuzz Hindi/Sanskrit shaping."""

    def __init__(self, lang: str = "en", doc_title: str = "JyotishVeda Report") -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self.lang = lang if lang in ("en", "hi") else "en"
        self.lbl = LABELS[self.lang]
        self.doc_title = doc_title
        self.is_cover = True
        self.has_devanagari = False
        self.set_auto_page_break(auto=True, margin=16)
        self.set_margins(14, 16, 14)
        self.alias_nb_pages()
        self._load_fonts()

    def _load_fonts(self) -> None:
        noto_r = FONTS_DIR / "NotoSans-Regular.ttf"
        noto_b = FONTS_DIR / "NotoSans-Bold.ttf"
        dev_r = FONTS_DIR / "NotoSansDevanagari-Regular.ttf"
        dev_b = FONTS_DIR / "NotoSansDevanagari-Bold.ttf"
        nirmala = Path(r"C:\Windows\Fonts\Nirmala.ttc")

        if noto_r.is_file() and noto_b.is_file():
            self.add_font("Noto", "", str(noto_r))
            self.add_font("Noto", "B", str(noto_b))
            self.base_font = "Noto"
        else:
            self.base_font = "Helvetica"

        if dev_r.is_file() and dev_b.is_file():
            self.add_font("NotoDev", "", str(dev_r))
            self.add_font("NotoDev", "B", str(dev_b))
            try:
                self.set_text_shaping(use_shaping_engine=True)
            except Exception:
                pass
            if self.base_font == "Noto":
                try:
                    self.set_fallback_fonts(["NotoDev"])
                except Exception:
                    pass
            self.has_devanagari = True
        elif nirmala.is_file():
            try:
                self.add_font("NotoDev", "", str(nirmala))
                self.set_text_shaping(use_shaping_engine=True)
                if self.base_font == "Noto":
                    self.set_fallback_fonts(["NotoDev"])
                self.has_devanagari = True
            except Exception:
                pass

    def _safe(self, text: Any) -> str:
        s = str(text if text is not None else "—")
        if self.base_font == "Helvetica":
            return s.encode("latin-1", "replace").decode("latin-1")
        # Normalize symbols absent in NotoSans-Regular / HarfBuzz Devanagari fallback so arrows never vanish
        return (
            s.replace("→", " to ")
            .replace("↔", " <-> ")
            .replace("≥", ">=")
            .replace("≤", "<=")
        )

    def header(self) -> None:
        if self.is_cover or self.page_no() == 1:
            return
        self.set_fill_color(*CREAM)
        self.rect(0, 0, 210, 12, "F")
        self.set_draw_color(*GOLD_LIGHT)
        self.set_line_width(0.3)
        self.line(14, 12, 196, 12)
        self.set_xy(14, 3.5)
        self.set_font(self.base_font, "B", 8)
        self.set_text_color(*NAVY)
        self.cell(90, 6, self._safe(self.lbl["brand"]), align="L")
        self.set_font(self.base_font, "", 7.5)
        self.set_text_color(*MUTED)
        self.cell(92, 6, self._safe(self.doc_title), align="R")
        self.set_y(16)

    def footer(self) -> None:
        if self.is_cover or self.page_no() == 1:
            return
        self.set_y(-12)
        self.set_draw_color(*RULE)
        self.set_line_width(0.25)
        self.line(14, 285, 196, 285)
        self.set_font(self.base_font, "", 7.2)
        self.set_text_color(*MUTED)
        self.set_x(14)
        self.cell(125, 6, self._safe("JyotishVeda · Swiss Ephemeris 3 (DE441) · Traditional & reflective guidance"), align="L")
        self.cell(57, 6, self._safe(f"{self.lbl['page']} {self.page_no()} {self.lbl['of']} {{nb}}"), align="R")

    def section_heading(self, title: str, subtitle: str = "") -> None:
        if self.get_y() > 232:
            self.add_page()
        self.ln(3)
        self.set_fill_color(*GOLD)
        self.rect(14, self.get_y() + 1, 1.4, 7.2, "F")
        self.set_x(18)
        self.set_font(self.base_font, "B", 13)
        self.set_text_color(*NAVY)
        self.multi_cell(178, 7.5, self._safe(title), align="L")
        if subtitle:
            self.set_x(18)
            self.set_font(self.base_font, "", 8.3)
            self.set_text_color(*MUTED)
            self.multi_cell(178, 4.5, self._safe(subtitle), align="L")
        self.ln(2.5)

    def callout(self, heading: str, body: str, accent: tuple[int, int, int] = GOLD, bg: tuple[int, int, int] = CREAM_SOFT) -> None:
        if self.get_y() > 250:
            self.add_page()
        self.set_font(self.base_font, "", 8.5)
        y0 = self.get_y()
        self.set_x(18)
        lines = self.multi_cell(172, 4.4, self._safe(body), dry_run=True, output="LINES", align="L")
        h = max(12, 6.5 + len(lines) * 4.4 + 3)
        if y0 + h > 276:
            self.add_page()
            y0 = self.get_y()
        self.set_fill_color(*bg)
        self.set_draw_color(*RULE)
        self.set_line_width(0.25)
        self.rect(14, y0, 182, h, "DF")
        self.set_fill_color(*accent)
        self.rect(14, y0, 1.5, h, "F")
        self.set_xy(18.5, y0 + 2.2)
        self.set_font(self.base_font, "B", 8.8)
        self.set_text_color(*NAVY)
        self.cell(172, 4.8, self._safe(heading), align="L")
        self.set_xy(18.5, y0 + 7.2)
        self.set_font(self.base_font, "", 8.4)
        self.set_text_color(*INK)
        self.multi_cell(172, 4.4, self._safe(body), align="L")
        self.set_y(y0 + h + 2.8)

    def kv_grid(self, pairs: List[tuple[str, str]], cols: int = 3) -> None:
        if self.get_y() > 255:
            self.add_page()
        w = 182 / cols
        rows = math.ceil(len(pairs) / cols)
        for r in range(rows):
            y0 = self.get_y()
            if y0 + 13 > 276:
                self.add_page()
                y0 = self.get_y()
            for c in range(cols):
                idx = r * cols + c
                if idx >= len(pairs):
                    break
                k, v = pairs[idx]
                x = 14 + c * w
                self.set_fill_color(*CREAM_SOFT)
                self.set_draw_color(*RULE)
                self.set_line_width(0.2)
                self.rect(x, y0, w - 2, 12.2, "DF")
                self.set_xy(x + 2.2, y0 + 1.5)
                self.set_font(self.base_font, "", 6.8)
                self.set_text_color(*MUTED)
                self.cell(w - 6, 3.6, self._safe(k))
                self.set_xy(x + 2.2, y0 + 5.6)
                self.set_font(self.base_font, "B", 8.4)
                self.set_text_color(*NAVY)
                self.cell(w - 6, 5.0, self._safe(v)[:44])
            self.set_y(y0 + 14.0)

    def data_table(self, headers: List[str], rows: List[List[str]], widths: List[float], font_size: float = 7.4) -> None:
        if not rows:
            return
        if self.get_y() > 255:
            self.add_page()

        def draw_head() -> None:
            self.set_fill_color(*NAVY)
            self.set_text_color(*WHITE)
            self.set_font(self.base_font, "B", font_size)
            self.set_x(14)
            for h, w in zip(headers, widths):
                self.cell(w, 6.6, self._safe(h), border=0, fill=True, align="L")
            self.ln(6.6)

        draw_head()
        self.set_font(self.base_font, "", font_size)
        for idx, row in enumerate(rows):
            if self.get_y() + 6.5 > 276:
                self.add_page()
                draw_head()
                self.set_font(self.base_font, "", font_size)
            # Compute row height safely — never clip sentences mid-word!
            max_lines = 1
            for val, w in zip(row, widths):
                txt = self._safe(val)[:640]
                lines = self.multi_cell(max(6, w - 2), 3.85, txt, dry_run=True, output="LINES", align="L")
                if len(lines) > max_lines:
                    max_lines = len(lines)
            rh = max(5.6, min(48.0, max_lines * 3.75 + 1.8))
            y0 = self.get_y()
            if y0 + rh > 276:
                self.add_page()
                draw_head()
                self.set_font(self.base_font, "", font_size)
                y0 = self.get_y()
            if idx % 2 == 1:
                self.set_fill_color(*CREAM_SOFT)
            else:
                self.set_fill_color(*WHITE)
            self.rect(14, y0, sum(widths), rh, "F")
            self.set_draw_color(*RULE)
            self.set_line_width(0.15)
            self.line(14, y0 + rh, 14 + sum(widths), y0 + rh)
            x = 14
            self.set_text_color(*INK)
            for val, w in zip(row, widths):
                self.set_xy(x + 1, y0 + 0.9)
                self.multi_cell(max(5, w - 2), 3.75, self._safe(val)[:640], align="L")
                x += w
            self.set_y(y0 + rh)
        self.ln(2.5)


def _tokens_by_sign(placements: Dict[str, Any], include_asc: bool = True) -> Dict[int, List[str]]:
    by_s: Dict[int, List[str]] = {i: [] for i in range(12)}
    for name, pd in placements.items():
        if name == "Ascendant" and not include_asc:
            continue
        s_id = int(pd["sign_id"])
        lbl = PLANET_SHORT.get(name, name[:2])
        if pd.get("show_retro_badge"):
            lbl += "R"
        by_s[s_id].append(lbl)
    return by_s


def _draw_vedic_chart(
    pdf: JyotishPDF,
    x: float,
    y: float,
    size: float,
    title: str,
    subtitle: str,
    asc_sign_id: Optional[int],
    placements: Dict[str, Any],
    style: str = "north",
) -> None:
    """Draw razor-sharp vector North, South, or East Indian chart directly onto PDF page."""
    by_sign = _tokens_by_sign(placements, include_asc=asc_sign_id is not None)
    base_asc = asc_sign_id if asc_sign_id is not None else 0

    # Title above chart
    pdf.set_xy(x, y)
    pdf.set_font(pdf.base_font, "B", 9.2)
    pdf.set_text_color(*NAVY)
    pdf.cell(size, 4.8, pdf._safe(title), align="C")
    if subtitle:
        pdf.set_xy(x, y + 4.4)
        pdf.set_font(pdf.base_font, "", 7.2)
        pdf.set_text_color(*MUTED)
        pdf.cell(size, 3.8, pdf._safe(subtitle), align="C")

    cy = y + 9.2
    pdf.set_fill_color(*CREAM_SOFT)
    pdf.set_draw_color(*GOLD)
    pdf.set_line_width(0.45)
    pdf.rect(x, cy, size, size, "DF")

    if style == "south":
        cell = size / 4.0
        for r in range(5):
            pdf.line(x, cy + r * cell, x + size, cy + r * cell)
        for c in range(5):
            pdf.line(x + c * cell, cy, x + c * cell, cy + size)
        # Clear hollow center
        pdf.set_fill_color(*CREAM)
        pdf.rect(x + cell + 0.3, cy + cell + 0.3, cell * 2 - 0.6, cell * 2 - 0.6, "F")
        pdf.set_xy(x + cell, cy + size / 2 - 4)
        pdf.set_font(pdf.base_font, "B", 9)
        pdf.set_text_color(*NAVY)
        pdf.cell(cell * 2, 5, pdf._safe(title), align="C")
        s_coords = {
            11: (0, 0), 0: (1, 0), 1: (2, 0), 2: (3, 0),
            10: (0, 1), 3: (3, 1), 9: (0, 2), 4: (3, 2),
            8: (0, 3), 7: (1, 3), 6: (2, 3), 5: (3, 3),
        }
        for s_id, (c, r) in s_coords.items():
            px, py = x + c * cell, cy + r * cell
            pdf.set_xy(px + 1, py + 1)
            pdf.set_font(pdf.base_font, "", 6.0)
            pdf.set_text_color(*GOLD)
            pdf.cell(cell - 2, 3, SIGN_ABBR[s_id], align="L")
            txt = " ".join(by_sign[s_id])
            if txt:
                pdf.set_xy(px + 1, py + 5.2)
                pdf.set_font(pdf.base_font, "B", 6.8)
                pdf.set_text_color(*NAVY)
                pdf.multi_cell(cell - 2, 3.6, txt, align="C")
    elif style == "east":
        # Genuine East Indian (Bengali/Oriya) 3x3 grid with diagonally split corner boxes (fixed signs, counter-clockwise from Aries at top-center)
        cell = size / 3.0
        for i in range(1, 3):
            pdf.line(x, cy + i * cell, x + size, cy + i * cell)
            pdf.line(x + i * cell, cy, x + i * cell, cy + size)
        # Diagonal splits on the 4 corners
        pdf.line(x, cy, x + cell, cy + cell)
        pdf.line(x + size, cy, x + 2 * cell, cy + cell)
        pdf.line(x, cy + size, x + cell, cy + 2 * cell)
        pdf.line(x + size, cy + size, x + 2 * cell, cy + 2 * cell)
        # Center title cell
        pdf.set_xy(x + cell, cy + size / 2 - 3)
        pdf.set_font(pdf.base_font, "B", 8.5)
        pdf.set_text_color(*NAVY)
        pdf.cell(cell, 5, pdf._safe(title[:16]), align="C")
        # Normalized centroids (cx, cy, lx, ly) inside the 3x3 chart matching East Indian layout
        east_slots = [
            (0, 0.50, 0.17, 0.50, 0.05),   # Aries top-center
            (1, 0.25, 0.10, 0.27, 0.04),   # Taurus top-left upper
            (2, 0.10, 0.24, 0.06, 0.17),   # Gemini top-left lower
            (3, 0.17, 0.50, 0.05, 0.39),   # Cancer mid-left
            (4, 0.10, 0.76, 0.06, 0.83),   # Leo bottom-left upper
            (5, 0.25, 0.90, 0.27, 0.94),   # Virgo bottom-left lower
            (6, 0.50, 0.83, 0.50, 0.72),   # Libra bottom-center
            (7, 0.75, 0.90, 0.73, 0.94),   # Scorpio bottom-right lower
            (8, 0.90, 0.76, 0.94, 0.83),   # Sagittarius bottom-right upper
            (9, 0.83, 0.50, 0.92, 0.39),   # Capricorn mid-right
            (10, 0.90, 0.24, 0.94, 0.17),  # Aquarius top-right lower
            (11, 0.75, 0.10, 0.73, 0.04),  # Pisces top-right upper
        ]
        for s_id, fx, fy, lx, ly in east_slots:
            pdf.set_xy(x + lx * size - 5, cy + ly * size - 1.5)
            pdf.set_font(pdf.base_font, "", 5.4)
            pdf.set_text_color(*GOLD)
            pdf.cell(10, 3.0, SIGN_ABBR[s_id], align="C")
            toks = by_sign[s_id]
            if toks:
                txt = " ".join(toks[:2]) + (("\n" + " ".join(toks[2:5])) if len(toks) > 2 else "")
                pdf.set_xy(x + fx * size - 9, cy + fy * size - (2.8 if len(toks) > 2 else 1.5))
                pdf.set_font(pdf.base_font, "B", 6.0)
                pdf.set_text_color(*NAVY)
                pdf.multi_cell(18, 2.9, txt, align="C")
    else:
        # North Indian Diamond Chart
        pdf.line(x, cy, x + size, cy + size)
        pdf.line(x + size, cy, x, cy + size)
        pdf.line(x + size / 2, cy, x + size, cy + size / 2)
        pdf.line(x + size, cy + size / 2, x + size / 2, cy + size)
        pdf.line(x + size / 2, cy + size, x, cy + size / 2)
        pdf.line(x, cy + size / 2, x + size / 2, cy)

        # Normalized centroids (0..1) matching North Indian diamond houses 1..12
        slots = [
            (1, 0.50, 0.25, 0.50, 0.44), (2, 0.25, 0.11, 0.25, 0.22),
            (3, 0.11, 0.25, 0.22, 0.25), (4, 0.25, 0.50, 0.43, 0.50),
            (5, 0.11, 0.75, 0.22, 0.75), (6, 0.25, 0.89, 0.25, 0.79),
            (7, 0.50, 0.75, 0.50, 0.56), (8, 0.75, 0.89, 0.75, 0.79),
            (9, 0.89, 0.75, 0.78, 0.75), (10, 0.75, 0.50, 0.57, 0.50),
            (11, 0.89, 0.25, 0.78, 0.25), (12, 0.75, 0.11, 0.75, 0.22),
        ]
        for h_num, fx, fy, nx, ny in slots:
            s_id = (base_asc + h_num - 1) % 12
            pdf.set_xy(x + nx * size - 4, cy + ny * size - 2)
            pdf.set_font(pdf.base_font, "", 5.8)
            pdf.set_text_color(*GOLD)
            pdf.cell(8, 3.6, str(s_id + 1), align="C")
            toks = by_sign[s_id]
            if toks:
                txt = " ".join(toks[:3]) + (("\n" + " ".join(toks[3:6])) if len(toks) > 3 else "")
                pdf.set_xy(x + fx * size - 11, cy + fy * size - (3.5 if len(toks) > 3 else 1.8))
                pdf.set_font(pdf.base_font, "B", 6.6)
                pdf.set_text_color(*NAVY)
                pdf.multi_cell(22, 3.3, txt, align="C")


def _draw_sav_bars(pdf: JyotishPDF, av: Dict[str, Any]) -> None:
    if pdf.get_y() + 44 > 274:
        pdf.add_page()
    y0 = pdf.get_y()
    items = av.get("sav_by_house") or []
    if not items:
        return
    bar_w = 182 / 12
    max_h = 26.0
    for idx, it in enumerate(items):
        pts = int(it["bindus"])
        bh = min(max_h, (pts / 42.0) * max_h)
        bx = 14 + idx * bar_w
        color = SAGE if pts >= 30 else AMBER if pts < 25 else GOLD
        pdf.set_fill_color(*color)
        pdf.rect(bx + 2.5, y0 + 6 + (max_h - bh), bar_w - 5, bh, "F")
        pdf.set_xy(bx, y0 + 1.5)
        pdf.set_font(pdf.base_font, "B", 7.2)
        pdf.set_text_color(*NAVY)
        pdf.cell(bar_w, 4, str(pts), align="C")
        pdf.set_xy(bx, y0 + 6.5 + max_h)
        pdf.set_font(pdf.base_font, "", 6.4)
        pdf.set_text_color(*MUTED)
        pdf.cell(bar_w, 3.5, f"H{it['house']} {SIGN_ABBR[it['sign_id']]}", align="C")
    pdf.set_y(y0 + max_h + 13)


def _draw_shadbala_bars(pdf: JyotishPDF, sb: Dict[str, Any]) -> None:
    if pdf.get_y() + 52 > 274:
        pdf.add_page()
    y0 = pdf.get_y()
    ranked = sorted(SEVEN_PLANETS, key=lambda p: sb[p]["rank"])
    for idx, p in enumerate(ranked):
        row = sb[p]
        ry = y0 + idx * 6.5
        pdf.set_xy(14, ry)
        pdf.set_font(pdf.base_font, "B", 7.6)
        pdf.set_text_color(*NAVY)
        pdf.cell(24, 4.8, f"#{row['rank']} {p}")
        pdf.set_fill_color(*CREAM)
        pdf.rect(40, ry + 0.8, 100, 3.6, "F")
        ratio_w = min(100.0, (row["ratio"] / 2.0) * 100.0)
        pdf.set_fill_color(*(SAGE if row["ratio"] >= 1.0 else AMBER))
        pdf.rect(40, ry + 0.8, ratio_w, 3.6, "F")
        # Baseline 1.0x marker
        pdf.set_draw_color(*NAVY)
        pdf.set_line_width(0.25)
        pdf.line(90, ry + 0.2, 90, ry + 4.9)
        pdf.set_xy(143, ry)
        pdf.set_font(pdf.base_font, "", 7.3)
        pdf.set_text_color(*INK)
        pdf.cell(52, 4.8, f"{row['total_rupas']}R / {row['required_rupas']}R ({row['ratio']}x)", align="R")
    pdf.set_y(y0 + len(ranked) * 6.5 + 3)


def generate_pdf_report(
    chart: Dict[str, Any],
    *,
    module: str = "complete",
    depth: str = "balanced",
    lang: str = "en",
    chart_style: str = "north",
    include_charts: bool = True,
    include_tables: bool = True,
    include_technical: bool = True,
    include_explanations: bool = True,
    include_ai: bool = True,
    include_glossary: bool = True,
    include_references: bool = True,
    daily_weather: Optional[Dict[str, Any]] = None,
    varshaphala: Optional[Dict[str, Any]] = None,
    synastry: Optional[Dict[str, Any]] = None,
    ai_history: Optional[List[Dict[str, Any]]] = None,
) -> bytes:
    """Generate a complete or module-specific structured PDF report as bytes."""
    lang = "hi" if lang == "hi" else "en"
    depth = depth if depth in ("plain", "balanced", "scholar") else "balanced"
    mod_title = MODULE_TITLES.get(module, MODULE_TITLES["complete"])
    meta = chart["meta"]
    known = bool(meta.get("birth_time_known"))
    lbl = LABELS[lang]

    gen_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    doc_header = f"{mod_title} — {meta.get('name', 'Chart')}"
    if synastry and module in ("milan", "synastry", "relationship_dossier"):
        doc_header = f"{synastry['labels']['a']} × {synastry['labels']['b']} · {gen_ts[:10]} · {mod_title}"
    pdf = JyotishPDF(lang=lang, doc_title=doc_header)

    # Standalone Relationship PDFs (Kundali Milan | Synastry Overlay | Combined Dossier) bypass single-chart cover
    if module in ("milan", "synastry", "relationship_dossier") and synastry:
        from .relationship_pdf import render_relationship_pdf

        pdf.is_cover = False
        pdf.add_page()
        render_relationship_pdf(
            pdf, synastry, scope=module, chart_style=chart_style,
            include_charts=include_charts, include_tables=include_tables,
            draw_vedic_chart=_draw_vedic_chart, gen_ts=gen_ts,
        )
        return bytes(pdf.output())

    # ── COVER PAGE ──────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.is_cover = True
    # Cream background + Navy top hero banner + Gold framing rule
    pdf.set_fill_color(*CREAM)
    pdf.rect(0, 0, 210, 297, "F")
    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 210, 96, "F")
    pdf.set_fill_color(*GOLD)
    pdf.rect(0, 96, 210, 2.2, "F")

    pdf.set_xy(18, 22)
    pdf.set_font(pdf.base_font, "B", 26)
    pdf.set_text_color(246, 220, 152)
    pdf.cell(174, 13, pdf._safe(lbl["brand"]))
    pdf.set_xy(18, 37)
    pdf.set_font(pdf.base_font, "", 10.5)
    pdf.set_text_color(214, 222, 238)
    pdf.cell(174, 7, pdf._safe(lbl["subtitle"]))
    pdf.set_xy(18, 56)
    pdf.set_font(pdf.base_font, "B", 18)
    pdf.set_text_color(*WHITE)
    pdf.multi_cell(174, 9.5, pdf._safe(mod_title))
    pdf.set_xy(18, 76)
    pdf.set_font(pdf.base_font, "", 9.5)
    pdf.set_text_color(238, 214, 160)
    depth_label = {"plain": "Plain English", "balanced": "Balanced", "scholar": "Jyotish Scholar"}[depth]
    pdf.cell(174, 6, pdf._safe(f"{depth_label}  ·  {'हिंदी / English' if lang == 'hi' else 'English'}  ·  {chart_style.title()} Indian Style"))

    # Birth Profile Cover Card
    pdf.set_fill_color(*WHITE)
    pdf.set_draw_color(*GOLD_LIGHT)
    pdf.set_line_width(0.45)
    pdf.rect(18, 114, 174, 68, "DF")
    pdf.set_xy(24, 121)
    pdf.set_font(pdf.base_font, "B", 15)
    pdf.set_text_color(*NAVY)
    pdf.cell(162, 8, pdf._safe(meta.get("name", "Native")))
    asc_label = f"{chart['houses']['ascendant']['sign']} ({chart['houses']['ascendant']['dms']})" if known and chart.get("houses") else "Withheld (Time Unknown)"
    moon_label = f"{chart['planets']['Moon']['sign']} — {chart['planets']['Moon']['nakshatra']} P{chart['planets']['Moon']['pada']}"
    cover_pairs = [
        ("Date / Time", meta.get("input_local", "—")),
        ("Birthplace", meta.get("location", "—")),
        ("Coordinates & TZ", f"{meta.get('lat', 0):.3f}, {meta.get('lon', 0):.3f} ({meta.get('timezone', 'UTC')})"),
        ("Ascendant (Lagna)", asc_label),
        ("Moon / Nakshatra", moon_label),
        ("Ayanamsa & Node", f"{meta.get('ayanamsa', 'lahiri').title()} {meta.get('ayanamsa_dms', '')} · {meta.get('node_mode', 'mean').title()}"),
    ]
    cy = 133
    for k, v in cover_pairs:
        pdf.set_xy(24, cy)
        pdf.set_font(pdf.base_font, "B", 8.0)
        pdf.set_text_color(*GOLD)
        pdf.cell(44, 6, pdf._safe(k))
        pdf.set_font(pdf.base_font, "", 8.8)
        pdf.set_text_color(*INK)
        pdf.cell(118, 6, pdf._safe(v)[:62])
        cy += 7.2

    # Ephemeris Integrity Summary Strip on Cover
    pdf.set_fill_color(*CREAM_SOFT)
    pdf.set_draw_color(*RULE)
    pdf.rect(18, 194, 174, 24, "DF")
    pdf.set_xy(24, 199)
    pdf.set_font(pdf.base_font, "B", 8.5)
    pdf.set_text_color(*SAGE)
    sav_txt = f"SAV {chart['ashtakavarga']['sav_total']}/337" if chart.get("ashtakavarga") else "Sign-only reference"
    pdf.cell(162, 5.5, pdf._safe(f"Engine: {meta.get('engine', 'Swiss Ephemeris 3 (DE441)')}   ·   {sav_txt}"))
    pdf.set_xy(24, 206)
    pdf.set_font(pdf.base_font, "", 8.0)
    pdf.set_text_color(*MUTED)
    pdf.cell(162, 5, pdf._safe(f"{lbl['generated']}: {gen_ts}   ·   {lbl['cover_note']}"))

    # Cover Disclaimer
    pdf.set_xy(18, 256)
    pdf.set_font(pdf.base_font, "", 7.8)
    pdf.set_text_color(*MUTED)
    pdf.multi_cell(174, 4.4, pdf._safe(lbl["disclaimer"]), align="C")

    # ── Determine Sections to Include ───────────────────────────────────────
    is_all = module == "complete"
    def want(name: str) -> bool:
        return is_all or module == name

    toc_entries: List[str] = [lbl["birth_profile"]]
    if want("overview"):
        toc_entries.append(lbl["overview"])
    if want("birth_chart") and include_charts:
        toc_entries.append(lbl["birth_chart"])
    if want("planetary_positions") and include_tables:
        toc_entries.append(lbl["planetary_positions"])
    if want("nakshatra"):
        toc_entries.append(lbl["nakshatra"])
    if want("strength") and known:
        toc_entries.append(lbl["strength"])
    if want("yogas") and known:
        toc_entries.append(lbl["yogas"])
    if want("dashas") and known:
        toc_entries.append(lbl["dashas"])
    if want("today") and daily_weather:
        toc_entries.append(lbl["today"])
    if want("panchanga"):
        toc_entries.append(lbl["panchanga"])
    if want("yearahead") and varshaphala:
        toc_entries.append(lbl["yearahead"])
    if want("vargas") and known:
        toc_entries.append(lbl["vargas"])
    if want("jaimini") and known:
        toc_entries.append(lbl["jaimini"])
    if want("kp") and known:
        toc_entries.append(lbl["kp"])
    if want("traditions"):
        toc_entries.append(lbl["traditions"])
    if want("gochara") and daily_weather:
        toc_entries.append(lbl["gochara"])
    if want("synastry") and synastry:
        toc_entries.append(lbl["synastry"])
    if want("playbook") and known:
        toc_entries.append(lbl["playbook"])
    if want("readings"):
        toc_entries.append(lbl["readings"])
    if (want("ai_conversation") or (is_all and include_ai)) and ai_history:
        toc_entries.append(lbl["ai_conversation"])
    if (want("glossary") or (is_all and include_glossary)):
        toc_entries.append(lbl["glossary"])
    if is_all and include_references:
        toc_entries.append(lbl["references"])

    # ── BODY START (TOC + Birth Profile) ────────────────────────────────────
    pdf.is_cover = False
    pdf.add_page()
    if is_all and len(toc_entries) > 2:
        pdf.section_heading(lbl["toc"], "Structured sections included in this report")
        for i, entry in enumerate(toc_entries, 1):
            pdf.set_x(18)
            pdf.set_font(pdf.base_font, "", 8.6)
            pdf.set_text_color(*INK)
            pdf.cell(170, 5.2, pdf._safe(f"{i:02d}.  {entry}"))
            pdf.ln(5.2)
        pdf.ln(3)

    # Birth Profile & Calculation Audit
    pdf.section_heading(lbl["birth_profile"], "Exact inputs, timezones, and astronomical parameters used in this calculation")
    audit = chart.get("audit") or {}
    sr = chart["panchanga"]["sun_times"].get("sunrise") or "—"
    ss = chart["panchanga"]["sun_times"].get("sunset") or "—"
    pdf.kv_grid([
        ("Name / Label", str(meta.get("name", "—"))),
        ("Local Birth Date/Time", str(meta.get("input_local", "—"))),
        ("Birthplace", str(meta.get("location", "—"))),
        ("Timezone (IANA)", str(meta.get("timezone", "UTC"))),
        ("UTC Timestamp", str(meta.get("utc", "—"))[:19]),
        ("Sunrise / Sunset", f"{sr[11:16] if 'T' in sr else sr} / {ss[11:16] if 'T' in ss else ss}"),
        ("Ayanamsa", f"{meta.get('ayanamsa', 'lahiri').title()} {meta.get('ayanamsa_dms', '')}"),
        ("House / Node", f"{meta.get('house_system', 'whole_sign')} / {meta.get('node_mode', 'mean')}"),
        ("Dasha Year Length", f"{meta.get('dasha_year_days', 365.2425)} days"),
    ], cols=3)
    if include_technical and audit:
        pdf.kv_grid([
            ("Julian Day (UT)", str(audit.get("julian_day_ut", "—"))),
            ("Sidereal Time (LST)", str(audit.get("lst_hms", "—"))),
            ("Delta-T", f"{audit.get('delta_t_seconds', '—')} s"),
        ], cols=3)
    if meta.get("warnings"):
        pdf.callout("Calculation Notes & Honesty Guards", "\n".join(f"• {w}" for w in meta["warnings"]), accent=AMBER)

    # ── OVERVIEW ────────────────────────────────────────────────────────────
    if want("overview"):
        pdf.section_heading(lbl["overview"], "Plain-language takeaways grounded in verified planetary calculations")
        ins = chart.get("insights") or {}
        for item in ins.get("executive_summary") or []:
            body = item["scholar"] if depth == "scholar" else (item["plain"] + (f"\nBasis: {item['scholar']}" if depth == "balanced" and include_technical else ""))
            accent = SAGE if "Strength" in item["tag"] else AMBER if "Watch" in item["tag"] else GOLD
            pdf.callout(f"{item['tag']} — {item['title']}", body, accent=accent)
        if include_tables and ins.get("life_domains"):
            rows = [
                [
                    d["domain"],
                    f"H{d['house']}",
                    f"{d['score']} ({d['rating']})" + (f"\nFull: {d['blueprint']['full_score']} ({d['blueprint']['full_rating']})" if d.get("blueprint") else ""),
                    d["summary_scholar"] if depth == "scholar" else f"{d['summary_plain']}\n{d.get('reframe_note', '')}".strip(),
                ]
                for d in ins["life_domains"]
            ]
            pdf.data_table(["Life Area", "House", "Ease / Full Blueprint", "Calm Explanation & Reframe"], rows, [36, 14, 38, 94], font_size=7.0)

    # ── BIRTH CHARTS (D1 & D9 VECTOR) ───────────────────────────────────────
    if want("birth_chart") and include_charts:
        if pdf.get_y() + 104 > 274:
            pdf.add_page()
        pdf.section_heading(lbl["birth_chart"], f"{chart_style.title()} Indian vector charts rendered directly from sidereal longitudes")
        y_ch = pdf.get_y()
        d1_all = {**chart["planets"]}
        if known and chart.get("houses"):
            d1_all["Ascendant"] = chart["houses"]["ascendant"]
        _draw_vedic_chart(
            pdf, 14, y_ch, 86, "D1 Rashi Chart",
            f"{chart['houses']['ascendant']['sign']} Lagna" if known and chart.get("houses") else "Sign-only reference",
            chart["houses"]["ascendant"]["sign_id"] if known and chart.get("houses") else None,
            d1_all, style=chart_style,
        )
        if known and chart.get("vargas"):
            d9 = chart["vargas"]["vargas"]["D9"]
            _draw_vedic_chart(
                pdf, 110, y_ch, 86, "D9 Navamsa Chart",
                f"{d9['placements']['Ascendant']['sign']} Lagna",
                d9["asc_sign_id"], d9["placements"], style=chart_style,
            )
        else:
            pdf.set_xy(112, y_ch + 36)
            pdf.set_font(pdf.base_font, "", 8.5)
            pdf.set_text_color(*MUTED)
            pdf.multi_cell(80, 5, "D9 Navamsa requires an exact birth time.")
        pdf.set_y(y_ch + 100)

    # ── PLANETARY POSITIONS TABLE ───────────────────────────────────────────
    if want("planetary_positions") and include_tables:
        pdf.section_heading(lbl["planetary_positions"], "Sidereal positions, Nakshatra Padas, dignity, and Shadbala ratios")
        p_rows: List[List[str]] = []
        if known and chart.get("houses"):
            a = chart["houses"]["ascendant"]
            p_rows.append(["Ascendant", a["sign"], a["dms"], "H1", f"{a['nakshatra']} P{a['pada']}", "—", "—"])
        for pname, pd in chart["planets"].items():
            st = (chart.get("states") or {}).get(pname, {})
            sb = ((chart.get("shadbala") or {}).get("shadbala") or {}).get(pname)
            flags = []
            if pd.get("show_retro_badge"):
                flags.append("Rx")
            if st.get("is_combust"):
                flags.append("Combust")
            if pd.get("is_mean_node"):
                flags.append("Mean")
            sb_s = f"{sb['total_rupas']}R ({sb['ratio']}x)" if sb else "—"
            p_rows.append([
                pname, pd["sign"], pd["dms"],
                f"H{pd['house']}" if pd.get("house") else "—",
                f"{pd['nakshatra']} P{pd['pada']}",
                f"{st.get('dignity', '—')}" + (f" ({', '.join(flags)})" if flags else ""),
                sb_s,
            ])
        pdf.data_table(["Planet", "Sign", "Degree", "House", "Nakshatra / Pada", "Dignity / State", "Shadbala"], p_rows, [22, 22, 24, 14, 38, 38, 24], font_size=7.2)

    # ── NAKSHATRA PROFILE ───────────────────────────────────────────────────
    if want("nakshatra"):
        pdf.section_heading(lbl["nakshatra"], "Lunar star mansion (Janma Nakshatra) and planetary Nakshatra lords")
        mn = chart["planets"]["Moon"]
        pm = chart["panchanga"]["nakshatra"]
        pdf.kv_grid([
            ("Janma Nakshatra", f"{mn['nakshatra']} Pada {mn['pada']}"),
            ("Star Lord", mn.get("nakshatra_lord", "—")),
            ("Deity & Gana", f"{pm.get('deity', '—')} · {pm.get('gana', '—')}"),
        ], cols=3)
        if include_explanations:
            pdf.callout(
                "What Nakshatra Means",
                "While your Moon sign describes the broad emotional style, the 27 Nakshatras divide the sky into finer 13°20' star segments. "
                "Your Janma Nakshatra anchors Vimshottari Dasha timing and Tara Bala checks in Muhurta.",
            )

    # ── SHADBALA & ASHTAKAVARGA ─────────────────────────────────────────────
    if want("strength") and known and chart.get("shadbala") and chart.get("ashtakavarga"):
        pdf.section_heading(lbl["strength"], "Six-fold strength in Rupas (vs BPHS minimum) & collective Ashtakavarga (sum = 337)")
        if include_charts:
            _draw_shadbala_bars(pdf, chart["shadbala"]["shadbala"])
        if include_tables:
            sb = chart["shadbala"]["shadbala"]
            s_rows = [
                [f"#{sb[p]['rank']}", p, str(sb[p]["sthana"]), str(sb[p]["dig"]), str(sb[p]["kala"]), str(sb[p]["chesta"]), str(sb[p]["naisargika"]), str(sb[p]["drik"]), f"{sb[p]['total_rupas']}R", f"{sb[p]['ratio']}x"]
                for p in sorted(SEVEN_PLANETS, key=lambda x: sb[x]["rank"])
            ]
            pdf.data_table(["#", "Planet", "Sthana", "Dig", "Kala", "Chesta", "Nais.", "Drik", "Total", "Ratio"], s_rows, [10, 22, 19, 17, 19, 19, 17, 17, 22, 20], font_size=7.0)
        pdf.ln(2)
        pdf.callout(
            f"Sarvashtakavarga (SAV) Total = {chart['ashtakavarga']['sav_total']} / 337",
            "337 is a fixed mathematical sum invariant of all seven Bhinnashtakavarga tables (not a personal grade). "
            "Individual houses with 30+ bindus tend to feel smoother; below 25 rewards patient structure.",
            accent=SAGE,
        )
        if include_charts:
            _draw_sav_bars(pdf, chart["ashtakavarga"])

    # ── YOGAS & DOSHAS ──────────────────────────────────────────────────────
    if want("yogas") and known and chart.get("yogas"):
        pdf.section_heading(lbl["yogas"], "Source-cited classical combinations with explicit cancellation checks")
        y_list = chart["yogas"]["yogas"]
        if y_list:
            y_rows = [[y["name"], y["category"], y["strength"], y["effect"], y["reason"] if include_technical else y["source"]] for y in y_list]
            pdf.data_table(["Yoga", "Category", "Strength", "Meaning", "Trigger / Basis"], y_rows, [34, 24, 21, 52, 51], font_size=6.8)
        d_list = chart["yogas"]["doshas"]
        if d_list:
            d_rows = [[d["name"], "Cancelled" if d["is_cancelled"] else d["severity"], d["reason"], "; ".join(d["cancellations"]) or "None — manage constructively"] for d in d_list]
            pdf.data_table(["Dosha", "Status", "Condition", "Cancellations / Note"], d_rows, [34, 24, 58, 66], font_size=6.8)

    # ── DASHAS ──────────────────────────────────────────────────────────────
    if want("dashas") and known and (chart.get("dashas") or {}).get("vimshottari"):
        vim = chart["dashas"]["vimshottari"]
        va = vim["active"]
        pdf.section_heading(lbl["dashas"], f"Vimshottari 120-year lunar timing cycle ({meta.get('dasha_year_days', 365.2425)}-day year)")
        pdf.kv_grid([
            ("Active Mahadasha", f"{va['mahadasha']} (until {va['md_end']})"),
            ("Active Antardasha", f"{va['antardasha']} (until {va['ad_end']})"),
            ("Active Pratyantardasha", f"{va['pratyantardasha']} (until {va['pd_end']})"),
        ], cols=3)
        if include_tables:
            m_rows = [[m["lord"], f"{m['full_years']}y", m["start"], m["end"], "Active" if m["lord"] == va["mahadasha"] else ("Birth" if m.get("is_birth_balance") else "")] for m in vim["mahadashas"]]
            pdf.data_table(["Mahadasha Lord", "Years", "Start", "End", "Status"], m_rows, [40, 22, 42, 42, 36], font_size=7.4)
            # Active Mahadasha Antardashas
            act_md = next((m for m in vim["mahadashas"] if m["lord"] == va["mahadasha"]), None)
            if act_md:
                ad_rows = [[f"{act_md['lord']}–{a['lord']}", a["start"], a["end"], "Active AD" if a["lord"] == va["antardasha"] else ""] for a in act_md.get("antardashas", [])]
                pdf.data_table([f"{act_md['lord']} Sub-Periods", "Start", "End", "Status"], ad_rows, [50, 48, 48, 36], font_size=7.2)

    # ── TODAY & TRANSITS ────────────────────────────────────────────────────
    if (want("today") or want("gochara")) and daily_weather:
        pdf.section_heading(lbl["today"], f"Reference date: {daily_weather['date_iso']} — Chandrabala, Tarabala, Moon BAV & PD")
        pdf.callout(
            f"Daily Energy: {daily_weather['daily_score']}/100 ({daily_weather['rating']})",
            f"{daily_weather['headline']}\n{daily_weather.get('formula_note', '')}\nBasis: {daily_weather['basis']}",
            accent=SAGE if daily_weather["daily_score"] >= 70 else GOLD,
        )
        if include_tables:
            b_rows = [[b["label"], f"{b['start']}–{b['end']}", b["tier"], b["use"]] for b in daily_weather["muhurta_blocks"]]
            pdf.data_table(["Window", "Local Time", "Tier", "Guidance"], b_rows, [40, 28, 18, 96], font_size=6.9)
            t_rows = [[f"{t['planet']} ({t['sign']})", t["dms"], f"H{t['house_from_moon']} Moon", f"{t['entry_date']} → {t['exit_date']}", t.get("special_badge") or t["theme"]] for t in daily_weather["slow_transits"]]
            pdf.data_table(["Slow Transit", "Deg", "House", "Sign Window", "Theme / Sade Sati"], t_rows, [34, 22, 22, 42, 62], font_size=6.8)

    # ── PANCHANGA ───────────────────────────────────────────────────────────
    if want("panchanga"):
        pn = chart["panchanga"]
        pdf.section_heading(lbl["panchanga"], f"Samvatsara: {pn['calendar']['samvatsara']} · Masa: {pn['calendar']['amanta_masa']} / {pn['calendar']['purnimanta_masa']}")
        pdf.kv_grid([
            ("Tithi", f"{pn['tithi']['name']} ({pn['tithi']['paksha']})"),
            ("Vara (Sunrise-based)", f"{pn['vara']['name']} ({pn['vara']['english']})"),
            ("Nakshatra", f"{pn['nakshatra']['name']} P{pn['nakshatra']['pada']}"),
            ("Nitya Yoga", f"{pn['yoga']['name']} (#{pn['yoga']['index']})"),
            ("Karana", pn["karana"]["name"]),
            ("Abhijit Muhurta", f"{(pn['muhurta_windows']['abhijit_muhurta']['start'] or '')[11:16]}–{(pn['muhurta_windows']['abhijit_muhurta']['end'] or '')[11:16]}"),
            ("Rahu Kaal", f"{(pn['muhurta_windows']['rahu_kaal']['start'] or '')[11:16]}–{(pn['muhurta_windows']['rahu_kaal']['end'] or '')[11:16]}"),
            ("Yamaganda", f"{(pn['muhurta_windows']['yamaganda']['start'] or '')[11:16]}–{(pn['muhurta_windows']['yamaganda']['end'] or '')[11:16]}"),
            ("Gulika Kaal", f"{(pn['muhurta_windows']['gulika_kaal']['start'] or '')[11:16]}–{(pn['muhurta_windows']['gulika_kaal']['end'] or '')[11:16]}"),
        ], cols=3)

    # ── YEAR AHEAD (VARSHAPHALA) ────────────────────────────────────────────
    if want("yearahead") and varshaphala:
        pdf.section_heading(lbl["yearahead"], f"Target Year {varshaphala['target_year']} — Sub-arcsecond sidereal Solar Return")
        pdf.kv_grid([
            ("Solar Return", str(varshaphala["solar_return_local"])[:16]),
            ("Varsha Lagna", varshaphala["ascendant"]["sign"]),
            ("Muntha", f"{varshaphala['muntha']['sign']} (H{varshaphala['muntha']['house']})"),
            ("Varsheshwara", varshaphala["varsheshwara"]["lord"]),
            ("Precision", f"{varshaphala['precision_arcsec']}″"),
            ("Age Starting", str(varshaphala["age_starting"])),
        ], cols=3)
        if include_tables:
            md_rows = [[m["lord"], f"{m['days']}d", f"{m['start']} → {m['end']}", f"H{m['house']}", f"{m['tag']} ({m['score']})"] for m in varshaphala["mudda_dasha"]]
            pdf.data_table(["Lord", "Days", "Window", "House", "Outlook"], md_rows, [28, 18, 54, 18, 64], font_size=7.2)

    # ── VARGAS (D1–D60) ─────────────────────────────────────────────────────
    if want("vargas") and known and chart.get("vargas"):
        pdf.section_heading(lbl["vargas"], "Multi-divisional placements & Vimshopaka Bala (/20)")
        vm = chart["vargas"]["vimshopaka"]
        v_rows = [[p, str(vm[p]["Shadvarga"]), str(vm[p]["Saptavarga"]), str(vm[p]["Dashavarga"]), str(vm[p]["Shodashvarga"])] for p in vm]
        pdf.data_table(["Planet", "Shadvarga (6)", "Saptavarga (7)", "Dashavarga (10)", "Shodashvarga (16)"], v_rows, [40, 35, 35, 36, 36], font_size=7.4)
        if include_charts:
            # Draw D2, D10, D12, D60 mini vector charts (2×2 grid)
            pick = [vid for vid in ("D2", "D10", "D12", "D60") if vid in chart["vargas"]["vargas"]]
            for idx, vid in enumerate(pick):
                if idx % 2 == 0 and pdf.get_y() + 86 > 274:
                    pdf.add_page()
                col = idx % 2
                vd = chart["vargas"]["vargas"][vid]
                _draw_vedic_chart(
                    pdf, 14 + col * 96, pdf.get_y(), 74, f"{vid} — {vd['name']}",
                    vd["signification"][:34], vd["asc_sign_id"], vd["placements"], style=chart_style,
                )
                if col == 1:
                    pdf.set_y(pdf.get_y() + 87)
            if len(pick) % 2 == 1:
                pdf.set_y(pdf.get_y() + 87)

    # ── JAIMINI ─────────────────────────────────────────────────────────────
    if want("jaimini") and known and chart.get("jaimini"):
        jm = chart["jaimini"]
        pdf.section_heading(lbl["jaimini"], f"Karakamsa: {jm['karakamsa']['sign']} · Swamsa (D9 Asc): {jm['karakamsa']['swamsa_d9_asc']}")
        k_rows = [[k["code"], k["title"], k["planet"], k["sign"], f"{k['effective_degree']:.2f}°", k["meaning"]] for k in jm["karakas_7"]]
        pdf.data_table(["Code", "Role", "Planet", "Sign", "Deg", "Meaning"], k_rows, [14, 30, 20, 22, 16, 80], font_size=6.9)
        a_rows = [[a["label"], a["house_sign"], a["lord"], a["arudha_sign"], f"H{a['arudha_house_from_lagna']}", "10th Jump" if a["exception_applied"] else "Direct"] for a in jm["arudha_padas"]]
        pdf.data_table(["Pada", "House Sign", "Lord", "Arudha", "From Lagna", "Rule"], a_rows, [32, 32, 24, 30, 24, 40], font_size=6.9)

    # ── KP SYSTEM ───────────────────────────────────────────────────────────
    if want("kp") and known and chart.get("kp"):
        kp = chart["kp"]
        pdf.section_heading(lbl["kp"], f"{kp.get('ayanamsa_used', 'KP Ayanamsa')} · Placidus Cusps & 249-Sub Stellar Chain")
        kp_rows = [[p["planet"], f"H{p['house']}", p["sign"], p["sign_lord"], p["star_lord"], p["sub_lord"], p["sub_sub_lord"]] for p in kp["planets"]]
        pdf.data_table(["Planet", "H", "Sign", "Sign L", "Star L", "Sub L", "SS L"], kp_rows, [26, 14, 28, 28, 28, 29, 29], font_size=7.2)

    # ── NADI & LAL KITAB ────────────────────────────────────────────────────
    if want("traditions"):
        pdf.section_heading(lbl["traditions"], "Bhrigu Nadi directional trines & Lal Kitab Pakka Ghar view")
        bn = chart.get("bhrigu_nadi") or {}
        if bn.get("trine_groups"):
            tr_rows = [
                [
                    g.get("direction", "—"),
                    ", ".join(g.get("signs") or []),
                    ", ".join(f"{p['planet']} ({p['degree']:.1f}°)" for p in (g.get("planets_by_degree") or [])) or "Empty",
                ]
                for g in bn["trine_groups"]
            ]
            pdf.data_table(["Direction / Element", "Signs (1-5-9)", "Planets in Degree Order"], tr_rows, [36, 46, 100], font_size=7.0)
        lk = chart.get("lal_kitab")
        if lk and lk.get("planets"):
            lk_rows = [
                [
                    p["planet"],
                    f"H{p['house']}",
                    ", ".join(str(x) for x in p.get("pakka_ghar", [])),
                    f"{p.get('status', '')}" + (f" · Opposing: {', '.join(p['enemies_in_same_house'])}" if p.get("enemies_in_same_house") else ""),
                ]
                for p in lk["planets"]
            ]
            pdf.data_table(["Planet", "House", "Pakka Ghar", "Lal Kitab Note"], lk_rows, [28, 18, 28, 108], font_size=7.0)

    # ── SYNASTRY / KUNDALI MILAN ────────────────────────────────────────────
    if want("synastry") and synastry:
        from .relationship_pdf import render_relationship_pdf

        render_relationship_pdf(
            pdf, synastry, scope="complete", chart_style=chart_style,
            include_charts=include_charts, include_tables=include_tables,
            draw_vedic_chart=_draw_vedic_chart, gen_ts=gen_ts,
        )

    # ── REMEDIES & PLAYBOOK ─────────────────────────────────────────────────
    if want("playbook") and known and (chart.get("playbook") or {}).get("available"):
        pb = chart["playbook"]
        pdf.section_heading(lbl["playbook"], "Chart-driven Upayas, Gemstone Safety Check, Do's/Don'ts, Wealth & Career")
        for r in (pb.get("remedies") or [])[:4]:
            pdf.callout(
                f"{r['priority']}: {r['planet']} ({r['weekday']})",
                f"Lifestyle: {r['lifestyle']}\nMantra: {r['mantra']['text']} ({r['mantra']['count']})\nDana: {r['dana']}\nGemstone Safety: {r['gemstone']['gemstone']} — {r['gemstone']['label']}: {r['gemstone']['reason']}",
                accent=AMBER if r["gemstone"]["status"] == "avoid" else SAGE,
            )
        if pb.get("dos") or pb.get("donts"):
            d_rows = [[f"DO · {d['tag']}", d["title"], d["detail"]] for d in (pb.get("dos") or [])[:6]]
            d_rows += [[f"AVOID · {d['tag']}", d["title"], d["detail"]] for d in (pb.get("donts") or [])[:6]]
            pdf.data_table(["Type", "Action", "Detail"], d_rows, [32, 62, 88], font_size=6.9)
        if pb.get("wealth"):
            w = pb["wealth"]
            pdf.callout(f"Wealth Blueprint — {w['score']}/100 ({w['rating']})", f"{w.get('basis', '')}\nAccelerators: {'; '.join((w.get('accelerators') or [])[:3])}", accent=GOLD)
        if pb.get("excel"):
            ex = pb["excel"]
            pdf.callout(f"Career & Mastery — {ex.get('unfair_advantage', '')}", f"Work mode: {ex.get('work_mode', '')}\n90-Day Strategy: {ex.get('strategy_90_days', '')}", accent=NAVY)

    # ── GROUNDED CLASSICAL READINGS ─────────────────────────────────────────
    if want("readings"):
        pdf.section_heading(lbl["readings"], "Deterministic interpretations citing exact computed chart rules")
        for sec in (chart.get("interpretations") or {}).get("sections") or []:
            rows = [[p["heading"], p["citation"], p["text"]] for p in sec.get("points") or []]
            pdf.data_table([sec["title"][:34], "Citation", "Reading"], rows, [48, 46, 88], font_size=6.8)

    # ── AI CONVERSATION EXPORT ──────────────────────────────────────────────
    if (want("ai_conversation") or (is_all and include_ai)) and ai_history:
        pdf.section_heading(lbl["ai_conversation"], "Exported Q&A session grounded in verified chart data")
        for msg in ai_history:
            role = "Your Question" if msg.get("role") == "user" else f"JyotishVeda AI ({msg.get('model', 'grounded')})"
            pdf.callout(role, str(msg.get("content", ""))[:1800], accent=NAVY if msg.get("role") == "user" else GOLD)

    # ── GLOSSARY ────────────────────────────────────────────────────────────
    if want("glossary") or (is_all and include_glossary):
        pdf.section_heading(lbl["glossary"], "Plain-language reference for beginners & students")
        g_rows = [[t, hi if lang == "hi" else en] for t, en, hi in PDF_GLOSSARY]
        pdf.data_table(["Term", "Simple Explanation"], g_rows, [48, 134], font_size=7.2)

    # ── REFERENCES & LIMITATIONS ────────────────────────────────────────────
    if is_all and include_references:
        pdf.section_heading(lbl["references"], "Classical texts, astronomical engine, and ethical boundaries")
        pdf.callout(
            "Sources & Engine",
            "Astronomical Engine: Swiss Ephemeris 3 (DE441 built-in via pyswisseph3, Astrodienst AG; AGPL-3.0). "
            "Classical texts: Brihat Parashara Hora Shastra (BPHS), Brihat Jataka, Phaladeepika, Saravali, "
            "Jaimini Upadesha Sutras, Krishnamurti Paddhati (KP), Tajika Nilakanthi, and Muhurta Chintamani. "
            "Important: Traditional Jyotish interpretations are reflective and cultural, not scientifically proven predictions "
            "or substitutes for medical, legal, financial, or psychological professionals.",
            accent=NAVY,
        )

    return bytes(pdf.output())


def export_csv_bytes(chart: Dict[str, Any], dataset: str = "planets") -> bytes:
    """Export tabular chart datasets cleanly as UTF-8 CSV (with BOM for Excel Hindi support)."""
    buf = io.StringIO()
    w = csv.writer(buf)

    if dataset == "shadbala" and chart.get("shadbala"):
        w.writerow(["Rank", "Planet", "Sthana", "Dig", "Kala", "Chesta", "Naisargika", "Drik", "Total_Rupas", "Required_Rupas", "Ratio", "Meets_Baseline"])
        sb = chart["shadbala"]["shadbala"]
        for p in sorted(SEVEN_PLANETS, key=lambda x: sb[x]["rank"]):
            r = sb[p]
            w.writerow([r["rank"], p, r["sthana"], r["dig"], r["kala"], r["chesta"], r["naisargika"], r["drik"], r["total_rupas"], r["required_rupas"], r["ratio"], r["is_strong"]])
    elif dataset == "ashtakavarga" and chart.get("ashtakavarga"):
        w.writerow(["House", "Sign", "SAV_Bindus"] + list(chart["ashtakavarga"]["bav"].keys()))
        av = chart["ashtakavarga"]
        for item in av["sav_by_house"]:
            s_id = item["sign_id"]
            w.writerow([item["house"], SIGN_NAMES[s_id], item["bindus"]] + [av["bav"][p]["bindus"][s_id] for p in av["bav"]])
    elif dataset == "dashas" and (chart.get("dashas") or {}).get("vimshottari"):
        w.writerow(["Mahadasha", "Antardasha", "Start", "End"])
        for md in chart["dashas"]["vimshottari"]["mahadashas"]:
            for ad in md.get("antardashas", []):
                w.writerow([md["lord"], ad["lord"], ad["start"], ad["end"]])
    elif dataset == "yogas" and chart.get("yogas"):
        w.writerow(["Type", "Name", "Category_Or_Severity", "Strength_Or_Status", "Trigger", "Effect_Or_Cancellations", "Source"])
        for y in chart["yogas"]["yogas"]:
            w.writerow(["Yoga", y["name"], y["category"], y["strength"], y["reason"], y["effect"], y["source"]])
        for d in chart["yogas"]["doshas"]:
            w.writerow(["Dosha", d["name"], d["severity"], "Cancelled" if d["is_cancelled"] else "Active", d["reason"], "; ".join(d["cancellations"]), d["source"]])
    else:
        w.writerow(["Body", "Sign", "DMS", "Longitude_Deg", "House", "Nakshatra", "Pada", "Nakshatra_Lord", "Retrograde", "Dignity", "Combust", "Shadbala_Rupas", "Shadbala_Ratio"])
        if chart.get("houses"):
            a = chart["houses"]["ascendant"]
            w.writerow(["Ascendant", a["sign"], a["dms"], round(a["longitude"], 4), 1, a["nakshatra"], a["pada"], a["nakshatra_lord"], False, "—", False, "—", "—"])
        for p, pd in chart["planets"].items():
            st = (chart.get("states") or {}).get(p, {})
            sb = ((chart.get("shadbala") or {}).get("shadbala") or {}).get(p)
            w.writerow([
                p, pd["sign"], pd["dms"], round(pd["longitude"], 4), pd.get("house", ""),
                pd["nakshatra"], pd["pada"], pd.get("nakshatra_lord", ""),
                bool(pd.get("show_retro_badge")), st.get("dignity", ""),
                bool(st.get("is_combust")), sb["total_rupas"] if sb else "", sb["ratio"] if sb else "",
            ])
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


def export_json_bytes(chart: Dict[str, Any], extras: Optional[Dict[str, Any]] = None) -> bytes:
    """Export complete structured chart + optional user session payloads as formatted UTF-8 JSON."""
    payload = {
        "schema": "jyotishveda.export.v2",
        "exported_at_utc": datetime.now(timezone.utc).isoformat(),
        "chart": chart,
        **(extras or {}),
    }
    return json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
