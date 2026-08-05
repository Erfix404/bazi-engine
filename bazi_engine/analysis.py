"""bazi_engine.analysis — interpretation of the Four Pillars.

Takes the Four-Pillar output and derives the analytical layers that make
BaZi useful: day-master strength, element balance, Ten Gods, favourable
elements, luck pillars (Da Yun) with a precise start age, annual pillars
(Liu Nian), zodiac compatibility, and directional/feng-shui guidance.

All deterministic; zero dependencies beyond the core tables.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta  # noqa: F401

from .data import (
    STEMS, BRANCHES, GENERATES, CONTROLS, GENERATED_BY, CONTROLLED_BY,
    ZODIAC_COMPAT, ELEMENT_META, ANIMAL_DESCRIPTIONS, TEN_GOD_EN, NA_YIN,
)
from .astro import gregorian_to_jd, sun_longitude, term_crossing_jd

_NA_TABLE = {(i % 10, i % 12): NA_YIN[i] for i in range(60)}

# --- index maps ---
_STEM_IDX = {"Jia": 0, "Yi": 1, "Bing": 2, "Ding": 3, "Wu": 4, "Ji": 5,
             "Geng": 6, "Xin": 7, "Ren": 8, "Gui": 9}
_BRANCH_IDX = {"Zi": 0, "Chou": 1, "Yin": 2, "Mao": 3, "Chen": 4, "Si": 5,
               "Wu": 6, "Wei": 7, "Shen": 8, "You": 9, "Xu": 10, "Hai": 11}


def _stem(si: int) -> dict:
    return STEMS[si]


def _branch(bi: int) -> dict:
    return BRANCHES[bi]


def element_balance(pillars: dict) -> dict:
    """Weighted element tally: stems 1.0, main branch 1.0, hidden stems 0.5."""
    tally = {"Wood": 0.0, "Fire": 0.0, "Earth": 0.0, "Metal": 0.0, "Water": 0.0}
    for key in ("year", "month", "day", "hour"):
        p = pillars[key]
        tally[p["stem"]["element"]] += 1.0
        tally[p["branch"]["element"]] += 1.0
        for hid in p["branch"]["hidden_stems"]:
            tally[_stem(_STEM_IDX[hid])["element"]] += 0.5
    return tally


def ten_god(dm: dict, other: dict) -> dict:
    """Ten God relationship of `other` stem toward the Day Master `dm`."""
    dm_e, dm_p = dm["element"], dm["polarity"]
    o_e, o_p = other["element"], other["polarity"]
    if o_e == dm_e:
        han = "比肩" if o_p == dm_p else "劫财"
    elif GENERATES[dm_e] == o_e:
        han = "食神" if o_p == dm_p else "伤官"
    elif GENERATED_BY[dm_e] == o_e:
        han = "偏印" if o_p == dm_p else "正印"
    elif CONTROLS[dm_e] == o_e:
        han = "偏财" if o_p == dm_p else "正财"
    else:
        han = "七杀" if o_p == dm_p else "正官"
    return {"han": han, "en": TEN_GOD_EN.get(han, han)}


def ten_gods(pillars: dict) -> dict:
    """Ten Gods of every other pillar stem toward the Day Master."""
    dm = pillars["day"]["stem"]
    out = {}
    for label in ("year", "month", "hour"):
        out[label] = ten_god(dm, pillars[label]["stem"])
    out["day_branch_hidden"] = [
        ten_god(dm, _stem(_STEM_IDX[hid]))
        for hid in pillars["day"]["branch"]["hidden_stems"]
    ]
    return out


def day_master_strength(pillars: dict) -> dict:
    """Day Master strength classification (Strong / Balanced / Weak)."""
    tally = element_balance(pillars)
    dm = pillars["day"]["stem"]
    dm_e = dm["element"]
    support = tally[dm_e] + tally[GENERATED_BY[dm_e]]
    total = sum(tally.values()) or 1.0
    ratio = support / total
    if ratio >= 0.5:
        label = "Strong"
    elif ratio >= 0.35:
        label = "Balanced"
    else:
        label = "Weak"
    return {
        "day_master_element": dm_e,
        "support_ratio": round(ratio, 3),
        "label": label,
        "element_balance": {k: round(v, 2) for k, v in tally.items()},
        "dominant_element": max(tally, key=tally.get),
        "weakest_element": min(tally, key=tally.get),
    }


def favourable_elements(strength: dict) -> dict:
    """Elements that benefit the chart, from Day Master strength."""
    dm_e = strength["day_master_element"]
    if strength["label"] == "Weak":
        fav = [GENERATED_BY[dm_e], dm_e]                 # resource + friend
        unfav = [CONTROLLED_BY[dm_e], CONTROLS[dm_e]]    # output + officer
    elif strength["label"] == "Strong":
        fav = [GENERATES[dm_e], CONTROLS[dm_e], CONTROLLED_BY[dm_e]]
        unfav = [GENERATED_BY[dm_e], dm_e]
    else:
        fav = [GENERATES[dm_e], CONTROLS[dm_e]]
        unfav = []
    return {
        "favourable": fav,
        "unfavourable": unfav,
        "day_master_element": dm_e,
        "note": _strength_note(strength["label"], dm_e),
    }


def _strength_note(label: str, dm_e: str) -> str:
    if label == "Weak":
        return (f"Day Master {dm_e} is weak — benefits from Resource and "
                f"Friend elements that support and strengthen it.")
    if label == "Strong":
        return (f"Day Master {dm_e} is strong — benefits from Output, Wealth "
                f"and Officer elements that channel and balance the excess.")
    return (f"Day Master {dm_e} is balanced — favour elements that keep the "
            f"flow smooth without tipping the balance.")


def _solar_term_distance(jd: float, direction: int = 1, term_lon: float = 315.0) -> float:
    """Days from jd to the next (direction=1) / previous (-1) Li Chun."""
    return term_crossing_jd(jd, term_lon, direction) - jd


def luck_pillars(pillars: dict, birth: datetime, gender: str,
                 offset_hours: float = 0.0, count: int = 8) -> dict:
    """Da Yun (大运) luck pillars with a *precise* start age.

    Direction: Yang year + male, or Yin year + female → forward; else
    reverse. Start age computed from the distance (in days) between birth
    and the next/previous Li Chun, converted to years by the classical
    "3 days = 1 year" rule. Returns pillars + start metadata.
    """
    yp = pillars["year"]["stem"]
    yang_year = yp["polarity"] == "Yang"
    male = gender.strip().lower() in ("m", "male", "man")
    forward = (yang_year and male) or ((not yang_year) and not male)

    # Birth JD (UTC) for solar-term distance.
    jd_birth = gregorian_to_jd(birth.year, birth.month, birth.day,
                               birth.hour, birth.minute,
                               birth.second + birth.microsecond / 1e6)
    if birth.tzinfo is not None:
        # convert naive-shaped JD to UTC by subtracting the local offset
        jd_birth -= birth.utcoffset().total_seconds() / 86400.0
    else:
        jd_birth -= offset_hours / 24.0

    dist_days = _solar_term_distance(jd_birth, 1 if forward else -1)
    # 3 days = 1 year; fractional years kept
    start_years = dist_days / 3.0
    start_age = max(0.0, start_years)

    # Month pillar stem/branch indices for the first luck pillar.
    ms = _STEM_IDX[pillars["month"]["stem"]["pinyin"]]
    mb = _BRANCH_IDX[pillars["month"]["branch"]["pinyin"]]
    step = 1 if forward else -1

    pillars_out = []
    for i in range(count):
        si = (ms + (i + 1) * step) % 10
        bi = (mb + (i + 1) * step) % 12
        age0 = start_age + i * 10.0
        pillars_out.append({
            "index": i + 1,
            "age_start": round(age0, 1),
            "age_end": round(age0 + 10.0, 1),
            "start_year": birth.year + int(age0),
            "stem": _stem(si)["pinyin"],
            "stem_element": _stem(si)["element"],
            "branch": _branch(bi)["animal"],
            "branch_element": _branch(bi)["element"],
            "ten_god_stem": ten_god(pillars["day"]["stem"], _stem(si))["han"],
        })
    return {
        "direction": "forward" if forward else "reverse",
        "start_age_years": round(start_age, 2),
        "start_rule": "3 days = 1 year (classical)",
        "pillars": pillars_out,
    }


def annual_pillars(year: int, count: int = 10) -> list:
    """Liu Nian (流年) pillars for consecutive Gregorian years."""
    out = []
    for i in range(count):
        y = year + i
        si, bi = (y - 1984) % 10, (y - 1984) % 12
        out.append({
            "year": y,
            "stem": _stem(si)["pinyin"],
            "stem_element": _stem(si)["element"],
            "branch": _branch(bi)["animal"],
            "branch_element": _branch(bi)["element"],
            "na_yin": _NA_TABLE.get((si, bi), ""),
        })
    return out


def zodiac_compatibility(year_animal: str) -> dict:
    return {
        "animal": year_animal,
        "compatible": ZODIAC_COMPAT.get(year_animal, []),
        "description": ANIMAL_DESCRIPTIONS.get(year_animal, ""),
    }