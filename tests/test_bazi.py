"""Tests for bazi_engine — zero-dependency BaZi engine.

Run from the repo root:
    python -m unittest discover -s tests -v
    # or:  python -m unittest tests.test_bazi -v
"""

import unittest
from datetime import datetime, timedelta, timezone

from bazi_engine import (
    four_pillars_for, element_balance, day_master_strength,
    favourable_elements, ten_gods, luck_pillars, annual_pillars,
    zodiac_compatibility, build_chart, render_text, __version__,
)
from bazi_engine.astro import gregorian_to_jd, sun_longitude
from bazi_engine.data import STEMS, BRANCHES


class TestJulianDay(unittest.TestCase):
    def test_known_jdn(self):
        # JDN 2451545.0 = 2000-01-01 12:00 TT
        self.assertAlmostEqual(gregorian_to_jd(2000, 1, 1, 12, 0), 2451545.0, delta=1e-6)

    def test_midnight(self):
        self.assertAlmostEqual(gregorian_to_jd(2000, 1, 1), 2451544.5, delta=1e-6)

    def test_lichun_bracket_2024(self):
        lon_before = sun_longitude(gregorian_to_jd(2024, 2, 3, 12))
        lon_after = sun_longitude(gregorian_to_jd(2024, 2, 5, 12))
        self.assertTrue(lon_before < 315.0 <= lon_after,
                        f"Lichun bracket wrong: {lon_before:.3f} -> {lon_after:.3f}")


class TestSunLongitude(unittest.TestCase):
    """Cross-checked against Swiss Ephemeris reference values (~0.005 deg)."""

    def test_reference_values(self):
        refs = [
            ((2024, 2, 4, 12), 315.15),
            ((2024, 3, 5, 12), 345.40),
            ((2024, 6, 5, 12), 75.31),
            ((2024, 12, 7, 12), 255.88),
        ]
        for (y, mo, d, h), expected in refs:
            lon = sun_longitude(gregorian_to_jd(y, mo, d, h))
            self.assertAlmostEqual(lon, expected, delta=0.05, msg=f"{y}-{mo}-{d}")

    def test_in_range(self):
        for jd in (gregorian_to_jd(2020, 1, 1), gregorian_to_jd(2030, 12, 31)):
            self.assertTrue(0 <= sun_longitude(jd) < 360)


class TestFourPillars(unittest.TestCase):
    def test_lichun_year_pivot(self):
        before = four_pillars_for(datetime(2024, 2, 1, 12), 0)
        after = four_pillars_for(datetime(2024, 2, 5, 12), 0)
        self.assertEqual(before["solar_year"], 2023)
        self.assertEqual(after["solar_year"], 2024)

    def test_jiazi_year_1984(self):
        r = four_pillars_for(datetime(1984, 2, 5, 12), 0)
        self.assertEqual(r["pillars"]["year"]["stem"]["pinyin"], "Jia")
        self.assertEqual(r["pillars"]["year"]["branch"]["animal"], "Rat")

    def test_day_pillar_structure(self):
        r = four_pillars_for(datetime(1990, 6, 15, 10, 30), 5.5)
        for key in ("year", "month", "day", "hour"):
            p = r["pillars"][key]
            self.assertIn("stem", p)
            self.assertIn("branch", p)
            self.assertIn("na_yin", p)
            self.assertEqual(len(p["stem"]["han"]), 1)
            self.assertEqual(len(p["branch"]["han"]), 1)

    def test_hour_branch_zi(self):
        r = four_pillars_for(datetime(2020, 5, 5, 23, 30), 0)
        self.assertEqual(r["pillars"]["hour"]["branch"]["pinyin"], "Zi")

    def test_offset_consistency(self):
        r0 = four_pillars_for(datetime(2020, 5, 5, 12, 0), 0)
        r1 = four_pillars_for(datetime(2020, 5, 5, 17, 0), 5)
        self.assertEqual(r0["pillars"]["day"]["stem"]["han"],
                         r1["pillars"]["day"]["stem"]["han"])
        self.assertAlmostEqual(r0["sun_longitude"], r1["sun_longitude"], delta=1e-6)

    def test_tz_aware(self):
        aware = datetime(2020, 5, 5, 17, 0, tzinfo=timezone(timedelta(hours=5)))
        r = four_pillars_for(aware)
        self.assertEqual(r["pillars"]["day"]["stem"]["han"],
                         four_pillars_for(datetime(2020, 5, 5, 12, 0))["pillars"]["day"]["stem"]["han"])


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.p = four_pillars_for(datetime(1990, 6, 15, 10, 30), 5.5)["pillars"]
        self.birth = datetime(1990, 6, 15, 10, 30)

    def test_element_balance_sums(self):
        bal = element_balance(self.p)
        # 4 pillars: 4 stems (1.0) + 4 main branches (1.0) + hidden stems (0.5 each)
        self.assertAlmostEqual(sum(bal.values()), 13.0, delta=0.01)
        self.assertEqual(set(bal), {"Wood", "Fire", "Earth", "Metal", "Water"})

    def test_strength_label(self):
        st = day_master_strength(self.p)
        self.assertIn(st["label"], ("Strong", "Balanced", "Weak"))

    def test_favourable_consistency(self):
        st = day_master_strength(self.p)
        fav = favourable_elements(st)
        self.assertTrue(fav["favourable"])

    def test_ten_gods(self):
        tg = ten_gods(self.p)
        for k in ("year", "month", "hour"):
            self.assertIn("han", tg[k])
            self.assertIn("en", tg[k])

    def test_luck_direction_and_count(self):
        lp = luck_pillars(self.p, self.birth, "male", 5.5)
        self.assertIn(lp["direction"], ("forward", "reverse"))
        self.assertGreaterEqual(lp["start_age_years"], 0)
        self.assertEqual(len(lp["pillars"]), 8)

    def test_annual(self):
        annual = annual_pillars(2024, 3)
        self.assertEqual(annual[0]["stem"], "Jia")   # 2024 = Jia Wood
        self.assertEqual(annual[0]["branch"], "Dragon")

    def test_zodiac(self):
        z = zodiac_compatibility("Horse")
        self.assertEqual(z["animal"], "Horse")
        self.assertIn("Tiger", z["compatible"])


class TestReport(unittest.TestCase):
    def test_build_and_keys(self):
        chart = build_chart(datetime(1990, 6, 15, 10, 30), 5.5, "male")
        self.assertIn("pillars", chart)
        self.assertIn("day_master", chart)
        self.assertEqual(chart["day_master"]["pinyin"], "Ren")  # Wasser day master
        self.assertIn("luck", chart)
        self.assertIn("annual", chart)

    def test_render(self):
        txt = render_text(build_chart(datetime(1990, 6, 15, 10, 30), 5.5, "male"))
        self.assertIn("BaZi Four Pillars", txt)
        self.assertIn("Day Master", txt)
        self.assertIn("Luck pillars", txt)


class TestVersion(unittest.TestCase):
    def test_version(self):
        self.assertTrue(__version__)


if __name__ == "__main__":
    unittest.main()