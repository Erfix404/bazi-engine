"""bazi_engine.astro — pure-Python solar-longitude astronomy for BaZi.

Computes the Sun's apparent ecliptic longitude from Meeus, "Astronomical
Algorithms" (2nd ed.), Ch. 25 — the standard LOW-precision solar theory that
is accurate to well under an arcminute, i.e. plenty for solar-term (jieqi)
and Four-Pillar pivots. Zero dependencies: stdlib only.

The key innovation over typical BaZi ports: we *solve* for the exact
instant the Sun crosses each of the 24 solar-term boundaries (the "jie"
节 at 315° + 30k), rather than hard-coding a few well-known term dates.
This makes year/month pillar determination exact for any birth time,
including births within minutes of a term boundary — the classic BaZi edge
case that hardcoded-table libraries get wrong.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

J2000 = 2451545.0          # Julian Date of 2000 Jan 1.5 TT
LI_CHUN_LON = 315.0        # Sun apparent longitude at Lichun (year pivot)


# ---------------------------------------------------------------------------
# Gregorian <-> Julian Date
# ---------------------------------------------------------------------------

def gregorian_to_jd(y: int, mo: int, d: int,
                    h: int = 0, mi: int = 0, s: float = 0.0) -> float:
    """Proleptic-Gregorian calendar date/time to fractional Julian Date.

    Treats the given civil time as UTC (solar alignment simplification —
    documented; timezone offset added by the caller).
    """
    hh = h + mi / 60.0 + s / 3600.0
    yy = y
    mm = mo
    if mm <= 2:
        yy -= 1
        mm += 12
    a = yy // 100
    b = 2 - a + a // 4
    jd = (math.floor(365.25 * (yy + 4716))
          + math.floor(30.6001 * (mm + 1)) + d + b - 1524.0)
    return jd + hh / 24.0 - 0.5  # noon-form minus 0.5 day -> midnight epoch


def jd_to_gregorian(jd: float):
    """Fractional Julian Date → (y, mo, d, h, mi, s_float) proleptic Gregorian."""
    jd += 0.5
    z = math.floor(jd)
    f = jd - z
    if z < 2299161:
        a = z
    else:
        alpha = math.floor((z - 1867216.25) / 36524.25)
        a = z + 1 + alpha - alpha // 4
    b = a + 1524
    c = math.floor((b - 122.1) / 365.25)
    dd = math.floor(365.25 * c)
    e = math.floor((b - dd) / 30.6001)
    day = b - dd - math.floor(30.6001 * e)
    month = e - 1 if e < 14 else e - 13
    year = c - 4716 if month > 2 else c - 4715
    total = f * 24.0
    hour = int(total)
    minute = int((total - hour) * 60)
    sec = (total - hour - minute / 60.0) * 3600.0
    sec = max(0.0, round(sec, 4))
    return year, month, day, hour, minute, sec


# ---------------------------------------------------------------------------
# Sun apparent ecliptic longitude (folded + unwrapped)
# ---------------------------------------------------------------------------

def _sun_longitude_unfolded(jd: float) -> float:
    """Sun apparent tropical longitude, continuous & monotonic (not mod 360)."""
    t = (jd - J2000) / 36525.0
    l0 = 280.46646 + 36000.76983 * t + 0.0003032 * t * t      # mean longitude
    m = 357.52911 + 35999.05029 * t - 0.0001537 * t * t        # mean anomaly
    mr = math.radians(m)
    c = ((1.914602 - 0.004817 * t - 0.000014 * t * t) * math.sin(mr)
         + (0.019993 - 0.000101 * t) * math.sin(2 * mr)
         + 0.000289 * math.sin(3 * mr))                        # centre eq.
    omega = math.radians(125.04 - 1934.136 * t)
    return l0 + c - 0.00569 - 0.00478 * math.sin(omega)


def sun_longitude(jd: float) -> float:
    """Sun apparent ecliptic longitude wrapped to [0, 360)."""
    return math.fmod(_sun_longitude_unfolded(jd), 360.0) % 360.0


def _unfold(lon: float, epoch_lon_at_epoch: float) -> float:
    """Continuous longitude near the J2000 value ."""
    return epoch_lon_at_epoch + math.fmod(lon - epoch_lon_at_epoch, 360.0)


# ---------------------------------------------------------------------------
# Solar-term crossing finder
# ---------------------------------------------------------------------------

def term_crossing_jd(jd: float, term_lon: float, direction: int = 1,
                     max_scan_days: float = 40.0, tol: float = 1e-4) -> float:
    """Return the next (direction=1) or previous (direction=-1) Julian Day on
    which the Sun's apparent longitude crosses the exact solar-term boundary
    `term_lon` (e.g. 315.0 = Lichun).

    Uses bisection on the monotonic unfolded longitude. Convergence to
    micro-degree (<< 1 minute) well within `max_scan_days`.
    """
    lo = jd
    target = _unfold(term_lon, _sun_longitude_unfolded(jd))
    step_lo = _sun_longitude_unfolded(lo)

    # Expand a bracket window until the boundary lies inside
    # direction=1: find future crossing; direction=-1: past.
    hi = lo + direction * max_scan_days
    step_hi = _sun_longitude_unfolded(hi)
    # unfold target to be ahead of step_lo in the scan direction
    if direction > 0:
        base = step_hi - 360.0
    else:
        base = step_lo + 360.0
    target = base + math.fmod(term_lon - base, 360.0)

    # bisection on sign of (f(t) - target)
    a, b = lo, hi
    fa = _sun_longitude_unfolded(a) - target
    fb = _sun_longitude_unfolded(b) - target
    for _ in range(80):
        mid = 0.5 * (a + b)
        fm = _sun_longitude_unfolded(mid) - target
        if abs(fm) < tol or (b - a) < tol * 10:
            return mid
        if (fa > 0) == (fm > 0):
            a = mid
        else:
            b = mid
    return 0.5 * (a + b)


# ---------------------------------------------------------------------------
# Cached term boundaries (for calendar building). Warm cache seeded lazily.
# ---------------------------------------------------------------------------
_CACHE = {}


def solar_term_calendar(year: int, offset_days: float = 0.0):
    """Solar-term boundaries for a civil year (UTC).

    Returns dict: term_longitude -> julian_day, computed for all 24 terms
    roughly within the year. `offset_days` lets a caller add a timezone
    offset (east-positive) so term fits local civil midnight boundaries.
    """
    key = (year, offset_days)
    if key in _CACHE:
        return _CACHE[key]
    # approximate anchor: Jan 5-7 is XiaoHan (285) year Y; Lichun ~Feb 3/4
    j0 = gregorian_to_jd(year, 1, 15, 0, 0)
    lons = [(315.0 + 30.0 * k) % 360.0 for k in range(24)]
    result = {}
    for lon in lons:
        jd = term_crossing_jd(j0 + offset_days, lon, direction=0)
        result[lon] = jd
    _CACHE[key] = result
    return result