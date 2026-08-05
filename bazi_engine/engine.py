"""bazi_engine.engine — the BaZi Four Pillars computation core.

Converts a birth datetime into the Four Pillars using solar-term-correct
year/month boundaries, a continuous sexagenary day cycle, and a
stem-derived hour pillar. Derives Day Master strength, element balance,
Ten Gods, luck (Da Yun) and year (Liu Nian) pillars.

Zero external dependencies, fully deterministic.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta

from .astro import gregorian_to_jd, sun_longitude
from .data import (
    STEMS, BRANCHES, NA_YIN, ZODIAC_COMPAT, ELEMENT_META, ANIMAL_DESCRIPTIONS,
)

# Sexagenary anchors: 1949-10-01 (JDN 2433180) = JiaZi day; 1984 = JiaZi year.
_DAY_ANCHOR_JDN = 2433180
_JIAZI_YEAR = 1984

# Wu Hu Dun (五虎遁): month-stem start index for each year-stem index.
WU_HU_DUN = [2, 4, 6, 8, 0, 2, 4, 6, 8, 0]
# Wu Shu Dun (五鼠遁): hour-stem start index for each day-stem index.
WU_SHU_DUN = [0, 2, 4, 6, 8, 0, 2, 4, 6, 8]

# Na Yin lookup by sexagenary (stem_index, branch_index).
_NA_TABLE = {(i % 10, i % 12): NA_YIN[i] for i in range(60)}


def year_stem_branch(year: int) -> tuple:
    """(stem_index, branch_index) for a solar year number (1984 = JiaZi)."""
    return (year - _JIAZI_YEAR) % 10, (year - _JIAZI_YEAR) % 12


def _sexagenary_day(jd_noon: float) -> int:
    """Sexagenary day index 0..59 from the Julian Day of local civil noon."""
    jdn = math.floor(jd_noon + 0.5)
    return (jdn - _DAY_ANCHOR_JDN + 60 * 20000) % 60


def _hour_branch_index(hour: int) -> int:
    """Hour-branch index 0..11 (Zi = 23:00 / 00:00)."""
    return ((hour + 1) // 2) % 12


def _pillar_dict(si: int, bi: int) -> dict:
    """Serializable pillar dict from stem/branch indices."""
    s = STEMS[si]
    b = BRANCHES[bi]
    return {
        "stem": {
            "han": s["han"], "pinyin": s["pinyin"],
            "element": s["element"], "polarity": s["polarity"],
        },
        "branch": {
            "han": b["han"], "pinyin": b["pinyin"],
            "animal": b["animal"], "element": b["element"],
            "hidden_stems": b["hidden"], "hours": b["hours"],
        },
        "na_yin": _NA_TABLE.get((si, bi), ""),
    }


def _month_ordinal(sun_lon_deg: float) -> int:
    """Month ordinal 0..11 from Sun tropical longitude; 0 = Tiger (315°)."""
    return int(((sun_lon_deg - 315.0) % 360.0) // 30)


def four_pillars_for(local_dt: datetime, offset_hours: float = 0.0) -> dict:
    """Four Pillar dicts for a local civil birth time.

    Naive `local_dt` is treated as local civil time and `offset_hours`
    (east positive) shifts to UTC for solar-longitude work. Timezone-aware
    input uses its own offset; `offset_hours` is then ignored.
    """
    if local_dt.tzinfo is not None:
        y, mo, d = local_dt.year, local_dt.month, local_dt.day
        h, mi = local_dt.hour, local_dt.minute
        s = local_dt.second + local_dt.microsecond / 1e6
        offset = local_dt.utcoffset().total_seconds() / 3600.0
    else:
        # naive input IS local civil time; offset_hours converts to UTC
        y, mo, d = local_dt.year, local_dt.month, local_dt.day
        h, mi = local_dt.hour, local_dt.minute
        s = local_dt.second + local_dt.microsecond / 1e6
        offset = offset_hours

    jd_noon = gregorian_to_jd(y, mo, d, 12, 0)
    jd_birth = gregorian_to_jd(y, mo, d, h, mi, s)
    jd_utc = jd_birth - offset / 24.0
    lon = sun_longitude(jd_utc)

    # Solar-year pivot: Li Chun = Sun at 315°.
    solar_year = y
    if mo == 1 or (mo == 2 and lon < 315.0):
        solar_year = y - 1
    ys, yb = year_stem_branch(solar_year)

    mo_ord = _month_ordinal(lon)
    mb = (2 + mo_ord) % 12
    ms = (WU_HU_DUN[ys] + mo_ord) % 10

    dsx = _sexagenary_day(jd_noon)
    ds, db = dsx % 10, dsx % 12

    hb = _hour_branch_index(h)
    hs = (WU_SHU_DUN[ds] + hb) % 10

    pillars = {
        "year": _pillar_dict(ys, yb),
        "month": _pillar_dict(ms, mb),
        "day": _pillar_dict(ds, db),
        "hour": _pillar_dict(hs, hb),
    }
    return {
        "pillars": pillars,
        "solar_year": solar_year,
        "sun_longitude": round(lon, 4),
        "month_ordinal": mo_ord,
        "offset_hours": offset,
        "local_civil": f"{y:04d}-{mo:02d}-{d:02d} {h:02d}:{mi:02d}",
    }


def day_master_pinyin(birth: datetime, offset_hours: float = 0.0) -> str:
    """Return the Day Master stem pinyin (e.g. 'Jia')."""
    return four_pillars_for(birth, offset_hours)["pillars"]["day"]["stem"]["pinyin"]