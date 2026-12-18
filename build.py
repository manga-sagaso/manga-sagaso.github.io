#!/usr/bin/env python3
"""次に読む漫画さがしナビ（旧名: 漫画かけ合わせナビ。2026-12-15 本人指示で改名）を docs/ に書き出す。
入力: data/site.json, data/works.json（tools_import.py が作る）, data/tags.json
画像ファイルは持たない（表紙も載せない）。"""
import json, os, re, html, urllib.parse, datetime, shutil, itertools

ROOT = os.path.dirname(os.path.abspath(__file__))
D = lambda n: json.load(open(os.path.join(ROOT, "data", n), encoding="utf-8"))
S, WORKS, T = D("site.json"), D("works.json"), D("tags.json")
SLUG = T["tag_slugs"]
OUT = os.path.join(ROOT, "docs")
BASE = S["site_url"].rstrip("/") + "/"
TODAY = datetime.date.today().isoformat()
esc = lambda s: html.escape(str(s or ""), quote=True)
N = len(WORKS)

# ---------- ジャンルの集計 ----------
BY_TAG = {}
for w in WORKS:
    for t in w["tags"]: BY_TAG.setdefault(t, []).append(w)
TAGS = sorted(BY_TAG, key=lambda t: (-len(BY_TAG[t]), list(SLUG).index(t)))
# かけ合わせは 2〜4 個（2026-12-15 本人指示「掛け合わせは2個だけじゃない。3個や4個もある」）。
# ページにする条件: 2 個は 2 作品以上、3 個・4 個は 3 作品以上（中身の薄いページを増やさないため）
TORDER = {t: i for i, t in enumerate(SLUG)}
MIN_WORKS = {2: 2, 3: 3, 4: 3}
COMBO = {}
for w in WORKS:
    ts = sorted(w["tags"], key=TORDER.get)
    for k in MIN_WORKS:
        for p in itertools.combinations(ts, k): COMBO.setdefault(p, []).append(w)
MIXK = {k: sorted([(p, ws) for p, ws in COMBO.items() if len(p) == k and len(ws) >= MIN_WORKS[k]], key=lambda x: (-len(x[1]), [TORDER[t] for t in x[0]])) for k in MIN_WORKS}
MIX = MIXK[2]
ALLMIX = MIXK[2] + MIXK[3] + MIXK[4]
MIXSET = {p for p, _ in ALLMIX}
mix_path = lambda *p: "mix/%s.html" % "-x-".join(SLUG[t] for t in p)
def mixlink(p, rel=""):
    return '<a class="mixl" href="%s%s"><b>%s</b><i>%d作品</i></a>' % (rel, mix_path(*p), "<span>×</span>".join(esc(t) for t in p), len(COMBO[p]))
# かけ合わせの絵（2026-12-16 本人指示）。assets/mix/<slug-x-slug>.jpg（ChatGPT で作った専用の絵）があればそれを、無ければジャンルの絵を 2〜4 枚組み合わせて出す
MDIR = os.path.join(ROOT, "assets", "mix")
mix_file = lambda p: "-x-".join(SLUG[t] for t in p) + ".jpg"
HAS_MIMG = {p for p in MIXSET if os.path.exists(os.path.join(MDIR, mix_file(p)))}
HAS_GIMG = {t for t in SLUG if os.path.exists(os.path.join(ROOT, "assets", "genre", SLUG[t] + ".jpg"))}
def mimg(p, rel="", lazy=True):
    lz = ' loading="lazy"' if lazy else ""
    if p in HAS_MIMG:
        return '<span class="mt"><img src="%simg/mix/%s" width="400" height="400"%s alt="%sを1枚に混ぜた絵"></span>' % (rel, mix_file(p), lz, esc("と".join(p)))
    if not set(p) <= HAS_GIMG: return ""
    return '<span class="mt m%d">%s</span>' % (len(p), "".join('<img src="%simg/genre/%s.jpg" width="320" height="320"%s alt="">' % (rel, SLUG[t], lz) for t in p))
