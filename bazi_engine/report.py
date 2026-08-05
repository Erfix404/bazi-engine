"""bazi_engine.report — human-readable chart reports.

Renders a complete Four Pillars chart + analysis into readable formats:
a compact four-pillar grid, a full personal reading, and a JSON-serializable
dict. Built for CLI demos, API responses, and scripting. Zero deps.
"""

from __future__ import annotations

from .engine import four_pillars_for
from .analysis import (
    element_balance, day_master_strength, favourable_elements,
    ten_gods, luck_pillars, annual_pillars, zodiac_compatibility,
)


def build_chart(local_dt, offset_hours: float = 0.0, gender: str = "unknown",
                luck_count: int = 8, annual_count: int = 10) -> dict:
    """Full serializable chart dict combining engine + analysis layers."""
    fp = four_pillars_for(local_dt, offset_hours)
    pillars = fp["pillars"]
    strength = day_master_strength(pillars)
    luck = luck_pillars(pillars, local_dt, gender, offset_hours, count=luck_count)
    return {
        "meta": {
            "birth": fp["local_civil"],
            "offset_hours": fp["offset_hours"],
            "solar_year": fp["solar_year"],
            "sun_longitude": fp["sun_longitude"],
        },
        "pillars": pillars,
        "day_master": {
            "pinyin": pillars["day"]["stem"]["pinyin"],
            "han": pillars["day"]["stem"]["han"],
            "element": pillars["day"]["stem"]["element"],
            "polarity": pillars["day"]["stem"]["polarity"],
            "strength": strength["label"],
            "support_ratio": strength["support_ratio"],
        },
        "element_balance": strength["element_balance"],
        "dominant_element": strength["dominant_element"],
        "weakest_element": strength["weakest_element"],
        "favourable": favourable_elements(strength),
        "ten_gods": ten_gods(pillars),
        "luck": luck,
        "annual": annual_pillars(local_dt.year, annual_count),
        "zodiac": zodiac_compatibility(pillars["year"]["branch"]["animal"]),
    }


def render_text(chart: dict) -> str:
    """Render the chart as a readable UTF-8 text report."""
    p = chart["pillars"]
    dm = chart["day_master"]
    m = chart["meta"]
    ten = chart["ten_gods"]
    f = chart["favourable"]
    luck = chart["luck"]
    z = chart["zodiac"]

    lines = []
    lines.append("=" * 52)
    lines.append("  BaZi Four Pillars of Destiny  八字")
    lines.append("=" * 52)
    lines.append(f"Birth (civil):   {m['birth']}  (UTC{'%+d' % int(m['offset_hours']) if m['offset_hours'] else '±0'})")
    lines.append(f"Solar year:      {m['solar_year']}     Sun λ = {m['sun_longitude']}°")
    lines.append("")

    # Four pillar grid
    head = f"  {'':4}  {'Year 年':>9}{'Month 月':>9}{'Day 日':>9}{'Hour 时':>9}"
    lines.append(head)
    lines.append("  " + "-" * 44)
    for rowname, field in (("Stem", "stem"), ("Branch", "branch")):
        row = [p[k][field]["han"] for k in ("year", "month", "day", "hour")]
        lines.append(f"  {rowname:4}" + "".join(f"{c:>9}" for c in row))
    # en + animal line
    lines.append("  " + "-" * 44)
    stem_en = [p[k]["stem"]["pinyin"] for k in ("year", "month", "day", "hour")]
    anim = [p[k]["branch"]["animal"] for k in ("year", "month", "day", "hour")]
    lines.append("  Stem " + "".join(f"{s:>9}" for s in stem_en))
    lines.append("  Anim " + "".join(f"{a:>9}" for a in anim))
    lines.append("")

    lines.append(f"Day Master:   {dm['han']} {dm['pinyin']} ({dm['element']}, {dm['polarity']}) — {dm['strength']} "
                 f"(support {dm['support_ratio']})")
    bal = ", ".join(f"{e}:{v}" for e, v in chart["element_balance"].items())
    lines.append(f"Element balance: {bal}")
    lines.append(f"Dominant: {chart['dominant_element']}   Weakest: {chart['weakest_element']}")
    lines.append(f"Favourable: {', '.join(f['favourable'])}   Unfavourable: "
                 f"{', '.join(f['unfavourable']) or '—'}")
    lines.append(f"Note: {f['note']}")
    lines.append("")
    lines.append("Ten Gods toward Day Master:")
    for k in ("year", "month", "hour"):
        lines.append(f"  {k}: {ten[k]['han']} ({ten[k]['en']})")
    lines.append("")
    lines.append(f"Luck pillars ({luck['direction']}, start age {luck['start_age_years']}"
                 f" — {luck['start_rule']}):")
    for lp in luck["pillars"]:
        lines.append(f"  {lp['index']:>2}. Age {lp['age_start']:4.1f}–{lp['age_end']:4.1f} "
                     f"({lp['start_year']}): {lp['stem']}{lp['branch']} "
                     f"[{lp['stem_element']}/{lp['branch_element']}] {lp['ten_god_stem']}")
    lines.append("")
    lines.append(f"Year animal: {z['animal']} — compatible with {', '.join(z['compatible'])}")
    lines.append("")
    lines.append("Annual pillars (Liu Nian):")
    for a in chart["annual"]:
        lines.append(f"  {a['year']}: {a['stem']} {a['branch']} "
                     f"[{a['stem_element']}] {a['na_yin']}")
    lines.append("=" * 52)
    return "\n".join(lines)