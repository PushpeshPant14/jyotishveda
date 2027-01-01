# JyotishVeda Astronomical Reference Benchmarks

## Reference Fixtures

1. **Lahiri Ayanamsa at J2000 (`2000-01-01 12:00 UTC`)**
   - Expected (without nutation): `~23.857°` (`23°51'25"`), tolerance `23.84° < ayan < 23.87°`.

2. **Sunrise / Sunset Benchmark (`1990-05-15, New Delhi`, `28.6139°N, 77.2090°E, 216 m`)**
   - Formula: Apparent upper solar limb + atmospheric refraction (`-0.833°`), `1013.25 hPa`.
   - Expected Sunrise: `~05:31 IST` (computed: `05:30:48 IST`).
   - Expected Sunset: `~19:04–19:05 IST` (computed: `19:04:27 IST`).
   - Birth at `04:30 IST` on the same civil Tuesday must inherit previous Vedic weekday (`Somavara`).

3. **Slow Transit Ingress Check (`2027-01-01`, Lahiri)**
   - Saturn transits sidereal Pisces from `2025-03-29` → `2027-06-02`.

4. **Ashtakavarga Exact Row Sums (BPHS Ch. 66–72)**
   - Sun: `48` | Moon: `49` | Mars: `39` | Mercury: `54` | Jupiter: `56` | Venus: `52` | Saturn: `39`
   - Grand Total **SAV** (7 planets): **`337`** (invariant for every chart!)
   - Ascendant BAV: `49`

5. **Edge Cases That Must Never Silently Fail**
   - US DST fall-back (`2023-11-05 01:30 America/New_York`): emits `Ambiguous DST` warning.
   - Polar latitude (`70.0°N, Placidus`): falls back automatically to `sripati` with warning.
   - Unknown birth time: hides time-dependent sections and warns if Moon changes sign/nakshatra on that day.
