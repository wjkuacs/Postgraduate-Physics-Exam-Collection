#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""给每个年份文件里的每道大题正文之后插入一块「做题留白」。

规则：在 timu 环境内、wen 之外，每遇到下一个 \\item（或 \\end{timu}）就在其前插入
  \\workslot   （不可断页的空白，高度由 main.tex 的 \\workheight 控制）
  \\workkeep   （needspace，尽量不把题目挤到页面最底部）

幂等：文件里已含 \\workslot 的年份会被跳过；要重新生成请先用 --force 前先删除已有的
\\workslot/\\workkeep 行（或直接用 --clean 反向清理）。

用法：
  python 工具/addspace.py            # 为所有年份插入留白
  python 工具/addspace.py --clean    # 反向：删除已插入的留白行
"""
import glob
import os
import re
import sys

_here = os.path.dirname(os.path.abspath(__file__))
root = _here if os.path.exists(os.path.join(_here, "main.tex")) else os.path.dirname(_here)

clean = "--clean" in sys.argv
files = sorted(glob.glob(os.path.join(root, "chapter", "20??.tex")))
if not files:
    sys.exit("没有找到年份文件")

changed = skipped = 0
for path in files:
    name = os.path.basename(path)
    src = open(path, encoding="utf-8").read().splitlines()
    has_slot = any(r"\workslot" in ln for ln in src)

    if clean:
        if not has_slot:
            skipped += 1
            continue
        dst = [ln for ln in src if ln.strip() not in (r"\workslot", r"\workkeep")]
        if dst != src:
            open(path, "w", encoding="utf-8").write("\n".join(dst) + "\n")
            changed += 1
        continue

    if has_slot:
        skipped += 1
        continue

    out, depth, in_timu, seen = [], 0, False, False
    for ln in src:
        s = ln.strip()
        if s.startswith(r"\begin{timu}"):
            in_timu, seen = True, False
            out.append(ln)
            continue
        if s.startswith(r"\end{timu}"):
            if in_timu and seen:
                out.append(r"  \workslot")
            in_timu = False
            out.append(ln)
            continue
        if s.startswith(r"\begin{wen}"):
            depth += 1
            out.append(ln)
            continue
        if s.startswith(r"\end{wen}"):
            depth = max(0, depth - 1)
            out.append(ln)
            continue
        if in_timu and depth == 0 and re.match(r"\\item\b", s):
            if seen:
                out.append(r"  \workslot")
                out.append(r"  \workkeep")
            seen = True
        out.append(ln)

    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
    changed += 1

print(("清理" if clean else "插入") + f"完成：改动 {changed} 个文件，跳过 {skipped} 个")
