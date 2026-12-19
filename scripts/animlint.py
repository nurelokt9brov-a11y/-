#!/usr/bin/env python3
"""Code-level checks for errors that pixels can't catch. Usage: python3 scripts/animlint.py src/ep5"""
import sys, re, glob, math
RULES = [
    ("overshoot_easing", r"Easing\.(back|elastic)\b", "Перелёт за заданное значение (back/elastic easing) — «выходит за рамки значений»"),
    ("bloom", r"<Bloom\b", "Свечение (Bloom) включено — белые части светятся («рука белеет»)"),
    ("no_tonemap", r"NoToneMapping", "Нет смягчения пересветов — белое упирается в 255"),
    ("shake", r"Math\.sin\(f \* [0-9.]+\) \* shk|shake", "Тряска камеры шумом вместо игры"),
]
def spring_bad(src):
    out = []
    for m in re.finditer(r"springLag\([^,]+,[^,]+,\s*([0-9.]+)\s*,\s*([0-9.]+)\s*\)", src):
        k, c = float(m.group(1)), float(m.group(2)); z = c / (2 * math.sqrt(k))
        if z < 1: out.append(f"springLag k={k} c={c}: затухание {z:.2f} < 1 → одежда раскачивается")
    return out
fails = 0
for f in sorted(glob.glob(sys.argv[1] + "/**/*.tsx", recursive=True)):
    s = open(f).read()
    for name, rx, msg in RULES:
        for m in re.finditer(rx, s):
            ln = s[: m.start()].count("\n") + 1; print(f"FAIL {name:16s} {f}:{ln}  {msg}"); fails += 1
    for msg in spring_bad(s):
        print(f"FAIL spring_wobble     {f}  {msg}"); fails += 1
print("OK" if not fails else f"{fails} нарушений"); sys.exit(1 if fails else 0)
