# -*- coding: utf-8 -*-
"""核查每个年份 .tex：顶层题数、小问数、可疑解答残留、结构完整性。"""
import os, re, sys

_here = os.path.dirname(os.path.abspath(__file__))
root = _here if os.path.exists(os.path.join(_here, "main.tex")) else os.path.dirname(_here)
# 年份范围取自 main.tex 里实际 \input 的年份文件，避免手工维护
_main = open(os.path.join(root, "main.tex"), encoding="utf-8").read()
years = sorted(set(re.findall(r"\\input\{(?:chapter/)?(\d{4})\.tex\}", _main)))
if not years:
    years = [str(y) for y in range(2000, 2027)]

suspect_patterns = [
    (r"解\s*[:：]", "疑似解答"),
    (r"答案", "疑似答案"),
    (r"联立", "疑似解题过程"),
    (r"得\s*[:：]", "疑似推导"),
    (r"\\frac\{\\dd", "疑似推导"),
]

rows = []
problems = []
total_top = total_sub = 0
for y in years:
    path = os.path.join(root, "chapter", y + ".tex")
    if not os.path.exists(path):
        path = os.path.join(root, y + ".tex")
    if not os.path.exists(path):
        problems.append(f"{y}: 缺文件")
        continue
    lines = open(path, encoding="utf-8").read().splitlines()
    top = sub = 0
    depth = 0
    has_head = has_timu = False
    for ln in lines:
        s = ln.strip()
        if s.startswith("%"):
            continue
        if "\\yearhead" in s:
            has_head = True
        if s.startswith("\\begin{timu}"):
            has_timu = True
        if s.startswith("\\begin{wen}"):
            depth += 1
            continue
        if s.startswith("\\end{wen}"):
            depth = max(0, depth - 1)
            continue
        if s.startswith("\\item"):
            if depth:
                sub += 1
            else:
                top += 1
    if not has_head:
        problems.append(f"{y}: 缺 \\yearhead")
    if not has_timu:
        problems.append(f"{y}: 缺 timu 环境")
    refs = sorted(set(re.findall(r"qz\d{4}_p\d+", "\n".join(lines))))
    body = "\n".join(lines)
    flags = []
    for i, ln in enumerate(lines, 1):
        for pat, why in suspect_patterns:
            if re.search(pat, ln):
                flags.append(f"{why}@L{i}")
    unclear = body.count("【不清】")
    rows.append((y, top, sub, len(refs), "OK" if not flags else "; ".join(flags[:3]), unclear))
    total_top += top
    total_sub += sub
    for f in flags:
        problems.append(f"{y}: {f}")

print(f"{'年份':<6}{'大题':<6}{'小问':<6}{'截图引用':<10}{'状态':<28}{'不清'}")
for y, top, sub, refs, st, unl in rows:
    print(f"{y:<6}{top:<6}{sub:<6}{refs:<10}{st:<28}{unl}")
print(f"\n合计：{len(rows)} 年，{total_top} 道大题，{total_sub} 个小问")
if problems:
    print("异常：")
    for p in problems:
        print("  -", p)
else:
    print("无异常。")
