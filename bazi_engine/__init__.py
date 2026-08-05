"""bazi_engine — a zero-dependency, deterministic BaZi (Four Pillars) engine.

Pure-Python implementation of the Chinese Four Pillars of Destiny chart,
with astronomical solar-term (jieqi) year/month boundaries computed from
the Sun's apparent longitude (Meeus solar theory) — no ephemeris files,
no external packages, no network. Fully deterministic.

Modules:
    astro    — solar longitude + solar-term crossing (Meeus Ch.25)
    engine   — Four Pillars computation
    analysis — Day Master strength, Ten Gods, luck/annual pillars
    report   — text / JSON chart rendering
    cli      — command-line interface
"""

from .engine import four_pillars_for, day_master_pinyin, year_stem_branch
from .analysis import (
    element_balance, day_master_strength, favourable_elements,
    ten_gods, luck_pillars, annual_pillars, zodiac_compatibility,
)
from .report import build_chart, render_text

__version__ = "1.0.0"

__all__ = [
    "four_pillars_for", "day_master_pinyin", "year_stem_branch",
    "element_balance", "day_master_strength", "favourable_elements",
    "ten_gods", "luck_pillars", "annual_pillars", "zodiac_compatibility",
    "build_chart", "render_text", "__version__",
]