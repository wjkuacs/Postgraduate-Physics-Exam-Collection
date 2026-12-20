#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""从原始截图里裁一块并放大，方便放大看清原卷手绘示意图。

用法（用带 Pillow 的 python 运行）：
    python 工具/crop.py 原始截图/phys2000_p1.png build/crop.png --box 950,650,1653,1000 --scale 2.5
box 依次为 left,top,right,bottom（原图像素）。
"""
import argparse
import sys

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("需要 Pillow：请用 DSH 自带 python 运行本脚本")

ap = argparse.ArgumentParser()
ap.add_argument("image")
ap.add_argument("out")
ap.add_argument("--box", required=True, help="left,top,right,bottom")
ap.add_argument("--scale", type=float, default=2.0)
a = ap.parse_args()

l, t, r, b = [int(round(float(v))) for v in a.box.split(",")]
im = Image.open(a.image)
w, h = im.size
l, t = max(0, l), max(0, t)
r, b = min(w, r), min(h, b)
c = im.crop((l, t, r, b))
if a.scale != 1.0:
    c = c.resize((int(c.width * a.scale), int(c.height * a.scale)), Image.LANCZOS)
c.save(a.out)
print("saved", a.out, c.size)
