"""Classical Vedic Astrology (Jyotisha) constants and reference tables.

All degree, sign, nakshatra, and dignity constants follow Brihat Parashara
Hora Shastra (BPHS), Surya Siddhanta, Jaimini Upadesha Sutras, and KP conventions.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

SIGNS: List[Dict] = [
    {"id": 0, "name": "Aries", "sanskrit": "Mesha", "abbr": "Ar", "lord": "Mars", "element": "Fire", "modality": "Movable", "gender": "Odd", "direction": "East", "tatva": "Agni", "varna": "Kshatriya"},
    {"id": 1, "name": "Taurus", "sanskrit": "Vrishabha", "abbr": "Ta", "lord": "Venus", "element": "Earth", "modality": "Fixed", "gender": "Even", "direction": "South", "tatva": "Prithvi", "varna": "Vaishya"},
    {"id": 2, "name": "Gemini", "sanskrit": "Mithuna", "abbr": "Ge", "lord": "Mercury", "element": "Air", "modality": "Dual", "gender": "Odd", "direction": "West", "tatva": "Vayu", "varna": "Shudra"},
    {"id": 3, "name": "Cancer", "sanskrit": "Karka", "abbr": "Cn", "lord": "Moon", "element": "Water", "modality": "Movable", "gender": "Even", "direction": "North", "tatva": "Jala", "varna": "Brahmin"},
    {"id": 4, "name": "Leo", "sanskrit": "Simha", "abbr": "Le", "lord": "Sun", "element": "Fire", "modality": "Fixed", "gender": "Odd", "direction": "East", "tatva": "Agni", "varna": "Kshatriya"},
    {"id": 5, "name": "Virgo", "sanskrit": "Kanya", "abbr": "Vi", "lord": "Mercury", "element": "Earth", "modality": "Dual", "gender": "Even", "direction": "South", "tatva": "Prithvi", "varna": "Vaishya"},
    {"id": 6, "name": "Libra", "sanskrit": "Tula", "abbr": "Li", "lord": "Venus", "element": "Air", "modality": "Movable", "gender": "Odd", "direction": "West", "tatva": "Vayu", "varna": "Shudra"},
    {"id": 7, "name": "Scorpio", "sanskrit": "Vrishchika", "abbr": "Sc", "lord": "Mars", "element": "Water", "modality": "Fixed", "gender": "Even", "direction": "North", "tatva": "Jala", "varna": "Brahmin"},
    {"id": 8, "name": "Sagittarius", "sanskrit": "Dhanu", "abbr": "Sg", "lord": "Jupiter", "element": "Fire", "modality": "Dual", "gender": "Odd", "direction": "East", "tatva": "Agni", "varna": "Kshatriya"},
    {"id": 9, "name": "Capricorn", "sanskrit": "Makara", "abbr": "Cp", "lord": "Saturn", "element": "Earth", "modality": "Movable", "gender": "Even", "direction": "South", "tatva": "Prithvi", "varna": "Vaishya"},
    {"id": 10, "name": "Aquarius", "sanskrit": "Kumbha", "abbr": "Aq", "lord": "Saturn", "element": "Air", "modality": "Fixed", "gender": "Odd", "direction": "West", "tatva": "Vayu", "varna": "Shudra"},
    {"id": 11, "name": "Pisces", "sanskrit": "Meena", "abbr": "Pi", "lord": "Jupiter", "element": "Water", "modality": "Dual", "gender": "Even", "direction": "North", "tatva": "Jala", "varna": "Brahmin"},
]

SIGN_NAMES = [s["name"] for s in SIGNS]
SIGN_SANSKRIT = [s["sanskrit"] for s in SIGNS]
SIGN_LORDS = [s["lord"] for s in SIGNS]

# Map planet -> signs owned (0-indexed)
PLANET_OWNED_SIGNS: Dict[str, List[int]] = {
    "Sun": [4],
    "Moon": [3],
    "Mars": [0, 7],
    "Mercury": [2, 5],
    "Jupiter": [8, 11],
    "Venus": [1, 6],
    "Saturn": [9, 10],
    "Rahu": [10],   # Co-lord in many traditions (secondary)
    "Ketu": [7],    # Co-lord in many traditions (secondary)
}

SEVEN_PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
NAVAGRAHA = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]

PLANET_META: Dict[str, Dict] = {
    "Sun": {"sanskrit": "Surya", "abbr": "Su", "symbol": "☉", "nature": "Malefic", "gender": "Male", "element": "Fire", "color": "#d97706", "natural_bala": 60.0, "tajika_orb": 15.0, "combust_orb": 0.0, "combust_orb_rx": 0.0, "karaka": "Soul, father, authority, vitality"},
    "Moon": {"sanskrit": "Chandra", "abbr": "Mo", "symbol": "☽", "nature": "Benefic", "gender": "Female", "element": "Water", "color": "#475569", "natural_bala": 51.43, "tajika_orb": 12.0, "combust_orb": 12.0, "combust_orb_rx": 12.0, "karaka": "Mind, mother, emotions, nourishment"},
    "Mars": {"sanskrit": "Mangala", "abbr": "Ma", "symbol": "♂", "nature": "Malefic", "gender": "Male", "element": "Fire", "color": "#dc2626", "natural_bala": 17.14, "tajika_orb": 8.0, "combust_orb": 17.0, "combust_orb_rx": 17.0, "karaka": "Energy, courage, siblings, land"},
    "Mercury": {"sanskrit": "Budha", "abbr": "Me", "symbol": "☿", "nature": "Benefic", "gender": "Neutral", "element": "Earth", "color": "#15803d", "natural_bala": 25.71, "tajika_orb": 7.0, "combust_orb": 14.0, "combust_orb_rx": 12.0, "karaka": "Intellect, speech, commerce, skill"},
    "Jupiter": {"sanskrit": "Guru", "abbr": "Ju", "symbol": "♃", "nature": "Benefic", "gender": "Male", "element": "Ether", "color": "#b45309", "natural_bala": 34.29, "tajika_orb": 9.0, "combust_orb": 11.0, "combust_orb_rx": 11.0, "karaka": "Wisdom, dharma, children, wealth"},
    "Venus": {"sanskrit": "Shukra", "abbr": "Ve", "symbol": "♀", "nature": "Benefic", "gender": "Female", "element": "Water", "color": "#9333ea", "natural_bala": 42.86, "tajika_orb": 7.0, "combust_orb": 10.0, "combust_orb_rx": 8.0, "karaka": "Harmony, spouse, arts, comforts"},
    "Saturn": {"sanskrit": "Shani", "abbr": "Sa", "symbol": "♄", "nature": "Malefic", "gender": "Neutral", "element": "Air", "color": "#1e3a8a", "natural_bala": 8.57, "tajika_orb": 9.0, "combust_orb": 15.0, "combust_orb_rx": 15.0, "karaka": "Discipline, karma, longevity, service"},
    "Rahu": {"sanskrit": "Rahu", "abbr": "Ra", "symbol": "☊", "nature": "Malefic", "gender": "Neutral", "element": "Air", "color": "#4338ca", "natural_bala": 0.0, "tajika_orb": 0.0, "combust_orb": 0.0, "combust_orb_rx": 0.0, "karaka": "Obsession, innovation, foreign, amplification"},
    "Ketu": {"sanskrit": "Ketu", "abbr": "Ke", "symbol": "☋", "nature": "Malefic", "gender": "Neutral", "element": "Fire", "color": "#7c2d12", "natural_bala": 0.0, "tajika_orb": 0.0, "combust_orb": 0.0, "combust_orb_rx": 0.0, "karaka": "Detachment, moksha, intuition, past mastery"},
}

# Exaltation (sign, exact deep exaltation degree), Debilitation is +180°
EXALTATION: Dict[str, Tuple[int, float]] = {
    "Sun": (0, 10.0),
    "Moon": (1, 3.0),
    "Mars": (9, 28.0),
    "Mercury": (5, 15.0),
    "Jupiter": (3, 5.0),
    "Venus": (11, 27.0),
    "Saturn": (6, 20.0),
    "Rahu": (1, 20.0),   # Classical majority (Taurus/Scorpio); noted in UI
    "Ketu": (7, 20.0),
}

# Debilitation sign (opposite of exaltation)
DEBILITATION: Dict[str, Tuple[int, float]] = {
    p: ((s + 6) % 12, deg) for p, (s, deg) in EXALTATION.items()
}

# Moolatrikona ranges: (sign_id, start_deg, end_deg) per BPHS
MOOLATRIKONA: Dict[str, Tuple[int, float, float]] = {
    "Sun": (4, 0.0, 20.0),
    "Moon": (1, 3.0, 30.0),
    "Mars": (0, 0.0, 12.0),
    "Mercury": (5, 15.0, 20.0),
    "Jupiter": (8, 0.0, 10.0),
    "Venus": (6, 0.0, 15.0),
    "Saturn": (10, 0.0, 20.0),
}

# Naisargika (Natural) Friendship per BPHS Ch. 3
NATURAL_FRIENDS: Dict[str, List[str]] = {
    "Sun": ["Moon", "Mars", "Jupiter"],
    "Moon": ["Sun", "Mercury"],
    "Mars": ["Sun", "Moon", "Jupiter"],
    "Mercury": ["Sun", "Venus"],
    "Jupiter": ["Sun", "Moon", "Mars"],
    "Venus": ["Mercury", "Saturn"],
    "Saturn": ["Mercury", "Venus"],
    "Rahu": ["Venus", "Saturn", "Mercury"],
    "Ketu": ["Mars", "Jupiter", "Venus"],
}

NATURAL_ENEMIES: Dict[str, List[str]] = {
    "Sun": ["Venus", "Saturn"],
    "Moon": [],
    "Mars": ["Mercury"],
    "Mercury": ["Moon"],
    "Jupiter": ["Mercury", "Venus"],
    "Venus": ["Sun", "Moon"],
    "Saturn": ["Sun", "Moon", "Mars"],
    "Rahu": ["Sun", "Moon", "Mars"],
    "Ketu": ["Sun", "Moon"],
}

NATURAL_NEUTRALS: Dict[str, List[str]] = {
    p: [o for o in NAVAGRAHA if o != p and o not in NATURAL_FRIENDS[p] and o not in NATURAL_ENEMIES[p]]
    for p in NAVAGRAHA
}

# 27 Nakshatras with classical matching & Panchanga attributes
# Each tuple: name, lord, deity, gana, yoni, yoni_gender, nadi, varna, vashya_tag, rajju, symbol
NAKSHATRAS: List[Dict] = [
    {"id": 0, "name": "Ashwini", "lord": "Ketu", "deity": "Ashwini Kumaras", "gana": "Deva", "yoni": "Horse", "yoni_gender": "M", "nadi": "Adi", "varna": "Vaishya", "rajju": "Pada", "symbol": "Horse head"},
    {"id": 1, "name": "Bharani", "lord": "Venus", "deity": "Yama", "gana": "Manushya", "yoni": "Elephant", "yoni_gender": "M", "nadi": "Madhya", "varna": "Mleccha", "rajju": "Kati", "symbol": "Yoni"},
    {"id": 2, "name": "Krittika", "lord": "Sun", "deity": "Agni", "gana": "Rakshasa", "yoni": "Sheep", "yoni_gender": "F", "nadi": "Antya", "varna": "Brahmin", "rajju": "Nabhi", "symbol": "Razor / Flame"},
    {"id": 3, "name": "Rohini", "lord": "Moon", "deity": "Brahma / Prajapati", "gana": "Manushya", "yoni": "Serpent", "yoni_gender": "M", "nadi": "Antya", "varna": "Shudra", "rajju": "Kantha", "symbol": "Chariot / Ox cart"},
    {"id": 4, "name": "Mrigashira", "lord": "Mars", "deity": "Soma", "gana": "Deva", "yoni": "Serpent", "yoni_gender": "F", "nadi": "Madhya", "varna": "Servant", "rajju": "Siro", "symbol": "Deer head"},
    {"id": 5, "name": "Ardra", "lord": "Rahu", "deity": "Rudra", "gana": "Manushya", "yoni": "Dog", "yoni_gender": "F", "nadi": "Adi", "varna": "Butcher", "rajju": "Kantha", "symbol": "Teardrop / Diamond"},
    {"id": 6, "name": "Punarvasu", "lord": "Jupiter", "deity": "Aditi", "gana": "Deva", "yoni": "Cat", "yoni_gender": "F", "nadi": "Adi", "varna": "Vaishya", "rajju": "Nabhi", "symbol": "Bow & Quiver"},
    {"id": 7, "name": "Pushya", "lord": "Saturn", "deity": "Brihaspati", "gana": "Deva", "yoni": "Sheep", "yoni_gender": "M", "nadi": "Madhya", "varna": "Kshatriya", "rajju": "Kati", "symbol": "Lotus / Udder"},
    {"id": 8, "name": "Ashlesha", "lord": "Mercury", "deity": "Nagas", "gana": "Rakshasa", "yoni": "Cat", "yoni_gender": "M", "nadi": "Antya", "varna": "Mleccha", "rajju": "Pada", "symbol": "Coiled serpent"},
    {"id": 9, "name": "Magha", "lord": "Ketu", "deity": "Pitris", "gana": "Rakshasa", "yoni": "Rat", "yoni_gender": "M", "nadi": "Antya", "varna": "Shudra", "rajju": "Pada", "symbol": "Royal throne"},
    {"id": 10, "name": "Purva Phalguni", "lord": "Venus", "deity": "Bhaga", "gana": "Manushya", "yoni": "Rat", "yoni_gender": "F", "nadi": "Madhya", "varna": "Brahmin", "rajju": "Kati", "symbol": "Hammock / Couch"},
    {"id": 11, "name": "Uttara Phalguni", "lord": "Sun", "deity": "Aryaman", "gana": "Manushya", "yoni": "Cow", "yoni_gender": "M", "nadi": "Adi", "varna": "Kshatriya", "rajju": "Nabhi", "symbol": "Bed legs"},
    {"id": 12, "name": "Hasta", "lord": "Moon", "deity": "Savitar", "gana": "Deva", "yoni": "Buffalo", "yoni_gender": "F", "nadi": "Adi", "varna": "Vaishya", "rajju": "Kantha", "symbol": "Open hand"},
    {"id": 13, "name": "Chitra", "lord": "Mars", "deity": "Vishwakarma", "gana": "Rakshasa", "yoni": "Tiger", "yoni_gender": "F", "nadi": "Madhya", "varna": "Servant", "rajju": "Siro", "symbol": "Bright jewel"},
    {"id": 14, "name": "Swati", "lord": "Rahu", "deity": "Vayu", "gana": "Deva", "yoni": "Buffalo", "yoni_gender": "M", "nadi": "Antya", "varna": "Butcher", "rajju": "Kantha", "symbol": "Young sprout"},
    {"id": 15, "name": "Vishakha", "lord": "Jupiter", "deity": "Indragni", "gana": "Rakshasa", "yoni": "Tiger", "yoni_gender": "M", "nadi": "Antya", "varna": "Mleccha", "rajju": "Nabhi", "symbol": "Triumphal arch"},
    {"id": 16, "name": "Anuradha", "lord": "Saturn", "deity": "Mitra", "gana": "Deva", "yoni": "Deer", "yoni_gender": "F", "nadi": "Madhya", "varna": "Shudra", "rajju": "Kati", "symbol": "Lotus"},
    {"id": 17, "name": "Jyeshtha", "lord": "Mercury", "deity": "Indra", "gana": "Rakshasa", "yoni": "Deer", "yoni_gender": "M", "nadi": "Adi", "varna": "Servant", "rajju": "Pada", "symbol": "Earring / Umbrella"},
    {"id": 18, "name": "Mula", "lord": "Ketu", "deity": "Nirriti", "gana": "Rakshasa", "yoni": "Dog", "yoni_gender": "M", "nadi": "Adi", "varna": "Butcher", "rajju": "Pada", "symbol": "Tied roots"},
    {"id": 19, "name": "Purva Ashadha", "lord": "Venus", "deity": "Apah", "gana": "Manushya", "yoni": "Monkey", "yoni_gender": "M", "nadi": "Madhya", "varna": "Brahmin", "rajju": "Kati", "symbol": "Elephant tusk / Fan"},
    {"id": 20, "name": "Uttara Ashadha", "lord": "Sun", "deity": "Vishvedevas", "gana": "Manushya", "yoni": "Mongoose", "yoni_gender": "M", "nadi": "Antya", "varna": "Kshatriya", "rajju": "Nabhi", "symbol": "Elephant tusk"},
    {"id": 21, "name": "Shravana", "lord": "Moon", "deity": "Vishnu", "gana": "Deva", "yoni": "Monkey", "yoni_gender": "F", "nadi": "Antya", "varna": "Mleccha", "rajju": "Kantha", "symbol": "Ear / Three footprints"},
    {"id": 22, "name": "Dhanishta", "lord": "Mars", "deity": "Vasus", "gana": "Rakshasa", "yoni": "Lion", "yoni_gender": "F", "nadi": "Madhya", "varna": "Servant", "rajju": "Siro", "symbol": "Drum / Flute"},
    {"id": 23, "name": "Shatabhisha", "lord": "Rahu", "deity": "Varuna", "gana": "Rakshasa", "yoni": "Horse", "yoni_gender": "F", "nadi": "Adi", "varna": "Butcher", "rajju": "Kantha", "symbol": "Empty circle"},
    {"id": 24, "name": "Purva Bhadrapada", "lord": "Jupiter", "deity": "Aja Ekapada", "gana": "Manushya", "yoni": "Lion", "yoni_gender": "M", "nadi": "Adi", "varna": "Brahmin", "rajju": "Nabhi", "symbol": "Sword / Funeral cot"},
    {"id": 25, "name": "Uttara Bhadrapada", "lord": "Saturn", "deity": "Ahirbudhnya", "gana": "Manushya", "yoni": "Cow", "yoni_gender": "F", "nadi": "Madhya", "varna": "Kshatriya", "rajju": "Kati", "symbol": "Twins / Back cot"},
    {"id": 26, "name": "Revati", "lord": "Mercury", "deity": "Pushan", "gana": "Deva", "yoni": "Elephant", "yoni_gender": "F", "nadi": "Antya", "varna": "Shudra", "rajju": "Pada", "symbol": "Fish / Drum"},
]

NAKSHATRA_SPAN = 360.0 / 27.0  # 13°20' = 13.3333333333...
PADA_SPAN = NAKSHATRA_SPAN / 4.0  # 3°20'

# Vimshottari Dasha sequence & durations (sum = 120 years)
VIMSHOTTARI_ORDER: List[Tuple[str, float]] = [
    ("Ketu", 7.0),
    ("Venus", 20.0),
    ("Sun", 6.0),
    ("Moon", 10.0),
    ("Mars", 7.0),
    ("Rahu", 18.0),
    ("Jupiter", 16.0),
    ("Saturn", 19.0),
    ("Mercury", 17.0),
]
VIMSHOTTARI_MAP: Dict[str, float] = dict(VIMSHOTTARI_ORDER)

# Yogini Dasha sequence & durations (sum = 36 years)
YOGINI_ORDER: List[Tuple[str, str, float]] = [
    ("Mangala", "Moon", 1.0),
    ("Pingala", "Sun", 2.0),
    ("Dhanya", "Jupiter", 3.0),
    ("Bhramari", "Mars", 4.0),
    ("Bhadrika", "Mercury", 5.0),
    ("Ulka", "Saturn", 6.0),
    ("Siddha", "Venus", 7.0),
    ("Sankata", "Rahu", 8.0),
]

# Ashtottari Dasha sequence & durations (sum = 108 years, no Ketu)
ASHTOTTARI_ORDER: List[Tuple[str, float]] = [
    ("Sun", 6.0),
    ("Moon", 15.0),
    ("Mars", 8.0),
    ("Mercury", 17.0),
    ("Saturn", 10.0),
    ("Jupiter", 19.0),
    ("Rahu", 12.0),
    ("Venus", 21.0),
]

TITHI_NAMES = [
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima",
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Amavasya",
]

NITYA_YOGA_NAMES = [
    "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda",
    "Sukarma", "Dhriti", "Shula", "Ganda", "Vriddhi", "Dhruva", "Vyaghata",
    "Harshana", "Vajra", "Siddhi", "Vyatipata", "Variyan", "Parigha", "Shiva",
    "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma", "Indra", "Vaidhriti",
]

MOVABLE_KARANAS = ["Bava", "Balava", "Kaulava", "Taitila", "Gara", "Vanija", "Vishti (Bhadra)"]
FIXED_KARANAS = {0: "Kimstughna", 57: "Shakuni", 58: "Chatushpada", 59: "Naga"}

VARA_NAMES = [
    {"name": "Ravivara", "english": "Sunday", "lord": "Sun"},
    {"name": "Somavara", "english": "Monday", "lord": "Moon"},
    {"name": "Mangalavara", "english": "Tuesday", "lord": "Mars"},
    {"name": "Budhavara", "english": "Wednesday", "lord": "Mercury"},
    {"name": "Guruvara", "english": "Thursday", "lord": "Jupiter"},
    {"name": "Shukravara", "english": "Friday", "lord": "Venus"},
    {"name": "Shanivara", "english": "Saturday", "lord": "Saturn"},
]

# Chaldean planetary order for Horas (descending orbital period)
CHALDEAN_ORDER = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon"]

# Choghadiya types
CHOGHADIYA_QUALITIES = {
    "Amrit": "Excellent",
    "Shubh": "Auspicious",
    "Labh": "Gainful",
    "Char": "Neutral/Move",
    "Rog": "Inauspicious",
    "Kaal": "Inauspicious",
    "Udveg": "Anxiety/Avoid",
}

MASA_NAMES = [
    "Chaitra", "Vaishakha", "Jyeshtha", "Ashadha", "Shravana", "Bhadrapada",
    "Ashwin", "Kartika", "Margashirsha", "Pausha", "Magha", "Phalguna",
]

RITU_NAMES = ["Vasanta (Spring)", "Grishma (Summer)", "Varsha (Monsoon)", "Sharad (Autumn)", "Hemanta (Pre-winter)", "Shishira (Winter)"]

SAMVATSARA_NAMES = [
    "Prabhava", "Vibhava", "Shukla", "Pramodoota", "Prajothpatti", "Angirasa",
    "Shrimukha", "Bhava", "Yuva", "Dhatu", "Ishvara", "Bahudhanya",
    "Pramathi", "Vikrama", "Vrisha", "Chitrabhanu", "Svabhanu", "Tarana",
    "Parthiva", "Vyaya", "Sarvajit", "Sarvadhari", "Virodhi", "Vikrita",
    "Khara", "Nandana", "Vijaya", "Jaya", "Manmatha", "Durmukhi",
    "Hevilambi", "Vilambi", "Vikari", "Sharvari", "Plava", "Shubhakritu",
    "Shobhakritu", "Krodhi", "Vishvavasu", "Parabhava", "Plavanga", "Kilaka",
    "Saumya", "Sadharana", "Virodhikritu", "Paridhavi", "Pramadicha", "Ananda",
    "Rakshasa", "Nala", "Pingala", "Kalayukti", "Siddharthi", "Raudra",
    "Durmathi", "Dundubhi", "Rudhirodgari", "Raktakshi", "Krodhana", "Akshaya",
]

HOUSE_SIGNIFICATIONS: List[Dict] = [
    {"house": 1, "name": "Tanu Bhava", "theme": "Self, Body & Vitality", "areas": "Personality, physical constitution, appearance, beginnings, fame"},
    {"house": 2, "name": "Dhana Bhava", "theme": "Wealth, Family & Speech", "areas": "Accumulated wealth, family lineage, voice, food, values, early education"},
    {"house": 3, "name": "Sahaja Bhava", "theme": "Courage, Siblings & Effort", "areas": "Willpower, younger siblings, short travel, communication, crafts, hands"},
    {"house": 4, "name": "Sukha Bhava", "theme": "Home, Mother & Peace", "areas": "Emotional happiness, mother, property, vehicles, foundational learning"},
    {"house": 5, "name": "Putra Bhava", "theme": "Intellect, Creativity & Progeny", "areas": "Purva punya, wisdom, children, romance, mantra, speculation"},
    {"house": 6, "name": "Ari Bhava", "theme": "Service, Health & Obstacles", "areas": "Daily work, immunity, enemies, debts, litigation, pets, perseverance"},
    {"house": 7, "name": "Yuvati Bhava", "theme": "Partnership & Marriage", "areas": "Spouse, business partners, contracts, public relations, foreign travel"},
    {"house": 8, "name": "Randhra Bhava", "theme": "Transformation & Occult", "areas": "Longevity, inheritance, sudden shifts, research, tantra, resilience"},
    {"house": 9, "name": "Dharma Bhava", "theme": "Fortune, Guru & Dharma", "areas": "Higher philosophy, teachers, father, long pilgrimage, ethics, grace"},
    {"house": 10, "name": "Karma Bhava", "theme": "Career & Status", "areas": "Profession, authority, public legacy, deeds, government, reputation"},
    {"house": 11, "name": "Labha Bhava", "theme": "Gains, Networks & Wishes", "areas": "Income, elder siblings, communities, honors, fulfillment of desires"},
    {"house": 12, "name": "Vyaya Bhava", "theme": "Liberation, Loss & Foreign", "areas": "Moksha, expenditure, sleep, solitude, foreign residence, charity"},
]

# 60 Shashtiamsa (D60) deities (for odd signs; reversed for even signs)
D60_DEITIES = [
    "Ghora", "Rakshasa", "Deva", "Kubera", "Yaksha", "Kinnara", "Bhrashta", "Kulaghna",
    "Garala", "Vahni", "Maya", "Purishaka", "Apampati", "Marut", "Kala", "Sarpa",
    "Amrita", "Indu", "Mridu", "Komala", "Heramba", "Brahma", "Vishnu", "Maheshwara",
    "Deva", "Ardra", "Kalinasha", "Kshiteesha", "Kamalakara", "Gulika", "Mrityu", "Kala",
    "Davagni", "Ghora", "Yama", "Kantaka", "Sudha", "Amrita", "Purnachandra", "Vishadagdha",
    "Kulanasha", "Vamshakshaya", "Utpata", "Kala", "Saumya", "Komala", "Sheetala", "Karaladamshtra",
    "Chandramukhi", "Praveena", "Kalapavaka", "Dandayudha", "Nirmala", "Saumya", "Krura", "Atisheetala",
    "Amrita", "Payodhi", "Bhramana", "Chandrarekha",
]

# Pushkara Navamsa sign-pada (1-indexed navamsa within sign? Better: exact sign%3 element-based degrees)
# Fire (Ar, Le, Sg): 20°-23°20', 26°40'-30° (7th & 9th navamsa)
# Earth (Ta, Vi, Cp): 6°40'-10°, 13°20'-16°40' (3rd & 5th navamsa)
# Air (Ge, Li, Aq): 16°40'-20°, 23°20'-26°40' (6th & 8th navamsa)
# Water (Cn, Sc, Pi): 0°-3°20', 6°40'-10° (1st & 3rd navamsa)
PUSHKARA_NAVAMSA_INDICES: Dict[str, List[int]] = {
    "Fire": [6, 8],    # 0-indexed navamsa within sign
    "Earth": [2, 4],
    "Air": [5, 7],
    "Water": [0, 2],
}

# Pushkara Bhaga exact degree (per sign element)
PUSHKARA_BHAGA_DEGREE: Dict[str, float] = {
    "Fire": 21.0,
    "Earth": 14.0,
    "Air": 24.0,
    "Water": 7.0,
}

# Tara Bala names (1..9 cycle)
TARA_NAMES = [
    ("Janma", "Birth — Caution/Vitality"),
    ("Sampat", "Wealth — Auspicious"),
    ("Vipat", "Danger — Avoid"),
    ("Kshema", "Well-being — Auspicious"),
    ("Pratyak", "Obstacles — Avoid"),
    ("Sadhaka", "Achievement — Very Auspicious"),
    ("Naidhana", "Loss/End — Avoid"),
    ("Mitra", "Friend — Auspicious"),
    ("Parama Mitra", "Great Friend — Very Auspicious"),
]

# Lal Kitab Pakka Ghar (Permanent house) & Exalt/Debil houses (1-indexed)
LAL_KITAB_RULES: Dict[str, Dict] = {
    "Sun": {"pakka_ghar": [1], "exalt_house": 1, "debil_house": 7, "friends": ["Moon", "Mars", "Jupiter"], "enemies": ["Venus", "Saturn", "Rahu", "Ketu"]},
    "Moon": {"pakka_ghar": [4], "exalt_house": 2, "debil_house": 8, "friends": ["Sun", "Mercury"], "enemies": ["Rahu", "Ketu"]},
    "Mars": {"pakka_ghar": [3, 8], "exalt_house": 10, "debil_house": 4, "friends": ["Sun", "Moon", "Jupiter"], "enemies": ["Mercury", "Ketu"]},
    "Mercury": {"pakka_ghar": [7], "exalt_house": 6, "debil_house": 12, "friends": ["Sun", "Venus", "Rahu"], "enemies": ["Moon"]},
    "Jupiter": {"pakka_ghar": [2, 5, 9, 11, 12], "exalt_house": 4, "debil_house": 10, "friends": ["Sun", "Moon", "Mars"], "enemies": ["Mercury", "Venus", "Rahu"]},
    "Venus": {"pakka_ghar": [7], "exalt_house": 12, "debil_house": 6, "friends": ["Mercury", "Saturn", "Ketu"], "enemies": ["Sun", "Moon", "Rahu"]},
    "Saturn": {"pakka_ghar": [8, 10, 11], "exalt_house": 7, "debil_house": 1, "friends": ["Mercury", "Venus", "Rahu"], "enemies": ["Sun", "Moon", "Mars"]},
    "Rahu": {"pakka_ghar": [12], "exalt_house": 3, "debil_house": 9, "friends": ["Mercury", "Saturn", "Ketu"], "enemies": ["Sun", "Moon", "Mars", "Jupiter", "Venus"]},
    "Ketu": {"pakka_ghar": [6], "exalt_house": 9, "debil_house": 3, "friends": ["Venus", "Rahu", "Saturn"], "enemies": ["Sun", "Moon", "Mars"]},
}

# Ayanamsa catalog
AYANAMSA_OPTIONS = [
    {"id": "lahiri", "label": "Lahiri (Chitrapaksha)", "note": "Official Indian Calendar Reform Committee standard"},
    {"id": "true_citra", "label": "True Chitrapaksha", "note": "Anchored strictly to Spica at 0° Libra"},
    {"id": "raman", "label": "B.V. Raman", "note": "Classic Raman ayanamsa (widely used in South India)"},
    {"id": "kp", "label": "Krishnamurti (KP)", "note": "Standard KP Paddhati ayanamsa"},
    {"id": "yukteshwar", "label": "Sri Yukteshwar", "note": "Holy Science ayanamsa"},
    {"id": "pushya", "label": "Pushya Paksha", "note": "Anchored to Delta Cancri (Pushya) at 106°"},
    {"id": "fagan_bradley", "label": "Fagan-Bradley", "note": "Western sidereal standard"},
    {"id": "surya_siddhanta", "label": "Surya Siddhanta", "note": "Classical Surya Siddhanta reference"},
]

HOUSE_SYSTEM_OPTIONS = [
    {"id": "whole_sign", "label": "Whole Sign (Rashi-Bhava)", "note": "Default classical BPHS & Jaimini house model"},
    {"id": "sripati", "label": "Sripati (Bhava Chalit)", "note": "Classical unequal cuspal midpoint system"},
    {"id": "equal", "label": "Equal House (from Asc)", "note": "30° segments anchored to exact Ascendant degree"},
    {"id": "placidus", "label": "Placidus (KP)", "note": "Used in Krishnamurti Paddhati (unstable above polar circles)"},
]
