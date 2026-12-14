#!/usr/bin/env python3
"""係（サブエージェント）が公式ページで調べた結果の JSON を、manga_notes.csv と data/tags.json に取り込む。
使い方: python3 tools_merge.py '<out*.json の場所（ワイルドカード可）>' [足すジャンル=スラッグ ...]
status ok だけ載せる。adult は exclude に入れる。一覧に無い new_tags は、引数で「名前=slug」と渡したものだけ採用する。"""
import json, glob, csv, os, re, sys, collections
ROOT = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(ROOT, "data", "tags.json"); T = json.load(open(P, encoding="utf-8"))
for a in sys.argv[2:]:
    n, s = a.split("="); T["tag_slugs"][n] = s
NP = os.path.expanduser("~/knowledge-os/raw/manga/manga_notes.csv")
rows = list(csv.DictReader(open(NP, encoding="utf-8"))); cols = list(rows[0].keys())
have = [r["正式な題名"] for r in rows]; keys = [w[0] for w in T["works"]]
add = 0; unknown = collections.Counter(); st = collections.Counter()
for f in sorted(glob.glob(sys.argv[1])):
    for x in json.load(open(f, encoding="utf-8")):
        st[x["status"]] += 1
        if x["status"] == "adult":
            T["exclude"][(x.get("title") or x["history_title"]).rstrip("…")[:18]] = "大人向けの表記あり（" + x.get("reason", "")[:40] + "）"; continue
        if x["status"] != "ok": continue
        title = x["title"].strip(); short = x["short"].strip()
        if any(title == h or h.startswith(short) for h in have): print("重複:", short); continue
        key = short if title.startswith(short) else title[:20]
        if not title.startswith(key) or any(k.startswith(key) or key.startswith(k) for k in keys): print("題名がぶつかる:", key); continue
        for t in x.get("new_tags", []):
            if t not in T["tag_slugs"]: unknown[t] += 1
        tags = list(dict.fromkeys([t for t in x["tags"] + x.get("new_tags", []) if t in T["tag_slugs"]]))
        intro = x["intro"].strip(); links = [u for u in x["links"] if u.startswith("https://") and "ebookjapan" not in u and "amazon." not in u]
        if not tags or not links or len(intro) < 40 or re.search("しかし|必ず|絶対", intro): print("要確認で見送り:", short, tags, len(intro), links); continue
        rows.append(dict(zip(cols, [x["app"], x["history_title"], title, x["authors"].strip(), x.get("genre_note", ""), intro, "", " , ".join(links), ""])))
        T["works"].append([key, short, tags]); keys.append(key); have.append(title); add += 1
w = csv.DictWriter(open(NP, "w", encoding="utf-8", newline=""), fieldnames=cols, lineterminator="\n"); w.writeheader(); w.writerows(rows)
out = ('{\n "tag_slugs": ' + json.dumps(T["tag_slugs"], ensure_ascii=False) + ',\n "works": [\n' + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in T["works"])
       + '\n ],\n "exclude": ' + json.dumps(T["exclude"], ensure_ascii=False, indent=1) + "\n}\n")
json.loads(out); open(P, "w", encoding="utf-8").write(out)
print(dict(st), "追加", add, "/ 合計", len(T["works"]), "作品")
print("一覧に無いジャンル候補:", unknown.most_common())
