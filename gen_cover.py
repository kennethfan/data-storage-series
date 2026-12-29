#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《海量数据与高并发》公众号封面（1880x800，另存 1080 宽版本）。"""
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
OUT = BASE / "01-海量数据与高并发-figs"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1880, 800
BG, TEXT, SUB, MUTED = (15, 17, 21), (240, 243, 246), (152, 160, 170), (120, 128, 138)
ACCENT, BLUE, AMBER, PURPLE, TEAL = (
    (72, 200, 170), (120, 190, 235), (200, 140, 50), (150, 120, 200), (72, 200, 170))
CARD, CARD_BD, GRID = (26, 31, 40), (46, 53, 65), (22, 25, 31)

F_CAND = ["/System/Library/Fonts/STHeiti Medium.ttc",
          "/System/Library/Fonts/Hiragino Sans GB.ttc",
          "/System/Library/Fonts/PingFang.ttc"]
M_CAND = ["/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/SFMono-Regular.otf"]


def F(size):
    for p in F_CAND:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def M(size):
    for p in M_CAND:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def has_cjk(text):
    return any(ord(c) > 0x2000 for c in text)


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

for x in range(0, W, 48):
    d.line([(x, 0), (x, H)], fill=GRID)
for y in range(0, H, 48):
    d.line([(0, y), (W, y)], fill=GRID)

d.rectangle([74, 150, 79, 660], fill=ACCENT)

d.text((132, 152), "DATA STORAGE ARCHITECTURE  ·  01", font=M(22), fill=ACCENT)
d.text((132, 208), "海量数据与高并发", font=F(60), fill=TEXT)
d.text((132, 296), "数据存储产品的 8 种扩展思路", font=F(40), fill=ACCENT)
d.text((132, 410), "切 · 多 · 分 · 快 · 并 · 弹 · 层", font=F(24), fill=SUB)
d.text((132, 458), "分片 / 副本 / 存储引擎 / 缓存 / 再平衡", font=F(20), fill=MUTED)
d.text((132, 646), "数据存储架构专题 · 开篇 · 2026-12-29", font=F(18), fill=MUTED)

rows = [
    ("① 切", "分片", "Range / Hash / 一致性哈希 / 目录式", TEAL),
    ("② 多", "副本", "主从 / 多主 / 无主 + 多数派", BLUE),
    ("③ 快", "引擎与缓存", "B+ 树 / LSM / 列存 / 多级缓存", AMBER),
    ("④ 弹", "调度与分层", "分裂 / 迁移 / 冷热分层 / 流控", PURPLE),
]
y = 108
for name, tag, desc, color in rows:
    d.rounded_rectangle([860, y, 1740, y + 128], radius=14, fill=CARD, outline=CARD_BD, width=2)
    d.rectangle([862, y + 18, 867, y + 110], fill=color)
    d.text((900, y + 16), name, font=F(28), fill=color)
    d.text((900, y + 60), tag, font=(F(20) if has_cjk(tag) else M(20)), fill=SUB)
    d.text((1120, y + 60), desc, font=F(19), fill=TEXT)
    y += 148

ts = int(time.time())
out = OUT / f"cover-{ts}.png"
img.save(out)
img.resize((1080, round(1080 * H / W)), Image.LANCZOS).save(OUT / f"cover-{ts}-1080.png")
print(out)
print(OUT / f"cover-{ts}-1080.png")
