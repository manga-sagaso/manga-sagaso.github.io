#!/usr/bin/env python3
"""「ここで読める」を増やす（2026-12-18 本人「一箇所だけなの？他でも読めるよね？追加して」）。
作品ごとに、コミックシーモア・めちゃコミック・LINEマンガの検索結果を読み、
「題名が同じ ＋ 作者が 1 人以上同じ ＋ 漫画のジャンル」の時だけ、その店の作品ページを data/stores.json に記録する。
合わない時は何も足さない（推測で足さない）。ebookjapan・BOOK☆WALKER は robots.txt で機械の読み取りを断っているので開かない。
使い方: python3 tools_stores.py  （途中で止めても続きから。1 作品ごとに保存）"""
import json, os, re, sys, time, unicodedata, urllib.parse, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "data", "stores.json")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
def nz(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    return re.sub(r"[\s…\.。、,!！?？~〜～\-ー―‐「」『』【】\[\]\(\)（）:：・'\"’”“＆&/／]", "", s)
VAR = re.compile(r"[【\[（(](分冊版|単話版|単話|タテヨミ|フルカラー|コミック|電子版|合本版)[】\]）)]|\s*分冊版|\s*連載版")
def base(s): return nz(VAR.sub("", unicodedata.normalize("NFKC", s or "")))
def get(url):
    try:
        r = subprocess.run(["curl", "-s", "-L", "-m", "25", "-A", UA, url], capture_output=True)
        return r.stdout.decode("utf-8", "ignore")
    except Exception:
        return ""
def txt(h): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip()
def auth_tokens(a):
    a = unicodedata.normalize("NFKC", a or "")
    a = re.sub(r"[（(][^）)]*[）)]", " ", a)
    a = re.sub(r"(原作|作画|漫画|マンガ|キャラクターデザイン|キャラクター原案|原案|構成|ネーム|脚色|著|作|画|イラスト|制作|協力)\s*[:：]", " ", a)
    return [nz(t) for t in re.split(r"[／/、,・\s]+", a) if len(nz(t)) >= 2]
def same_author(w, res):
    r = nz(res)
    return any(t in r for t in auth_tokens(w["authors"]))
def pick(w, cands):
    """cands: (title, authors, url)。題名が完全に同じものを優先、無ければ【分冊版】などを外して同じもの"""
    keys = {nz(w["short"]), nz(w["title"])}
    bkeys = {base(w["short"]), base(w["title"])}
    ok = [c for c in cands if same_author(w, c[1])]
    for c in ok:
        if nz(c[0]) in keys: return c
    for c in ok:
        if base(c[0]) in bkeys: return c
    # 副題の有無だけが違う時（作者が同じで、題名の頭が同じ）
    sk = base(w["short"])
    if len(sk) >= 5:
        for c in ok:
            ck = base(c[0])
            if ck.startswith(sk) or base(w["title"]).startswith(ck) and len(ck) >= 5: return c
    return None
def cmoa(w):
    h = get("https://www.cmoa.jp/search/result/?header_word=" + urllib.parse.quote(w["short"]))
    cands = []
    for b in h.split('<li class="search_result_box">')[1:]:
        b = b.split("</li>")[0]
        t = txt(b)
        m = re.search(r'href="(/title/\d+/)" class="title"', b)
        g = re.search(r"ジャンル： (\S+)", t)
        a = re.search(r"作家： (.*?) ジャンル：", t)
        tt = re.search(r'alt="([^"]*)"', b)
        if not (m and g and a and tt): continue
        if g.group(1) not in ("少年マンガ", "青年マンガ", "少女マンガ", "女性マンガ"): continue
        cands.append((tt.group(1), a.group(1), "https://www.cmoa.jp" + m.group(1)))
    return pick(w, cands)
def mecha(w):
    h = get("https://mechacomic.jp/books?text=" + urllib.parse.quote(w["short"]))
    cands = []
    for b in h.split('<li class="p-bookList_item">')[1:]:
        b = b.split("</li>")[0]
        m = re.search(r'href="(/books/\d+)', b)
        tt = re.search(r'data-name="([^"]*)"', b)
        a = re.search(r'class="p-book_author"[^>]*>(.*?)</', b, re.S)
        tags = " ".join(re.findall(r'class="c-tag[^"]*">([^<]*)<', b))
        if not (m and tt and a): continue
        if "漫画" not in tags or "TL" in tags or "BL" in tags or "アダルト" in tags: continue
        cands.append((tt.group(1), txt(a.group(1)), "https://mechacomic.jp" + m.group(1)))
    return pick(w, cands)
def line(w):
    h = get("https://manga.line.me/search_product/list?word=" + urllib.parse.quote(w["short"]))
    keys = {nz(w["short"]), nz(w["title"])}
    seen, tried = set(), 0
    for m in re.finditer(r'<a href="(/(?:book/product_list|product/periodic)\?[^"]+)" title="\[([^"]*)\]"', h):
        k2 = base(m.group(2))
        if nz(m.group(2)) not in keys and not (len(base(w['short'])) >= 5 and (k2.startswith(base(w['short'])) or base(w['title']).startswith(k2) and len(k2) >= 5)): continue
        url = "https://manga.line.me" + m.group(1).replace("&amp;", "&")
        if url in seen or tried >= 3: continue
        seen.add(url); tried += 1
        time.sleep(1)
        p = get(url)
        if "小説" in (re.search(r"<title>(.*?)</title>", p, re.S) or [None, ""])[1]: continue
        if same_author(w, txt(p)[:6000]):
            return (m.group(2), "", url)
    return None
def main():
    ws = json.load(open(os.path.join(ROOT, "data", "works.json"), encoding="utf-8"))
    out = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    for i, w in enumerate(ws):
        if w["id"] in out: continue
        rec = {}
        hosts = " ".join(w["links"])
        for name, fn, host in (("cmoa", cmoa, "cmoa.jp"), ("mecha", mecha, "mechacomic.jp"), ("line", line, "manga.line.me")):
            if host in hosts: continue
            try: c = fn(w)
            except Exception as e: c = None
            if c: rec[name] = {"url": c[2], "title": c[0], "authors": c[1]}
            time.sleep(1.2)
        out[w["id"]] = rec
        json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(i + 1, len(ws), w["short"][:24], list(rec), flush=True)
if __name__ == "__main__":
    main()
