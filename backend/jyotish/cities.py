"""Offline gazetteer of Indian & international cities for zero-dependency reliability.

Coordinates are WGS84 decimal degrees (North +, East +).
"""

from __future__ import annotations

from typing import Dict, List

CITIES: List[Dict] = [
    # India - Metros & Major Cities
    {"name": "New Delhi", "state": "Delhi", "country": "India", "lat": 28.6139, "lon": 77.2090, "tz": "Asia/Kolkata"},
    {"name": "Mumbai", "state": "Maharashtra", "country": "India", "lat": 19.0760, "lon": 72.8777, "tz": "Asia/Kolkata"},
    {"name": "Bengaluru", "state": "Karnataka", "country": "India", "lat": 12.9716, "lon": 77.5946, "tz": "Asia/Kolkata"},
    {"name": "Chennai", "state": "Tamil Nadu", "country": "India", "lat": 13.0827, "lon": 80.2707, "tz": "Asia/Kolkata"},
    {"name": "Kolkata", "state": "West Bengal", "country": "India", "lat": 22.5726, "lon": 88.3639, "tz": "Asia/Kolkata"},
    {"name": "Hyderabad", "state": "Telangana", "country": "India", "lat": 17.3850, "lon": 78.4867, "tz": "Asia/Kolkata"},
    {"name": "Pune", "state": "Maharashtra", "country": "India", "lat": 18.5204, "lon": 73.8567, "tz": "Asia/Kolkata"},
    {"name": "Ahmedabad", "state": "Gujarat", "country": "India", "lat": 23.0225, "lon": 72.5714, "tz": "Asia/Kolkata"},
    {"name": "Jaipur", "state": "Rajasthan", "country": "India", "lat": 26.9124, "lon": 75.7873, "tz": "Asia/Kolkata"},
    {"name": "Lucknow", "state": "Uttar Pradesh", "country": "India", "lat": 26.8467, "lon": 80.9462, "tz": "Asia/Kolkata"},
    {"name": "Varanasi", "state": "Uttar Pradesh", "country": "India", "lat": 25.3176, "lon": 82.9739, "tz": "Asia/Kolkata"},
    {"name": "Ujjain", "state": "Madhya Pradesh", "country": "India", "lat": 23.1765, "lon": 75.7885, "tz": "Asia/Kolkata"},
    {"name": "Ayodhya", "state": "Uttar Pradesh", "country": "India", "lat": 26.7922, "lon": 82.1998, "tz": "Asia/Kolkata"},
    {"name": "Mathura", "state": "Uttar Pradesh", "country": "India", "lat": 27.4924, "lon": 77.6737, "tz": "Asia/Kolkata"},
    {"name": "Haridwar", "state": "Uttarakhand", "country": "India", "lat": 29.9457, "lon": 78.1642, "tz": "Asia/Kolkata"},
    {"name": "Rishikesh", "state": "Uttarakhand", "country": "India", "lat": 30.0869, "lon": 78.2676, "tz": "Asia/Kolkata"},
    {"name": "Prayagraj", "state": "Uttar Pradesh", "country": "India", "lat": 25.4358, "lon": 81.8463, "tz": "Asia/Kolkata"},
    {"name": "Kanpur", "state": "Uttar Pradesh", "country": "India", "lat": 26.4499, "lon": 80.3319, "tz": "Asia/Kolkata"},
    {"name": "Agra", "state": "Uttar Pradesh", "country": "India", "lat": 27.1767, "lon": 78.0081, "tz": "Asia/Kolkata"},
    {"name": "Noida", "state": "Uttar Pradesh", "country": "India", "lat": 28.5355, "lon": 77.3910, "tz": "Asia/Kolkata"},
    {"name": "Gurugram", "state": "Haryana", "country": "India", "lat": 28.4595, "lon": 77.0266, "tz": "Asia/Kolkata"},
    {"name": "Chandigarh", "state": "Chandigarh", "country": "India", "lat": 30.7333, "lon": 76.7794, "tz": "Asia/Kolkata"},
    {"name": "Amritsar", "state": "Punjab", "country": "India", "lat": 31.6340, "lon": 74.8723, "tz": "Asia/Kolkata"},
    {"name": "Ludhiana", "state": "Punjab", "country": "India", "lat": 30.9010, "lon": 75.8573, "tz": "Asia/Kolkata"},
    {"name": "Jalandhar", "state": "Punjab", "country": "India", "lat": 31.3260, "lon": 75.5762, "tz": "Asia/Kolkata"},
    {"name": "Dehradun", "state": "Uttarakhand", "country": "India", "lat": 30.3165, "lon": 78.0322, "tz": "Asia/Kolkata"},
    {"name": "Shimla", "state": "Himachal Pradesh", "country": "India", "lat": 31.1048, "lon": 77.1734, "tz": "Asia/Kolkata"},
    {"name": "Jammu", "state": "Jammu & Kashmir", "country": "India", "lat": 32.7266, "lon": 74.8570, "tz": "Asia/Kolkata"},
    {"name": "Srinagar", "state": "Jammu & Kashmir", "country": "India", "lat": 34.0837, "lon": 74.7973, "tz": "Asia/Kolkata"},
    {"name": "Jodhpur", "state": "Rajasthan", "country": "India", "lat": 26.2389, "lon": 73.0243, "tz": "Asia/Kolkata"},
    {"name": "Udaipur", "state": "Rajasthan", "country": "India", "lat": 24.5854, "lon": 73.7125, "tz": "Asia/Kolkata"},
    {"name": "Kota", "state": "Rajasthan", "country": "India", "lat": 25.2138, "lon": 75.8648, "tz": "Asia/Kolkata"},
    {"name": "Bikaner", "state": "Rajasthan", "country": "India", "lat": 28.0229, "lon": 73.3119, "tz": "Asia/Kolkata"},
    {"name": "Ajmer", "state": "Rajasthan", "country": "India", "lat": 26.4499, "lon": 74.6399, "tz": "Asia/Kolkata"},
    {"name": "Bhopal", "state": "Madhya Pradesh", "country": "India", "lat": 23.2599, "lon": 77.4126, "tz": "Asia/Kolkata"},
    {"name": "Indore", "state": "Madhya Pradesh", "country": "India", "lat": 22.7196, "lon": 75.8577, "tz": "Asia/Kolkata"},
    {"name": "Jabalpur", "state": "Madhya Pradesh", "country": "India", "lat": 23.1815, "lon": 79.9864, "tz": "Asia/Kolkata"},
    {"name": "Gwalior", "state": "Madhya Pradesh", "country": "India", "lat": 26.2183, "lon": 78.1828, "tz": "Asia/Kolkata"},
    {"name": "Surat", "state": "Gujarat", "country": "India", "lat": 21.1702, "lon": 72.8311, "tz": "Asia/Kolkata"},
    {"name": "Vadodara", "state": "Gujarat", "country": "India", "lat": 22.3072, "lon": 73.1812, "tz": "Asia/Kolkata"},
    {"name": "Rajkot", "state": "Gujarat", "country": "India", "lat": 22.3039, "lon": 70.8022, "tz": "Asia/Kolkata"},
    {"name": "Dwarka", "state": "Gujarat", "country": "India", "lat": 22.2442, "lon": 68.9685, "tz": "Asia/Kolkata"},
    {"name": "Nagpur", "state": "Maharashtra", "country": "India", "lat": 21.1458, "lon": 79.0882, "tz": "Asia/Kolkata"},
    {"name": "Nashik", "state": "Maharashtra", "country": "India", "lat": 19.9975, "lon": 73.7898, "tz": "Asia/Kolkata"},
    {"name": "Chhatrapati Sambhajinagar", "state": "Maharashtra", "country": "India", "lat": 19.8762, "lon": 75.3433, "tz": "Asia/Kolkata"},
    {"name": "Kolhapur", "state": "Maharashtra", "country": "India", "lat": 16.7050, "lon": 74.2433, "tz": "Asia/Kolkata"},
    {"name": "Panaji", "state": "Goa", "country": "India", "lat": 15.4909, "lon": 73.8278, "tz": "Asia/Kolkata"},
    {"name": "Patna", "state": "Bihar", "country": "India", "lat": 25.5941, "lon": 85.1376, "tz": "Asia/Kolkata"},
    {"name": "Gaya", "state": "Bihar", "country": "India", "lat": 24.7914, "lon": 85.0002, "tz": "Asia/Kolkata"},
    {"name": "Ranchi", "state": "Jharkhand", "country": "India", "lat": 23.3441, "lon": 85.3096, "tz": "Asia/Kolkata"},
    {"name": "Jamshedpur", "state": "Jharkhand", "country": "India", "lat": 22.8046, "lon": 86.2029, "tz": "Asia/Kolkata"},
    {"name": "Raipur", "state": "Chhattisgarh", "country": "India", "lat": 21.2514, "lon": 81.6296, "tz": "Asia/Kolkata"},
    {"name": "Bhubaneswar", "state": "Odisha", "country": "India", "lat": 20.2961, "lon": 85.8245, "tz": "Asia/Kolkata"},
    {"name": "Puri", "state": "Odisha", "country": "India", "lat": 19.8135, "lon": 85.8312, "tz": "Asia/Kolkata"},
    {"name": "Cuttack", "state": "Odisha", "country": "India", "lat": 20.4625, "lon": 85.8830, "tz": "Asia/Kolkata"},
    {"name": "Guwahati", "state": "Assam", "country": "India", "lat": 26.1445, "lon": 91.7362, "tz": "Asia/Kolkata"},
    {"name": "Shillong", "state": "Meghalaya", "country": "India", "lat": 25.5788, "lon": 91.8933, "tz": "Asia/Kolkata"},
    {"name": "Gangtok", "state": "Sikkim", "country": "India", "lat": 27.3389, "lon": 88.6065, "tz": "Asia/Kolkata"},
    {"name": "Imphal", "state": "Manipur", "country": "India", "lat": 24.8170, "lon": 93.9368, "tz": "Asia/Kolkata"},
    {"name": "Agartala", "state": "Tripura", "country": "India", "lat": 23.8315, "lon": 91.2868, "tz": "Asia/Kolkata"},
    {"name": "Siliguri", "state": "West Bengal", "country": "India", "lat": 26.7271, "lon": 88.3953, "tz": "Asia/Kolkata"},
    {"name": "Visakhapatnam", "state": "Andhra Pradesh", "country": "India", "lat": 17.6868, "lon": 83.2185, "tz": "Asia/Kolkata"},
    {"name": "Vijayawada", "state": "Andhra Pradesh", "country": "India", "lat": 16.5062, "lon": 80.6480, "tz": "Asia/Kolkata"},
    {"name": "Tirupati", "state": "Andhra Pradesh", "country": "India", "lat": 13.6288, "lon": 79.4192, "tz": "Asia/Kolkata"},
    {"name": "Mysuru", "state": "Karnataka", "country": "India", "lat": 12.2958, "lon": 76.6394, "tz": "Asia/Kolkata"},
    {"name": "Mangaluru", "state": "Karnataka", "country": "India", "lat": 12.9141, "lon": 74.8560, "tz": "Asia/Kolkata"},
    {"name": "Hubballi", "state": "Karnataka", "country": "India", "lat": 15.3647, "lon": 75.1240, "tz": "Asia/Kolkata"},
    {"name": "Coimbatore", "state": "Tamil Nadu", "country": "India", "lat": 11.0168, "lon": 76.9558, "tz": "Asia/Kolkata"},
    {"name": "Madurai", "state": "Tamil Nadu", "country": "India", "lat": 9.9252, "lon": 78.1198, "tz": "Asia/Kolkata"},
    {"name": "Tiruchirappalli", "state": "Tamil Nadu", "country": "India", "lat": 10.7905, "lon": 78.7047, "tz": "Asia/Kolkata"},
    {"name": "Kanchipuram", "state": "Tamil Nadu", "country": "India", "lat": 12.8342, "lon": 79.7036, "tz": "Asia/Kolkata"},
    {"name": "Rameswaram", "state": "Tamil Nadu", "country": "India", "lat": 9.2876, "lon": 79.3129, "tz": "Asia/Kolkata"},
    {"name": "Kanyakumari", "state": "Tamil Nadu", "country": "India", "lat": 8.0883, "lon": 77.5385, "tz": "Asia/Kolkata"},
    {"name": "Kochi", "state": "Kerala", "country": "India", "lat": 9.9312, "lon": 76.2673, "tz": "Asia/Kolkata"},
    {"name": "Thiruvananthapuram", "state": "Kerala", "country": "India", "lat": 8.5241, "lon": 76.9366, "tz": "Asia/Kolkata"},
    {"name": "Kozhikode", "state": "Kerala", "country": "India", "lat": 11.2588, "lon": 75.7804, "tz": "Asia/Kolkata"},
    {"name": "Thrissur", "state": "Kerala", "country": "India", "lat": 10.5276, "lon": 76.2144, "tz": "Asia/Kolkata"},
    {"name": "Puducherry", "state": "Puducherry", "country": "India", "lat": 11.9416, "lon": 79.8083, "tz": "Asia/Kolkata"},
    {"name": "Port Blair", "state": "Andaman & Nicobar", "country": "India", "lat": 11.6234, "lon": 92.7265, "tz": "Asia/Kolkata"},
    {"name": "Leh", "state": "Ladakh", "country": "India", "lat": 34.1526, "lon": 77.5771, "tz": "Asia/Kolkata"},
    {"name": "Darbhanga", "state": "Bihar", "country": "India", "lat": 26.1542, "lon": 85.8918, "tz": "Asia/Kolkata"},
    {"name": "Muzaffarpur", "state": "Bihar", "country": "India", "lat": 26.1209, "lon": 85.3647, "tz": "Asia/Kolkata"},
    {"name": "Gorakhpur", "state": "Uttar Pradesh", "country": "India", "lat": 26.7606, "lon": 83.3732, "tz": "Asia/Kolkata"},
    {"name": "Bareilly", "state": "Uttar Pradesh", "country": "India", "lat": 28.3670, "lon": 79.4304, "tz": "Asia/Kolkata"},
    {"name": "Meerut", "state": "Uttar Pradesh", "country": "India", "lat": 28.9845, "lon": 77.7064, "tz": "Asia/Kolkata"},
    {"name": "Ghaziabad", "state": "Uttar Pradesh", "country": "India", "lat": 28.6692, "lon": 77.4538, "tz": "Asia/Kolkata"},
    {"name": "Faridabad", "state": "Haryana", "country": "India", "lat": 28.4089, "lon": 77.3178, "tz": "Asia/Kolkata"},
    {"name": "Rohtak", "state": "Haryana", "country": "India", "lat": 28.8955, "lon": 76.6066, "tz": "Asia/Kolkata"},
    {"name": "Kurukshetra", "state": "Haryana", "country": "India", "lat": 29.9695, "lon": 76.8783, "tz": "Asia/Kolkata"},
    {"name": "Thane", "state": "Maharashtra", "country": "India", "lat": 19.2183, "lon": 72.9781, "tz": "Asia/Kolkata"},
    {"name": "Navi Mumbai", "state": "Maharashtra", "country": "India", "lat": 19.0330, "lon": 73.0297, "tz": "Asia/Kolkata"},
    {"name": "Shirdi", "state": "Maharashtra", "country": "India", "lat": 19.7645, "lon": 74.4762, "tz": "Asia/Kolkata"},
    {"name": "Warangal", "state": "Telangana", "country": "India", "lat": 17.9689, "lon": 79.5941, "tz": "Asia/Kolkata"},
    {"name": "Bikaner", "state": "Rajasthan", "country": "India", "lat": 28.0229, "lon": 73.3119, "tz": "Asia/Kolkata"},
    {"name": "Pushkar", "state": "Rajasthan", "country": "India", "lat": 26.4897, "lon": 74.5511, "tz": "Asia/Kolkata"},
    # South Asia
    {"name": "Kathmandu", "state": "Bagmati", "country": "Nepal", "lat": 27.7172, "lon": 85.3240, "tz": "Asia/Kathmandu"},
    {"name": "Pokhara", "state": "Gandaki", "country": "Nepal", "lat": 28.2096, "lon": 83.9856, "tz": "Asia/Kathmandu"},
    {"name": "Colombo", "state": "Western", "country": "Sri Lanka", "lat": 6.9271, "lon": 79.8612, "tz": "Asia/Colombo"},
    {"name": "Dhaka", "state": "Dhaka", "country": "Bangladesh", "lat": 23.8103, "lon": 90.4125, "tz": "Asia/Dhaka"},
    {"name": "Lahore", "state": "Punjab", "country": "Pakistan", "lat": 31.5204, "lon": 74.3587, "tz": "Asia/Karachi"},
    {"name": "Karachi", "state": "Sindh", "country": "Pakistan", "lat": 24.8607, "lon": 67.0011, "tz": "Asia/Karachi"},
    {"name": "Thimphu", "state": "Thimphu", "country": "Bhutan", "lat": 27.4728, "lon": 89.6390, "tz": "Asia/Thimphu"},
    # Global Cities
    {"name": "London", "state": "England", "country": "United Kingdom", "lat": 51.5074, "lon": -0.1278, "tz": "Europe/London"},
    {"name": "New York", "state": "New York", "country": "USA", "lat": 40.7128, "lon": -74.0060, "tz": "America/New_York"},
    {"name": "Los Angeles", "state": "California", "country": "USA", "lat": 34.0522, "lon": -118.2437, "tz": "America/Los_Angeles"},
    {"name": "San Francisco", "state": "California", "country": "USA", "lat": 37.7749, "lon": -122.4194, "tz": "America/Los_Angeles"},
    {"name": "Chicago", "state": "Illinois", "country": "USA", "lat": 41.8781, "lon": -87.6298, "tz": "America/Chicago"},
    {"name": "Houston", "state": "Texas", "country": "USA", "lat": 29.7604, "lon": -95.3698, "tz": "America/Chicago"},
    {"name": "Seattle", "state": "Washington", "country": "USA", "lat": 47.6062, "lon": -122.3321, "tz": "America/Los_Angeles"},
    {"name": "Boston", "state": "Massachusetts", "country": "USA", "lat": 42.3601, "lon": -71.0589, "tz": "America/New_York"},
    {"name": "Atlanta", "state": "Georgia", "country": "USA", "lat": 33.7490, "lon": -84.3880, "tz": "America/New_York"},
    {"name": "Dallas", "state": "Texas", "country": "USA", "lat": 32.7767, "lon": -96.7970, "tz": "America/Chicago"},
    {"name": "Toronto", "state": "Ontario", "country": "Canada", "lat": 43.6532, "lon": -79.3832, "tz": "America/Toronto"},
    {"name": "Vancouver", "state": "British Columbia", "country": "Canada", "lat": 49.2827, "lon": -123.1207, "tz": "America/Vancouver"},
    {"name": "Dubai", "state": "Dubai", "country": "UAE", "lat": 25.2048, "lon": 55.2708, "tz": "Asia/Dubai"},
    {"name": "Abu Dhabi", "state": "Abu Dhabi", "country": "UAE", "lat": 24.4539, "lon": 54.3773, "tz": "Asia/Dubai"},
    {"name": "Doha", "state": "Doha", "country": "Qatar", "lat": 25.2854, "lon": 51.5310, "tz": "Asia/Qatar"},
    {"name": "Singapore", "state": "Singapore", "country": "Singapore", "lat": 1.3521, "lon": 103.8198, "tz": "Asia/Singapore"},
    {"name": "Kuala Lumpur", "state": "KL", "country": "Malaysia", "lat": 3.1390, "lon": 101.6869, "tz": "Asia/Kuala_Lumpur"},
    {"name": "Bangkok", "state": "Bangkok", "country": "Thailand", "lat": 13.7563, "lon": 100.5018, "tz": "Asia/Bangkok"},
    {"name": "Jakarta", "state": "Jakarta", "country": "Indonesia", "lat": -6.2088, "lon": 106.8456, "tz": "Asia/Jakarta"},
    {"name": "Denpasar (Bali)", "state": "Bali", "country": "Indonesia", "lat": -8.6705, "lon": 115.2126, "tz": "Asia/Makassar"},
    {"name": "Tokyo", "state": "Tokyo", "country": "Japan", "lat": 35.6762, "lon": 139.6503, "tz": "Asia/Tokyo"},
    {"name": "Seoul", "state": "Seoul", "country": "South Korea", "lat": 37.5665, "lon": 126.9780, "tz": "Asia/Seoul"},
    {"name": "Sydney", "state": "NSW", "country": "Australia", "lat": -33.8688, "lon": 151.2093, "tz": "Australia/Sydney"},
    {"name": "Melbourne", "state": "VIC", "country": "Australia", "lat": -37.8136, "lon": 144.9631, "tz": "Australia/Melbourne"},
    {"name": "Perth", "state": "WA", "country": "Australia", "lat": -31.9505, "lon": 115.8605, "tz": "Australia/Perth"},
    {"name": "Auckland", "state": "Auckland", "country": "New Zealand", "lat": -36.8485, "lon": 174.7633, "tz": "Pacific/Auckland"},
    {"name": "Paris", "state": "Ile-de-France", "country": "France", "lat": 48.8566, "lon": 2.3522, "tz": "Europe/Paris"},
    {"name": "Berlin", "state": "Berlin", "country": "Germany", "lat": 52.5200, "lon": 13.4050, "tz": "Europe/Berlin"},
    {"name": "Amsterdam", "state": "North Holland", "country": "Netherlands", "lat": 52.3676, "lon": 4.9041, "tz": "Europe/Amsterdam"},
    {"name": "Zurich", "state": "Zurich", "country": "Switzerland", "lat": 47.3769, "lon": 8.5417, "tz": "Europe/Zurich"},
    {"name": "Rome", "state": "Lazio", "country": "Italy", "lat": 41.9028, "lon": 12.4964, "tz": "Europe/Rome"},
    {"name": "Madrid", "state": "Madrid", "country": "Spain", "lat": 40.4168, "lon": -3.7038, "tz": "Europe/Madrid"},
    {"name": "Stockholm", "state": "Stockholm", "country": "Sweden", "lat": 59.3293, "lon": 18.0686, "tz": "Europe/Stockholm"},
    {"name": "Reykjavik", "state": "Capital", "country": "Iceland", "lat": 64.1466, "lon": -21.9426, "tz": "Atlantic/Reykjavik"},
    {"name": "Moscow", "state": "Moscow", "country": "Russia", "lat": 55.7558, "lon": 37.6173, "tz": "Europe/Moscow"},
    {"name": "Johannesburg", "state": "Gauteng", "country": "South Africa", "lat": -26.2041, "lon": 28.0473, "tz": "Africa/Johannesburg"},
    {"name": "Nairobi", "state": "Nairobi", "country": "Kenya", "lat": -1.2921, "lon": 36.8219, "tz": "Africa/Nairobi"},
    {"name": "Port Louis", "state": "Port Louis", "country": "Mauritius", "lat": -20.1609, "lon": 57.5012, "tz": "Indian/Mauritius"},
    {"name": "Suva", "state": "Central", "country": "Fiji", "lat": -18.1416, "lon": 178.4419, "tz": "Pacific/Fiji"},
    {"name": "Sao Paulo", "state": "SP", "country": "Brazil", "lat": -23.5505, "lon": -46.6333, "tz": "America/Sao_Paulo"},
    {"name": "Mexico City", "state": "CDMX", "country": "Mexico", "lat": 19.4326, "lon": -99.1332, "tz": "America/Mexico_City"},
]

