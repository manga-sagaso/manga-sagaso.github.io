# 次に読む漫画さがしナビ（旧名: 漫画かけ合わせナビ）
https://manga-sagaso.github.io/

1 つの漫画に当てはまるジャンルを全部付け、ジャンルごと・かけ合わせごとのページを作るサイト。

## 作品を足す手順
1. `~/knowledge-os/raw/manga/manga_notes.csv` に作品（正式な題名・作者・あらすじ・公式ページ）を足す。あらすじは公式ページをもとに自分の言葉で書く（写さない・感想を作らない）
2. `data/tags.json` の `works` に「題名の先頭・短い題名・ジャンル」を足す。ジャンルは公式の紹介から読み取れるものだけ。大人向けの表記がある作品は `exclude` に入れる
3. `python3 tools_import.py && python3 build.py`
4. 差分を見てから commit・push

## 決まり
- 表紙などの画像は載せない
- 広告の ID（`data/site.json` の amazon_tag・rakuten_affiliate_id）が空の間は、ふつうの検索リンクとして出る

## ジャンルの絵（2026-12-15）
- ジャンル一覧の上の絵は `assets/genres-header.jpg`、ジャンルごとの絵は `assets/genre/<slug>.jpg`（320×320）
- ChatGPT で 3×3 マスの絵（文字なし）を作り、`python3 tools_slice.py <画像> <ジャンル9個>` で切り分ける（2×2 マスの絵ならジャンル 4 個）
- 新しいジャンルを足したら `data/tags.json` の tag_slugs に足し、絵も作る（絵が無いジャンルは文字だけのボタンで出る）
- 文字っぽい模様や印が入ったマスは、塗って消してから使う

## かけ合わせの絵（2026-12-16）
- `assets/mix/<slug-x-slug>.jpg`（400×400）があれば、その組の専用の絵として出る。無い組は、ジャンルの絵を 2〜4 枚組み合わせて自動で表示する
- 専用の絵は ChatGPT で 3×3 マス（文字なし・人物なし）を作り、`python3 tools_mix_slice.py <画像> "異世界×転生" …（9 組）` で切り分ける
