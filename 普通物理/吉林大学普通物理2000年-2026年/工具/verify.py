# -*- coding: utf-8 -*-
"""核查 26 个年份 .tex 文件：题目数、可疑的解答残留、结构完整性。"""
import os, re, glob, sys

_here = os.path.dirname(os.path.abspath(__file__))
root = _here if os.path.exists(os.path.join(_here, "main.tex")) else os.path.dirname(_here)
_main = open(os.path.join(root, "main.tex"), encoding="utf-8").read()
years = sorted(set(re.findall(r"\\input\{(?:chapter/)?(\d{4})\.tex\}", _main)))
if not years:
    years = [str(y) for y in range(2000, 2027)]

suspect_patterns = [
    (r"解\s*[:：]", "疑似解答"),
    (r"答案", "疑似答案"),
    (r"联立", "疑似解题过程"),
    (r"得\s*[:：]", "疑似推导"),
    (r"\\frac\{d", "疑似推导"),
]

rows = []
problems = []
for y in years:
    f = os.path.join(root, "chapter", y + ".tex")
    if not os.path.exists(f):
        f = os.path.join(root, y + ".tex")
    if not os.path.exists(f):
        rows.append((y, "-", "-", "缺文件"))
        problems.append("%s: 文件不存在" % y)
        continue
    s = open(f, encoding="utf-8").read()
    items = len(re.findall(r"\\item\b", s))
    imgs = sorted(set(re.findall(r"phys%s_p(\d+)\.png" % y, s)))
    has_head = ("\\yearhead{%s}" % y) in s
    has_env = "\\begin{timu}" in s and "\\end{timu}" in s
    flags = []
    if not has_head:
        flags.append("缺yearhead")
    if not has_env:
        flags.append("缺timu")
    for pat, name in suspect_patterns:
        for m in re.finditer(pat, s):
            line = s[:m.start()].count("\n") + 1
            flags.append("%s@L%d" % (name, line))
    unclear = s.count("【不清】")
    rows.append((y, items, ",".join(imgs) if imgs else "-",
                 ("; ".join(flags) if flags else "OK") + (" 不清%d" % unclear if unclear else "")))
    if flags:
        problems.append("%s: %s" % (y, "; ".join(flags)))

print("%-6s %-6s %-22s %s" % ("年份", "题数", "引用截图页", "状态"))
total = 0
for y, n, imgs, st in rows:
    print("%-6s %-6s %-22s %s" % (y, n, imgs, st))
    if isinstance(n, int):
        total += n
print("\n题目总数:", total)
print("异常:", len(problems))
for p in problems:
    print("  -", p)
