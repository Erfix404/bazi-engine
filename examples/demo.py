"""Ready-to-run demo: build and print a BaZi chart from the CLI-friendly path.

Run:  python -m bazi_engine.cli "1990-06-15 10:30" --offset 5.5 --gender male
"""
from datetime import datetime
from bazi_engine import build_chart, render_text

if __name__ == "__main__":
    birth = datetime(1990, 6, 15, 10, 30)   # local civil time
    offset = 5.5                             # UTC+5:30 (India)
    gender = "male"
    chart = build_chart(birth, offset, gender)
    print(render_text(chart))