# Deduplicate by name+country preserving order
_seen = set()
UNIQUE_CITIES: List[Dict] = []
for _c in CITIES:
    key = (_c["name"].lower(), _c["country"].lower())
    if key not in _seen:
        _seen.add(key)
        UNIQUE_CITIES.append(_c)
CITIES = UNIQUE_CITIES


# Real approximate elevations (meters above sea level) for topocentric sunrise/sunset accuracy
CITY_ELEVATIONS: Dict[str, float] = {
    "new delhi": 216.0, "noida": 200.0, "gurugram": 217.0, "faridabad": 198.0, "ghaziabad": 214.0,
    "mumbai": 14.0, "thane": 9.0, "navi mumbai": 10.0, "bengaluru": 920.0, "mysuru": 763.0,
    "chennai": 6.0, "kolkata": 9.0, "hyderabad": 542.0, "pune": 560.0, "ahmedabad": 53.0,
    "jaipur": 431.0, "udaipur": 598.0, "jodhpur": 231.0, "lucknow": 123.0, "varanasi": 81.0,
    "ujjain": 494.0, "ayodhya": 93.0, "mathura": 174.0, "haridwar": 314.0, "rishikesh": 372.0,
    "prayagraj": 98.0, "kanpur": 126.0, "agra": 171.0, "chandigarh": 321.0, "amritsar": 234.0,
    "dehradun": 640.0, "shimla": 2206.0, "srinagar": 1585.0, "leh": 3500.0, "bhopal": 527.0,
    "indore": 553.0, "nagpur": 310.0, "patna": 53.0, "ranchi": 651.0, "raipur": 298.0,
    "bhubaneswar": 45.0, "puri": 5.0, "guwahati": 55.0, "gangtok": 1650.0, "shillong": 1525.0,
    "coimbatore": 411.0, "madurai": 134.0, "kochi": 4.0, "thiruvananthapuram": 10.0,
    "kathmandu": 1400.0, "pokhara": 822.0, "thimphu": 2334.0, "london": 11.0, "new york": 10.0,
    "los angeles": 89.0, "san francisco": 16.0, "chicago": 181.0, "denver": 1609.0,
    "dubai": 5.0, "singapore": 15.0, "tokyo": 40.0, "sydney": 19.0, "zurich": 408.0,
    "mexico city": 2240.0, "nairobi": 1795.0, "johannesburg": 1753.0,
}


def get_city_elevation(lat: float, lon: float) -> float:
    """Return known elevation (m) for nearest gazetteer city within ~20km, else 0.0."""
    best_dist = 0.2
    elev = 0.0
    for c in CITIES:
        d = abs(c["lat"] - lat) + abs(c["lon"] - lon)
        if d < best_dist:
            key = c["name"].lower()
            if key in CITY_ELEVATIONS:
                best_dist = d
                elev = CITY_ELEVATIONS[key]
    return elev


def search_cities(query: str, limit: int = 20) -> List[Dict]:
    q = (query or "").strip().lower()
    if not q:
        return CITIES[:limit]
    exact = []
    starts = []
    contains = []
    for c in CITIES:
        name_l = c["name"].lower()
        hay = f"{c['name']} {c['state']} {c['country']}".lower()
        if name_l == q:
            exact.append(c)
        elif name_l.startswith(q):
            starts.append(c)
        elif q in hay:
            contains.append(c)
    return (exact + starts + contains)[:limit]
