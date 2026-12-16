#!/usr/bin/env python3
"""ChatGPT で作った 3×3 マスの「かけ合わせの絵」を切り分けて assets/mix/<slug-x-slug>.jpg（400px）に保存する。
使い方: python3 tools_mix_slice.py <画像> "異世界×転生" ...（9 組。左上から右へ）。ジャンルの並び順はどの順でもよい"""
import sys, os, json
from PIL import Image
ROOT = os.path.dirname(os.path.abspath(__file__))
SLUG = json.load(open(os.path.join(ROOT, "data", "tags.json"), encoding="utf-8"))["tag_slugs"]
ORDER = {t: i for i, t in enumerate(SLUG)}
im = Image.open(sys.argv[1]).convert("RGB"); mixes = [sorted(m.split("×"), key=ORDER.__getitem__) for m in sys.argv[2:]]
assert len(mixes) == 9
W, H = im.size; pad = round(W * 0.012)
os.makedirs(os.path.join(ROOT, "assets", "mix"), exist_ok=True)
for i, m in enumerate(mixes):
    c, r = i % 3, i // 3
    box = (round(c * W / 3) + pad, round(r * H / 3) + pad, round((c + 1) * W / 3) - pad, round((r + 1) * H / 3) - pad)
    im.crop(box).resize((400, 400), Image.LANCZOS).save(os.path.join(ROOT, "assets", "mix", "-x-".join(SLUG[t] for t in m) + ".jpg"), quality=85, optimize=True)
print("saved 9")
