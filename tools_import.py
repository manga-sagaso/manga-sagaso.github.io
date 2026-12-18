#!/usr/bin/env python3
"""~/knowledge-os/raw/manga/manga_notes.csv（読んだ漫画ノート）と data/tags.json から data/works.json を作る。
あらすじは公式ページをもとに自分の言葉で書いたもの（公式の文の写しではない）。tags.json に無い作品は載せない。"""
import csv, json, os, hashlib, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(ROOT, "data", "tags.json"), encoding="utf-8"))
rows = list(csv.DictReader(open(os.path.expanduser("~/knowledge-os/raw/manga/manga_notes.csv"), encoding="utf-8")))
out, used = [], set()
for r in rows:
    full = (r["正式な題名"] or "").strip()
    if not full: continue
    hit = [w for w in T["works"] if full.startswith(w[0])]
    if not hit:
        if not any(full.startswith(k) or r["履歴の題名"].startswith(k) for k in T["exclude"]): print("未分類:", full, file=sys.stderr)
        continue
    key, short, tags = hit[0]; used.add(key)
    bad = [t for t in tags if t not in T["tag_slugs"]]
    assert not bad, (full, bad)
    out.append({"id": "w" + hashlib.md5(key.encode()).hexdigest()[:8], "short": short, "title": full.replace("@COMIC", "").replace("（コミック）", "").strip(),
                "authors": r["作者"].strip(), "intro": r["あらすじ"].strip(), "tags": tags,
                "links": [u.strip() for u in r["公式ページ"].split(",") if u.strip()]})
miss = [w[0] for w in T["works"] if w[0] not in used]
assert not miss, miss
# 2026-12-18 本人「僕の知らない漫画も追加して」: 履歴に無い作品は data/extra_works.json から足す
# （配信ストアの公式ランキングに載っていた作品。店の公式ページの題名・作者・紹介文がもと。「読んだ漫画ノート」には入れない）
EP = os.path.join(ROOT, "data", "extra_works.json")
if os.path.exists(EP):
    ids = {w["id"] for w in out}; shorts = {w["short"] for w in out}
    for w in json.load(open(EP, encoding="utf-8")):
        bad = [t for t in w["tags"] if t not in T["tag_slugs"]]
        assert not bad, (w["short"], bad)
        if w["id"] in ids or w["short"] in shorts: continue
        out.append(w); ids.add(w["id"]); shorts.add(w["short"])
json.dump(out, open(os.path.join(ROOT, "data", "works.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("works:", len(out))
