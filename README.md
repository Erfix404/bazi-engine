<div align="center">

# bazi-engine 八字

**A zero-dependency, deterministic BaZi (Four Pillars of Destiny) engine in pure Python.**

Real astronomical solar-term boundaries. No ephemeris files. No network. No `pandas`. No NumPy.
Just the standard library — and the actual position of the Sun under the hood.

`pip install bazi-engine` · deterministic · MIT licensed

</div>

---

## Why this matters

Most BaZi libraries on PyPI are either:

- **JS ports** — not usable from Python, or wrap a browser engine.
- **Stub tables** — hardcode a handful of Li Chun dates and guess the rest. They
  get the answer right for 99% of births, and *wrong precisely when it matters*:
  within hours of a solar-term (节气) boundary, the year or month pillar flips.

`bazi-engine` does it **properly**. The year and month pillars are determined by
computing the Sun's apparent ecliptic longitude at the exact birth instant via
Meeus' solar theory (CNC Ch. 25), then bisecting to find which solar-term
boundary the chart falls in. Accuracy is verified against Swiss Ephemeris to
**~0.005°** (≈15 minutes) — enough to nail the trickiest edge cases.

| What                          | `bazi-engine`              | typical stub libs         |
|-------------------------------|----------------------------|---------------------------|
| Solar-term (jieqi) boundaries | computed from Sun position | hardcoded Li Chun dates   |
| Year pillar near Li Chun      | satellite-correct          | can be wrong              |
| Month pillar near a boundary  | exact                      | approximate               |
| Dependencies                  | **none** (stdlib only)     | numpy, network, ephem     |
| Determinism                   | 100%                       | varies                    |

---

## Features

- **Four Pillars** — Year, Month, Day, Hour. Each with heavenly stem (十天干),
  earthly branch (十二地支), polarity, hidden stems, and Na Yin (纳音).
- **Exact solar-term** year & month pivots — not hardcoded dates.
- **Day Master strength** — Strong / Balanced / Weak, with support ratio.
- **Element balance** — 5-element (五行) weighted tally (hidden stems 0.5).
- **Favourable / unfavourable elements** — from Day Master strength.
- **Ten Gods (十神)** — relationship of every stem to the Day Master.
- **Luck pillars (大运)** — with a *precise* start age (classical "3 days = 1 year"),
  not a hardcoded `8`. Direction (forward/reverse) from year polarity + gender.
- **Annual pillars (流年)** — Liu Nian for a run of years.
- **Zodiac compatibility** — animal pairings + descriptions.
- **CLI + JSON** — pretty text report or machine-readable `--format json`.
- **Zero dependencies, fully deterministic, timezone-aware.**

---

## Install

```bash
pip install bazi-engine        # from PyPI (soon) — or:
pip install git+https://github.com/Erfix404/bazi-engine.git
```

Or run straight from a checkout (no install needed):

```bash
python -m bazi_engine.cli "1990-06-15 10:30" --offset 5.5 --gender male
```

## CLI

```bash
bazi "1990-06-15 10:30" --offset 5.5 --gender male            # text report
bazi "1984-02-05 08:00" --offset 8 --format json             # JSON
bazi "1984-02-05"                                            # date only, UTC
```

- `--offset` hours east of UTC (default 0). A timezone-aware `datetime` input
  also works and carries its own offset.
- `--gender male|female` set luck-pillar direction.

## Python API

```python
from datetime import datetime
from bazi_engine import build_chart, render_text

chart = build_chart(datetime(1990, 6, 15, 10, 30), offset=5.5, gender="male")
print(render_text(chart))
```

`build_chart()` returns a full dict (JSON-ready): `pillars`, `day_master`,
`element_balance`, `ten_gods`, `luck`, `annual`, `zodiac`. Lower-level access:

```python
from bazi_engine import four_pillars_for, element_balance, day_master_strength
fp = four_pillars_for(datetime(1990, 6, 15, 10, 30), 5.5)   # solar-term-correct
```

---

## Example output

```
====================================================
  BaZi Four Pillars of Destiny  八字
====================================================
Birth (civil):   1990-06-15 16:00  (UTC+5)
Solar year:      1990     Sun λ = 84.0719°

           Year 年  Month 月    Day 日   Hour 时
  --------------------------------------------
  Stem        庚        壬        壬        戊
  Branch      午        午        戌        申
  --------------------------------------------
  Stem     Geng       Ren       Ren       Wu
  Branc    Horse     Horse     Dog    Monkey

Day Master:   壬 Ren (Water, Yang) — Balanced (support 0.423)
Element balance: Wood:0, Fire:3.5, Earth:4.0, Metal:3.0, Water:2.5
...
Ten Gods toward Day Master:
  year: 偏印 (Indirect Resource)
  month: 比肩 (Friend)
  hour: 七杀 (Seven Killings)

Luck pillars (forward, start age 13.33 — 3 days = 1 year):
   1. Age 13.3–23.3 (2003): 癸 羊 [Water/Earth] 劫财
   ...
```

---

## Accuracy

The solar longitude routine (Meeus Ch. 25) is graded against Swiss Ephemeris:

| Instant (UTC)          | `bazi-engine λ  | SwissEph (ref) | Δ
|----------------------|----------------|----------------|---|
| 2024-02-04 12:00      | 315.154°          | 315.1500°     | 0.004° |
| 2024-03-05 12:00      | 345.406°          | 345.4016°     | 0.004° |
| 2024-06-05 12:00      | 75.315°           | 75.3126°       | 0.002° |
| 2024-12-07 12:00    | 255.878°          | 255.8766°      | 0.001° |

0.004° of Sun travel ≈ **~15 minutes of real time**, far inside the tolerance needed
for exact pillar bounds. The suite cross-checking this lives in `tests/test_bazi.py`.

---

## Philosophy & Determinism

This library is deterministic by design — same input, same output, always. No randomness,
no hidden state, no cached ephemeris. It is suitable for reproducible charting,
batch processing, and as a drop-in dependency in larger application.

---

## Testing

21 tests, zero framework beyond `unittest`:

```bash
python -m unittest discover -s tests -v
```

## License

MIT © Erfan Ashouri