def mixcard(p, rel=""):
    im = mimg(p, rel)
    return mixlink(p, rel) if not im else '<a class="mixc" href="%s%s">%s<b>%s</b><i>%d作品</i></a>' % (rel, mix_path(*p), im, "<span>×</span>".join("<u>%s</u>" % esc(t) for t in p), len(COMBO[p]))
KNAME = {2: "2つ", 3: "3つ", 4: "4つ"}

# ---------- 読める場所 ----------
READ = [("cmoa.jp", "コミックシーモア"), ("mechacomic.jp", "めちゃコミック"), ("manga.line.me", "LINEマンガ"), ("piccoma.com", "ピッコマ"), ("manga-up.com", "マンガUP!"), ("manga-bang.com", "マンガBANG"),
        ("tonarinoyj.jp", "となりのヤングジャンプ"), ("to-corona-ex.com", "コロナEX"),
        ("comic-walker.com", "カドコミ"), ("magcomi.com", "マグコミ"), ("firecross.jp", "ファイアCROSS"), ("comicpash.jp", "コミックPASH!"),
        ("championcross.jp", "チャンピオンクロス"), ("youngchampion.jp", "ヤングチャンピオン"), ("mangahot.jp", "マンガほっと"), ("ganganonline.com", "ガンガンONLINE"),
        ("comic-gardo.com", "コミックガルド"), ("gaugau.futabanet.jp", "がうがうモンスター"), ("comic-earthstar.com", "コミック アース・スター"),
        ("shonenjumpplus.com", "少年ジャンプ+"), ("alphapolis.co.jp", "アルファポリス"), ("manga-park.com", "マンガPark"), ("novema.jp", "ノベマ!"), ("berrys-cafe.jp", "Berry's Cafe")]
PUB = [("kadokawa.co.jp", "KADOKAWA"), ("hifumi.co.jp", "一二三書房"), ("sbcr.jp", "SBクリエイティブ"), ("over-lap.co.jp", "オーバーラップ"),
       ("square-enix.com", "スクウェア・エニックス"), ("hakusensha.co.jp", "白泉社"), ("shonengahosha.co.jp", "少年画報社"),
       ("shueisha.co.jp", "集英社"), ("123hon.com", "一二三書房"), ("akitashoten.co.jp", "秋田書店"), ("kodansha.co.jp", "講談社"), ("sorajima.jp", "ソラジマ"), ("bunkasha.co.jp", "ぶんか社"),
       ("e-comi.shogakukan.co.jp", "小学館"), ("shonenjump.com", "少年ジャンプ"), ("takeshobo.co.jp", "竹書房"), ("shonenmagazine.com", "週刊少年マガジン")]
ADS = bool(S.get("amazon_tag") or S.get("rakuten_affiliate_id"))
ASPS_TXT = "・".join(n for k, n in (("amazon_tag", "Amazonアソシエイト"), ("rakuten_affiliate_id", "楽天アフィリエイト")) if S.get(k))
def amazon(q):
    return "https://www.amazon.co.jp/s?k=" + urllib.parse.quote_plus(q) + "&i=digital-text" + ("&tag=" + S["amazon_tag"] if S.get("amazon_tag") else "")
def rakuten(q):
    s = "https://books.rakuten.co.jp/search?sitem=" + urllib.parse.quote(q) + "&g=101"
    return "https://hb.afl.rakuten.co.jp/hgc/" + S["rakuten_affiliate_id"] + "/?pc=" + urllib.parse.quote(s, safe="") if S.get("rakuten_affiliate_id") else s
