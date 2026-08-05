"""bazi_engine.data — canonical BaZi tables: stems, branches, elements,
ten gods, hidden stems, zodiac animals, na yin, luck-pillar data.

All tables are classical BaZi canon. Keys are the standard pinyin names
used throughout the library. No external data files needed.
"""

from __future__ import annotations

# Ten Heavenly Stems (十天干)
STEMS = [
    {"pinyin": "Jia",  "han": "甲", "element": "Wood",   "polarity": "Yang", "nature": "Big Tree",   "direction": "East"},
    {"pinyin": "Yi",   "han": "乙", "element": "Wood",   "polarity": "Yin",  "nature": "Flower/Grass", "direction": "East"},
    {"pinyin": "Bing", "han": "丙", "element": "Fire",   "polarity": "Yang", "nature": "Sun Fire",   "direction": "South"},
    {"pinyin": "Ding", "han": "丁", "element": "Fire",   "polarity": "Yin",  "nature": "Candle Fire", "direction": "South"},
    {"pinyin": "Wu",   "han": "戊", "element": "Earth",  "polarity": "Yang", "nature": "Mountain",   "direction": "Center"},
    {"pinyin": "Ji",   "han": "己", "element": "Earth",  "polarity": "Yin",  "nature": "Field",      "direction": "Center"},
    {"pinyin": "Geng", "han": "庚", "element": "Metal",  "polarity": "Yang", "nature": "Sword",      "direction": "West"},
    {"pinyin": "Xin",  "han": "辛", "element": "Metal",  "polarity": "Yin",  "nature": "Jewelry",    "direction": "West"},
    {"pinyin": "Ren",  "han": "壬", "element": "Water",  "polarity": "Yang", "nature": "Ocean",      "direction": "North"},
    {"pinyin": "Gui",  "han": "癸", "element": "Water",  "polarity": "Yin",  "nature": "Rain",       "direction": "North"},
]

# Twelve Earthly Branches (十二地支)
BRANCHES = [
    {"pinyin": "Zi",   "han": "子", "animal": "Rat",     "element": "Water",  "polarity": "Yang", "direction": "North",
     "hidden": ["Gui"], "hours": "23:00–01:00"},
    {"pinyin": "Chou", "han": "丑", "animal": "Ox",      "element": "Earth",  "polarity": "Yin",  "direction": "NE",
     "hidden": ["Ji", "Gui", "Xin"], "hours": "01:00–03:00"},
    {"pinyin": "Yin",  "han": "寅", "animal": "Tiger",   "element": "Wood",   "polarity": "Yang", "direction": "NE",
     "hidden": ["Jia", "Bing", "Wu"], "hours": "03:00–05:00"},
    {"pinyin": "Mao",  "han": "卯", "animal": "Rabbit",  "element": "Wood",   "polarity": "Yin",  "direction": "East",
     "hidden": ["Yi"], "hours": "05:00–07:00"},
    {"pinyin": "Chen", "han": "辰", "animal": "Dragon",  "element": "Earth",  "polarity": "Yang", "direction": "SE",
     "hidden": ["Wu", "Yi", "Gui"], "hours": "07:00–09:00"},
    {"pinyin": "Si",   "han": "巳", "animal": "Snake",   "element": "Fire",   "polarity": "Yin",  "direction": "SE",
     "hidden": ["Bing", "Geng", "Wu"], "hours": "09:00–11:00"},
    {"pinyin": "Wu",   "han": "午", "animal": "Horse",   "element": "Fire",   "polarity": "Yang", "direction": "South",
     "hidden": ["Ding", "Ji"], "hours": "11:00–13:00"},
    {"pinyin": "Wei",  "han": "未", "animal": "Goat",    "element": "Earth",  "polarity": "Yin",  "direction": "SW",
     "hidden": ["Ji", "Ding", "Yi"], "hours": "13:00–15:00"},
    {"pinyin": "Shen", "han": "申", "animal": "Monkey",  "element": "Metal",  "polarity": "Yang", "direction": "SW",
     "hidden": ["Geng", "Ren", "Wu"], "hours": "15:00–17:00"},
    {"pinyin": "You",  "han": "酉", "animal": "Rooster", "element": "Metal",  "polarity": "Yin",  "direction": "West",
     "hidden": ["Xin"], "hours": "17:00–19:00"},
    {"pinyin": "Xu",   "han": "戌", "animal": "Dog",     "element": "Earth",  "polarity": "Yang", "direction": "NW",
     "hidden": ["Wu", "Xin", "Ding"], "hours": "19:00–21:00"},
    {"pinyin": "Hai",  "han": "亥", "animal": "Pig",     "element": "Water",  "polarity": "Yin",  "direction": "NW",
     "hidden": ["Ren", "Jia"], "hours": "21:00–23:00"},
]

