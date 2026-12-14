#!/usr/bin/env python3
"""ChatGPT で作った 3×3 マスのジャンルの絵を切り分けて assets/genre/<slug>.jpg に保存する。
使い方: python3 tools_slice.py <画像> <ジャンル名を9個（左上から右へ）>"""
import sys, os, json
from PIL import Image
ROOT = os.path.dirname(os.path.abspath(__file__))
SLUG = json.load(open(os.path.join(ROOT, "data", "tags.json"), encoding="utf-8"))["tag_slugs"]
im = Image.open(sys.argv[1]).convert("RGB"); tags = sys.argv[2:]
assert len(tags) == 9 and all(t in SLUG for t in tags), [t for t in tags if t not in SLUG]
W, H = im.size; pad = round(W * 0.012)
os.makedirs(os.path.join(ROOT, "assets", "genre"), exist_ok=True)
for i, t in enumerate(tags):
    c, r = i % 3, i // 3
    box = (round(c * W / 3) + pad, round(r * H / 3) + pad, round((c + 1) * W / 3) - pad, round((r + 1) * H / 3) - pad)
    im.crop(box).resize((320, 320), Image.LANCZOS).save(os.path.join(ROOT, "assets", "genre", SLUG[t] + ".jpg"), quality=84, optimize=True)
print("saved", len(tags))
