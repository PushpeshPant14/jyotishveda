"""Standalone astronomical sanity auditor for JyotishVeda."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4] / "backend"
sys.path.insert(0, str(ROOT))

from jyotish.engine import compute_full_chart
from jyotish.ephemeris import get_ayanamsa_ut, local_to_utc, make_context, utc_to_jd


def main() -> int:
    failures: list[str] = []

    # 1. J2000 Lahiri
    utc_j2k, _ = local_to_utc(2000, 1, 1, 12, 0, 0, "UTC")
    ayan_j2k = get_ayanamsa_ut(utc_to_jd(utc_j2k), "lahiri", make_context("lahiri"))
    if not (23.84 < ayan_j2k < 23.87):
        failures.append(f"J2000 Lahiri out of bounds: {ayan_j2k}")

    # 2. Delhi 1990-05-15 benchmark
    ch = compute_full_chart(
        name="Audit Delhi 1990",
        year=1990, month=5, day=15, hour=10, minute=30,
        lat=28.6139, lon=77.2090, tz_name="Asia/Kolkata",
    )
    sr = ch["panchanga"]["sun_times"]["sunrise"]
    ss = ch["panchanga"]["sun_times"]["sunset"]
    sr_min = int(sr[11:13]) * 60 + int(sr[14:16])
    ss_min = int(ss[11:13]) * 60 + int(ss[14:16])
    if abs(sr_min - (5 * 60 + 31)) > 1:
        failures.append(f"Sunrise mismatch: {sr}")
    if abs(ss_min - (19 * 60 + 4)) > 1:
        failures.append(f"Sunset mismatch: {ss}")

    # 3. Runtime checks
    for chk in ch["audit"]["checks"]:
        status = "PASS" if chk["passed"] else "FAIL"
        print(f"[{status}] {chk['label']} — {chk['detail']}")
        if not chk["passed"]:
            failures.append(f"Check failed: {chk['id']}")

    print(f"Ephemeris: {ch['audit']['ephemeris_engine']} v{ch['audit']['ephemeris_version']}")
    print(f"Delhi 1990 Rise/Set: {sr[11:19]} / {ss[11:19]} IST | J2000 Lahiri: {ayan_j2k:.6f}°")

    if failures:
        print("\nAUDIT FAILED:")
        for f in failures:
            print(" -", f)
        return 1
    print("\nALL AUDIT CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