STEM_BY_PINYIN = {s["pinyin"]: s for s in STEMS}
BRANCH_BY_PINYIN = {b["pinyin"]: b for b in BRANCHES}

# Five elements in generating (Sheng) and controlling (Ke) cycles
GENERATES = {"Wood": "Fire", "Fire": "Earth", "Earth": "Metal",
             "Metal": "Water", "Water": "Wood"}
CONTROLS = {"Wood": "Earth", "Earth": "Water", "Water": "Fire",
            "Fire": "Metal", "Metal": "Wood"}
# Reverse maps
GENERATED_BY = {v: k for k, v in GENERATES.items()}
CONTROLLED_BY = {v: k for k, v in CONTROLS.items()}

# Element colors / directions for reports
ELEMENT_META = {
    "Wood":  {"color": "#2e7d32", "direction": "East",  "season": "Spring", "yang": "Jia", "yin": "Yi"},
    "Fire":  {"color": "#c62828", "direction": "South", "season": "Summer", "yang": "Bing", "yin": "Ding"},
    "Earth": {"color": "#8d6e63", "direction": "Center","season": "Late Summer", "yang": "Wu", "yin": "Ji"},
    "Metal": {"color": "#546e7a", "direction": "West",  "season": "Autumn", "yang": "Geng", "yin": "Xin"},
    "Water": {"color": "#1565c0", "direction": "North", "season": "Winter", "yang": "Ren", "yin": "Gui"},
}

# Ten Gods (十神) — relationship of a stem to the Day Master
TEN_GODS = [
    "比肩",   # 0 Friend (same element same polarity)   → "Friend"
    "劫财",   # 1 Rob Wealth (same element opposite)    → "Rob Wealth"
    "食神",   # 2 Eating God (output, I generate)        → "Eating God"
    "伤官",   # 3 Hurting Officer (output, opposite)    → "Hurting Officer"
    "偏财",   # 4 Indirect Wealth (wealth I control)    → "Indirect Wealth"
    "正财",   # 5 Direct Wealth (wealth I control)      → "Direct Wealth"
    "七杀",   # 6 Seven Killings (officer, opposite)    → "Seven Killings"
    "正官",   # 7 Direct Officer (officer)              → "Direct Officer"
    "偏印",   # 8 Indirect Resource (generates me)      → "Indirect Resource"
    "正印",   # 9 Direct Resource (generates me)        → "Direct Resource"
]

TEN_GOD_EN = {
    "比肩": "Friend", "劫财": "Rob Wealth", "食神": "Eating God",
    "伤官": "Hurting Officer", "偏财": "Indirect Wealth", "正财": "Direct Wealth",
    "七杀": "Seven Killings", "正官": "Direct Officer",
    "偏印": "Indirect Resource", "正印": "Direct Resource",
}

# Na Yin (纳音) — the musical note/element pair of a sexagenary pillar
# 30 pairs, in sexagenary order (JiaZi=0 .. GuiHai=59)
NA_YIN = [
    "海中金", "海中金", "炉中火", "炉中火", "大林木", "大林木",
    "路旁土", "路旁土", "剑锋金", "剑锋金", "山头火", "山头火",
    "涧下水", "涧下水", "城头土", "城头土", "白蜡金", "白蜡金",
    "杨柳木", "杨柳木", "泉中水", "泉中水", "屋上土", "屋上土",
    "霹雳火", "霹雳火", "松柏木", "松柏木", "长流水", "长流水",
    "沙中金", "沙中金", "山下火", "山下火", "平地木", "平地木",
    "壁上土", "壁上土", "金箔金", "金箔金", "覆灯火", "覆灯火",
    "天河水", "天河水", "大驿土", "大驿土", "钗钏金", "钗钏金",
    "桑柘木", "桑柘木", "大溪水", "大溪水", "沙中土", "沙中土",
    "天上火", "天上火", "石榴木", "石榴木", "大海水", "大海水",
]
NA_YIN_ELEMENT = [
    "Metal", "Metal", "Fire", "Fire", "Wood", "Wood",
    "Earth", "Earth", "Metal", "Metal", "Fire", "Fire",
    "Water", "Water", "Earth", "Earth", "Metal", "Metal",
    "Wood", "Wood", "Water", "Water", "Earth", "Earth",
    "Fire", "Fire", "Wood", "Wood", "Water", "Water",
    "Metal", "Metal", "Fire", "Fire", "Wood", "Wood",
    "Earth", "Earth", "Metal", "Metal", "Fire", "Fire",
    "Water", "Water", "Earth", "Earth", "Metal", "Metal",
    "Wood", "Wood", "Water", "Water", "Earth", "Earth",
    "Fire", "Fire", "Wood", "Wood", "Water", "Water",
]