STORES = json.load(open(os.path.join(ROOT, "data", "stores.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "data", "stores.json")) else {}
def read_box(w):
    read, pub, seen = [], [], set()
    # 2026-12-18 本人「一箇所だけなの？他でも読めるよね？追加して」: tools_stores.py が題名と作者を照合できた店（data/stores.json）も並べる
    more = [v["url"] for k, v in sorted(((k, v) for k, v in STORES.get(w["id"], {}).items() if isinstance(v, dict)), key=lambda kv: ("line", "cmoa", "mecha").index(kv[0]) if kv[0] in ("line", "cmoa", "mecha") else 9)]
    for u in list(w["links"]) + more:
        host = urllib.parse.urlparse(u).netloc
        r = next((n for d, n in READ if host.endswith(d)), None)
        p = next((n for d, n in PUB if host.endswith(d)), None)
        if r and r not in seen:
            seen.add(r); read.append('<a class="btn b-read" href="%s" target="_blank" rel="noopener">%sで読む</a>' % (esc(u), esc(r)))
        elif p and p not in seen and "blog." not in host:
            seen.add(p); pub.append('<a class="btn b-pub" href="%s" target="_blank" rel="noopener">%sの公式ページ</a>' % (esc(u), esc(p)))
    rel = lambda on: "nofollow sponsored noopener" if on else "nofollow noopener"
    shop = ('<a class="btn b-shop" href="%s" target="_blank" rel="%s">Amazonで電子書籍を探す</a>' % (esc(amazon(w["short"])), rel(S.get("amazon_tag"))) +
            '<a class="btn b-shop" href="%s" target="_blank" rel="%s">楽天Koboで探す</a>' % (esc(rakuten(w["short"])), rel(S.get("rakuten_affiliate_id"))))
    return ('<section class="read"><h2>読めるのはココ</h2><div class="btns">%s</div>'
            '<p class="sub-h">まとめて読みたい時は</p><div class="btns">%s</div>'
            '<p class="muted">配信の状況は変わることがあります。無料で読める話数や価格は、各ページの表示が最新です。</p></section>') % ("".join(read + pub), shop)

# ---------- 部品 ----------
def chip(t, rel="", cnt=False):
    return '<a class="chip" href="%sgenre/%s.html">%s%s</a>' % (rel, SLUG[t], esc(t), '<i>%d</i>' % len(BY_TAG[t]) if cnt else "")
def card(w, rel=""):
    return ('<article class="wcard" data-tags="%s"><h3><a href="%swork/%s.html">%s</a></h3><p class="au">%s</p><p class="intro">%s</p>'
            '<div class="chips">%s</div><a class="more" href="%swork/%s.html">読める場所を見る</a></article>') % (
        esc("|".join(w["tags"])), rel, w["id"], esc(w["short"]), esc(w["authors"]), esc(w["intro"]),
        "".join(chip(t, rel) for t in w["tags"]), rel, w["id"])

GA = S.get("ga_measurement_id")
GA_TAG = ('<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script><script>window.dataLayer=window.dataLayer||[];'
          'function gtag(){dataLayer.push(arguments)}gtag("js",new Date());gtag("config","%s");</script>' % (GA, GA)) if GA else ""
SITEMAP = []
def page(path, title, desc, body, rel=""):
    full = title if title == S["seo_title"] else "%s｜%s" % (title, S["name"])
    canon = BASE + path.replace("index.html", "")
    nav = "".join('<a href="%s%s">%s</a>' % (rel, u, l) for u, l in
                  [("index.html", "次の漫画を探す"), ("genres.html", "ジャンル一覧"), ("about.html", "このサイトについて")])
    h = """<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{full}</title><meta name="description" content="{desc}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{full}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canon}">
<meta property="og:type" content="website"><meta property="og:image" content="{base}img/header.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{rel}style.css?v={v}">{ga}</head><body>{pr}
<header class="top"><a class="logo" href="{rel}index.html"><b>{name}</b><small>{catch}</small></a><nav>{nav}</nav></header>
<main>{body}</main>
<footer><p>{name}　{catch}</p><p><a href="{rel}about.html">このサイトについて</a>・<a href="{rel}privacy.html">プライバシーポリシー</a></p>
<p class="muted">{adnote}紹介文は各作品の公式ページの内容をもとにAIで下書きし、運営者が確認しています。作品の権利は各権利者に帰属します。表紙などの画像は載せていません。</p></footer>
<script src="{rel}app.js?v={v}"></script></body></html>""".format(
        full=esc(full), desc=esc(desc), canon=canon, rel=rel, v=TODAY.replace("-", ""), ga=GA_TAG,
        pr='<p class="pr">当サイトはアフィリエイト広告（%s）を利用しています</p>' % ASPS_TXT if ADS else "",
        name=esc(S["name"]), catch=esc(S["catch"]), nav=nav, body=body, adnote="ヘッダー・ジャンル・かけ合わせの絵はAI（ChatGPT）で作ったオリジナルのイラストです。", base=BASE)
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(h); SITEMAP.append(canon)

if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
for f in ("style.css", "app.js"): shutil.copy(os.path.join(ROOT, "assets", f), os.path.join(OUT, f))
os.makedirs(os.path.join(OUT, "img")); shutil.copy(os.path.join(ROOT, "assets", "header.jpg"), os.path.join(OUT, "img", "header.jpg")); shutil.copy(os.path.join(ROOT, "assets", "genres-header.jpg"), os.path.join(OUT, "img", "genres-header.jpg"))  # ChatGPT で作ったヘッダー画像（2026-12-15 本人指示。文字なし・オリジナルの人物）

# ---------- トップ（選んだジャンルを全部ふくむ作品だけ残す） ----------
pick = "".join('<button type="button" class="chip pick" data-tag="%s" aria-pressed="false">%s<i>%d</i></button>' % (esc(t), esc(t), len(BY_TAG[t])) for t in TAGS)
mixl = "".join(mixcard(p) for p, ws in MIXK[2][:18] + MIXK[3][:9] + MIXK[4][:6])
body = """<img class="hd" src="img/header.jpg" width="1400" height="695" alt="異世界・令嬢・学園ラブコメ・魔法バトル・癒やしの5つのジャンルを、漫画のコマのように並べたカラーのイラスト"><section class="hero"><p class="kicker">{n}作品・{nt}ジャンル</p><h1>次に読む漫画を<br>ジャンルを重ねて探す</h1><p class="lead">{lead}</p></section>
<section class="finder"><h2>ジャンルを選ぶ（いくつでも）</h2><div class="chips picks">{pick}</div>
<p class="result" aria-live="polite"><b id="cnt">{n}</b>作品が当てはまります <button type="button" id="reset" hidden>選び直す</button></p></section>
<section><h2 id="list-h">作品一覧</h2><div class="grid" id="grid">{cards}</div><p id="none" hidden>この組み合わせの作品は、まだ載せていません。ジャンルを1つ外すと見つかります。</p></section>
<section><h2>よくあるかけ合わせ</h2><div class="mixcs">{mixl}</div><p class="muted"><a href="genres.html">ジャンルとかけ合わせを全部見る</a></p></section>""".format(
    n=N, nt=len(TAGS), lead=S["lead_html"], pick=pick, cards="".join(card(w) for w in WORKS), mixl=mixl)
DESC = "次に読む漫画を探せます。1つの漫画に当てはまるジャンルを全部付けて、%d作品を%dジャンルで整理。異世界×転生、令嬢×婚約破棄など、ジャンルを重ねて読みたい一作を探せます。" % (N, len(TAGS))
page("index.html", S["seo_title"], DESC, body)

# ---------- ジャンル一覧 ----------
# ジャンルごとの小さな絵（ChatGPT で作った 9 マスの絵を切り分けたもの。assets/genre/<slug>.jpg がある分だけ絵つきカードにする）
GDIR = os.path.join(ROOT, "assets", "genre")
GIMG = {t for t in TAGS if os.path.exists(os.path.join(GDIR, SLUG[t] + ".jpg"))}
if GIMG:
    os.makedirs(os.path.join(OUT, "img", "genre"))
    for t in GIMG: shutil.copy(os.path.join(GDIR, SLUG[t] + ".jpg"), os.path.join(OUT, "img", "genre", SLUG[t] + ".jpg"))
if HAS_MIMG:
    os.makedirs(os.path.join(OUT, "img", "mix"))
    for p in HAS_MIMG: shutil.copy(os.path.join(MDIR, mix_file(p)), os.path.join(OUT, "img", "mix", mix_file(p)))
def gcard(t):
    return ('<a class="gcard" href="genre/%s.html"><img src="img/genre/%s.jpg" width="320" height="320" loading="lazy" alt="%sのイメージの絵"><b>%s</b><i>%d作品</i></a>'
            % (SLUG[t], SLUG[t], esc(t), esc(t), len(BY_TAG[t])))
NMIX = len(ALLMIX)
body = '<img class="hd" src="img/genres-header.jpg" width="1400" height="693" alt="剣と盾・王冠・魔法の杖・ドラゴン・手紙・通学かばんなど、ジャンルごとの小物が並ぶ本棚を見上げる二人のカラーのイラスト"><section class="hero s"><h1>ジャンル一覧</h1><p class="lead">%dジャンルと、2つ・3つ・4つのかけ合わせ%d組を並べました。気になる言葉はありますか？</p></section>' % (len(TAGS), NMIX)
rest = [t for t in TAGS if t not in GIMG]
body += '<section><h2>ジャンル</h2>%s%s</section>' % ('<div class="ggrid">%s</div>' % "".join(gcard(t) for t in TAGS if t in GIMG) if GIMG else "",
                                                   '<div class="chips">%s</div>' % "".join(chip(t, cnt=True) for t in rest) if rest else "")
for k in MIXK:
    if MIXK[k]: body += '<section><h2>%sのかけ合わせ（%d組）</h2><div class="mixcs">%s</div><div class="mixes">%s</div></section>' % (KNAME[k], len(MIXK[k]), "".join(mixcard(p) for p, ws in MIXK[k][:24]), "".join(mixlink(p) for p, ws in MIXK[k][24:]))
page("genres.html", "漫画のジャンル一覧とかけ合わせ", "漫画を%dジャンルと、2〜4ジャンルのかけ合わせ%d組で整理。作品数つきで、読みたいジャンルのページへ進めます。" % (len(TAGS), NMIX), body)

# ---------- ジャンルごとのページ ----------
for t in TAGS:
    ws = BY_TAG[t]
    rel_mix = [(p, x) for p, x in MIX if t in p]
    rel_more = [(p, x) for k in (3, 4) for p, x in MIXK[k] if t in p][:24]
    body = '<p class="crumb"><a href="../index.html">トップ</a> › <a href="../genres.html">ジャンル一覧</a> › %s</p>' % esc(t)
    body += '<section class="hero s"><p class="kicker">%d作品</p><h1>「%s」の漫画</h1><p class="lead">「%s」が当てはまる漫画を%d作品、ほかのジャンルと一緒に並べました。もう1つ重ねるなら、どのジャンルにしますか？</p></section>' % (len(ws), esc(t), esc(t), len(ws))
    if rel_mix:
        body += '<section><h2>「%s」とのかけ合わせ</h2><div class="mixcs">%s</div><div class="mixes">%s</div></section>' % (esc(t), "".join(
            mixcard(p, "../") for p, x in rel_mix[:12]), "".join(mixlink(p, "../") for p, x in rel_mix[12:]))
    if rel_more:
        body += '<section><h2>「%s」をふくむ3つ・4つのかけ合わせ</h2><div class="mixcs">%s</div></section>' % (esc(t), "".join(mixcard(p, "../") for p, x in rel_more))
    body += '<section><h2>作品</h2><div class="grid">%s</div></section>' % "".join(card(w, "../") for w in ws)
    page("genre/%s.html" % SLUG[t], "「%s」の漫画 %d作品" % (t, len(ws)),
         "「%s」が当てはまる漫画%d作品を、あらすじと読める場所つきで紹介。%s" % (t, len(ws), "、".join(w["short"] for w in ws[:3])[:60]), body, "../")

# ---------- かけ合わせのページ ----------
for p, ws in ALLMIX:
    k = len(p); name = "×".join(p); q = "」×「".join(esc(t) for t in p)
    body = '<p class="crumb"><a href="../index.html">トップ</a> › <a href="../genres.html">ジャンル一覧</a> › %s</p>' % esc(name)
    body += ('<section class="hero s mixhero">' + mimg(p, "../", False) + '<p class="kicker">%d作品</p><h1>「%s」の漫画</h1><p class="lead">%s%sが当てはまる漫画は%d作品です。あらすじを読んで、気になる一作は見つかりそうですか？</p>'
             '<div class="chips">%s</div></section>') % (len(ws), q, "と".join("「%s」" % esc(t) for t in p), "の両方" if k == 2 else "の%sすべて" % KNAME[k],
                                                        len(ws), "".join(chip(t, "../", True) for t in p))
    body += '<section><h2>作品</h2><div class="grid">%s</div></section>' % "".join(card(w, "../") for w in ws)
    sup = [(x, y) for x, y in MIXK.get(k + 1, []) if set(p) < set(x)][:12]
    sub = [x for x in itertools.combinations(p, k - 1) if x in MIXSET] if k > 2 else []
    if sup: body += '<section><h2>もう1つ重ねる</h2><div class="mixcs">%s</div></section>' % "".join(mixcard(x, "../") for x, y in sup)
    if sub: body += '<section><h2>1つ外して広げる</h2><div class="mixcs">%s</div></section>' % "".join(mixcard(x, "../") for x in sub)
    page(mix_path(*p), "「%s」の漫画 %d作品" % (name, len(ws)),
         "%sの%sが当てはまる漫画%d作品を、あらすじと読める場所つきで紹介。%s" % ("と".join("「%s」" % t for t in p), "両方" if k == 2 else "すべて", len(ws), "、".join(w["short"] for w in ws[:3])[:60]), body, "../")

# ---------- 作品ページ ----------
for w in WORKS:
    sim = sorted([(len(set(w["tags"]) & set(o["tags"])), o) for o in WORKS if o is not w], key=lambda x: -x[0])
    sim = [o for n_, o in sim if n_ >= 2][:4]
    wt = sorted(w["tags"], key=TORDER.get)
    mixes = [p for p in itertools.combinations(wt, 2) if p in MIXSET]
    mixes += sorted([p for k in (3, 4) for p in itertools.combinations(wt, k) if p in MIXSET], key=lambda p: (len(p), -len(COMBO[p])))[:12]
    body = '<p class="crumb"><a href="../index.html">トップ</a> › %s</p>' % esc(w["short"])
    body += '<article class="work"><h1>%s</h1>%s<p class="au">%s</p><div class="chips">%s</div><h2>どんな話？</h2><p class="intro big">%s</p></article>' % (
        esc(w["short"]), '<p class="full">%s</p>' % esc(w["title"]) if w["title"] != w["short"] else "", esc(w["authors"]),
        "".join(chip(t, "../") for t in w["tags"]), esc(w["intro"]))
    body += read_box(w)
    if mixes:
        body += '<section><h2>この作品のかけ合わせ</h2><div class="mixes">%s</div></section>' % "".join(
            mixlink(p, "../") for p in mixes)
    if sim:
        body += '<section><h2>ジャンルが近い作品</h2><div class="grid">%s</div></section>' % "".join(card(o, "../") for o in sim)
    page("work/%s.html" % w["id"], "%s｜ジャンルと読める場所" % w["short"][:32],
         ("%s（%s）。%s" % (w["short"][:30], "・".join(w["tags"][:5]), w["intro"]))[:120], body, "../")

# ---------- このサイトについて・プライバシー ----------
page("about.html", "このサイトについて", S["name"] + "の作り方と、紹介文・ジャンルの付け方について。",
     '<section class="hero s"><h1>このサイトについて</h1></section><section class="prose">%s</section>' % S["about_html"])
ad_txt = ("<h2>広告について</h2><p>当サイトは、%s のプログラムに参加しています。リンクを経由して商品が購入されると、運営者に紹介料が入ることがあります。%s</p>" % (ASPS_TXT, "Amazonのアソシエイトとして、当サイトは適格販売により収入を得ています。" if S.get("amazon_tag") else "")
          if ADS else "<h2>外部リンクについて</h2><p>各作品のページには、公式の配信ページ・出版社のページと、電子書籍の検索ページへのリンクがあります。</p>")
page("privacy.html", "プライバシーポリシー", S["name"] + "のアクセス解析と外部リンクについて。",
     '<section class="hero s"><h1>プライバシーポリシー</h1></section><section class="prose"><h2>アクセス解析</h2><p>当サイトは、利用状況を知るために Google アナリティクスを使っています。Cookie を使ってデータを集めますが、個人を特定する情報は含みません。ブラウザの設定で Cookie を無効にできます。</p>%s<h2>内容について</h2><p>配信の状況や価格は変わることがあります。最新の情報は、リンク先の各ページの表示をご確認ください。</p></section>' % ad_txt)

open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>'
    % "".join("<url><loc>%s</loc><lastmod>%s</lastmod></url>" % (u, TODAY) for u in SITEMAP))
open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % BASE)
open(os.path.join(OUT, ".nojekyll"), "w").write("")
print("built", len(SITEMAP), "pages:", N, "works /", len(TAGS), "genres /", len(MIXK[2]), "+", len(MIXK[3]), "+", len(MIXK[4]), "mixes")

# ---------- スクロールで現れる動き（サイトごとに種類を変える決まり。このサイトは koma＝コマが置かれる動き） ----------
FX_CSS = {"koma": ".fx{opacity:0;transform:translate(-10px,14px) rotate(-1.2deg)}.fx.fx-in{opacity:1;transform:none;transition:opacity .35s ease,transform .5s cubic-bezier(.2,1.3,.4,1)}"}
def fx_snippet(variant, sel, step=60):
    return ('<style id="fx-css">@media (prefers-reduced-motion:no-preference){%s}</style>'
            '<script id="fx-js">(function(){if(matchMedia("(prefers-reduced-motion: reduce)").matches)return;'
            'var L=[].slice.call(document.querySelectorAll(%s));if(!L.length)return;L.forEach(function(el){el.classList.add("fx")});'
            'function chk(){var h=window.innerHeight||document.documentElement.clientHeight;if(!h)return;var n=0;'
            'L=L.filter(function(t){if(t.getBoundingClientRect().top<h*.94){t.style.transitionDelay=Math.min(n++,6)*%d+"ms";t.classList.add("fx-in");'
            'setTimeout(function(){t.style.transitionDelay=""},1600);return false}return true});'
            'if(!L.length){removeEventListener("scroll",chk);removeEventListener("resize",chk)}}'
            'addEventListener("scroll",chk,{passive:true});addEventListener("resize",chk);addEventListener("load",chk);setTimeout(chk,60);setTimeout(chk,800)})()</script>') % (FX_CSS[variant], json.dumps(sel), step)
def fx_inject(out_dir, variant, sel):
    snip = fx_snippet(variant, sel); n = 0
    for root, _, files in os.walk(out_dir):
        for f in files:
            if not f.endswith(".html"): continue
            p = os.path.join(root, f); s = open(p, encoding="utf-8").read()
            if "</body>" not in s: continue
            s = re.sub(r'<style id="fx-css">.*?</script>', "", s, flags=re.S)
            open(p, "w", encoding="utf-8").write(s.replace("</body>", snip + "</body>", 1)); n += 1
    print("fx:", variant, n, "pages")
fx_inject(OUT, "koma", "main .wcard, main .mixl, main .read, main h2")
