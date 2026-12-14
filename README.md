# 漫画かけ合わせナビ
https://masabee1029.github.io/manga-genre-navi/

1 つの漫画に当てはまるジャンルを全部付け、ジャンルごと・かけ合わせごとのページを作るサイト。

## 作品を足す手順
1. `~/knowledge-os/raw/manga/manga_notes.csv` に作品（正式な題名・作者・あらすじ・公式ページ）を足す。あらすじは公式ページをもとに自分の言葉で書く（写さない・感想を作らない）
2. `data/tags.json` の `works` に「題名の先頭・短い題名・ジャンル」を足す。ジャンルは公式の紹介から読み取れるものだけ。大人向けの表記がある作品は `exclude` に入れる
3. `python3 tools_import.py && python3 build.py`
4. 差分を見てから commit・push

## 決まり
- 表紙などの画像は載せない
- 広告の ID（`data/site.json` の amazon_tag・rakuten_affiliate_id）が空の間は、ふつうの検索リンクとして出る