# Zodiac compatibility (classical pairs)
ZODIAC_COMPAT = {
    "Rat":     ["Ox", "Dragon", "Monkey"],
    "Ox":      ["Rat", "Snake", "Rooster"],
    "Tiger":   ["Pig", "Horse", "Dog"],
    "Rabbit":  ["Dog", "Pig", "Goat"],
    "Dragon":  ["Rat", "Monkey", "Rooster"],
    "Snake":   ["Ox", "Rooster", "Monkey"],
    "Horse":   ["Tiger", "Dog", "Goat"],
    "Goat":    ["Rabbit", "Horse", "Pig"],
    "Monkey":  ["Rat", "Dragon", "Snake"],
    "Rooster": ["Ox", "Dragon", "Snake"],
    "Dog":     ["Tiger", "Rabbit", "Horse"],
    "Pig":     ["Tiger", "Rabbit", "Goat"],
}

# Directional Feng Shui sectors for lucky directions (Lo Shu)
LO_SHU_DIRECTIONS = {
    "North": "1 (Kan)", "Northeast": "8 (Gen)", "East": "3 (Zhen)",
    "Southeast": "4 (Xun)", "South": "9 (Li)", "Southwest": "2 (Kun)",
    "West": "7 (Dui)", "Northwest": "6 (Qian)", "Center": "5 (Kun)",
}

# Classic descriptions for each of the 12 animal year — used in reports
ANIMAL_DESCRIPTIONS = {
    "Rat":     "Smart, adaptable, charming and persuasive — natural networkers.",
    "Ox":      "Dependable, patient, methodical — builds success through persistence.",
    "Tiger":   "Brave, competitive, self-assured — a natural leader, likes the spotlight.",
    "Rabbit":  "Gentle, quiet, observant — diplomatic, avoids conflict.",
    "Dragon":  "Confident, intelligent, ambitious — the charismatic visionary.",
    "Snake":   "Enigmatic, wise, graceful — deep thinker with strong intuition.",
    "Horse":   "Energetic, free-spirited, quick — thrives on freedom and adventure.",
    "Goat":    "Creative, gentle, kind — artistic and enjoys harmony.",
    "Monkey":  "Witty, clever, playful — quick problem-solver, loves innovation.",
    "Rooster": "Observant, hardworking, courageous — meticulous and confident.",
    "Dog":     "Loyal, honest, protective — dependable friend, strong sense of justice.",
    "Pig":     "Generous, compassionate, diligent — enjoys life's pleasures, easy-going.",
}

# Combination/conflict interactions for branch pairs (used in reports)
BRANCH_COMBINATIONS = {
    ("Zi", "Chou"): "六合 Earth combination",
    ("Yin", "Hai"): "六合 Wood combination",
    ("Mao", "Xu"):  "六合 Fire combination",
    ("Chen", "You"):"六合 Metal combination",
    ("Si", "Shen"): "六合 Water combination",
    ("Wu", "Wei"):  "六合 Earth combination",
    ("Zi", "Wu"):   "六冲 Direct Clash",
    ("Chou", "Wei"):"六冲 Direct Clash",
    ("Yin", "Shen"):"六冲 Direct Clash",
    ("Mao", "You"): "六冲 Direct Clash",
    ("Chen", "Xu"): "六冲 Direct Clash",
    ("Si", "Hai"):  "六冲 Direct Clash",
}
