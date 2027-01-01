# SC-094 モーツァルトに2026年の紅白歌合戦を見せてみた

- 動画の作り方：`video/studio/README.md`。声を作ったあと `python studio/tools/waves.py episodes/SC-094` も実行する（画面に出す波形）
- 台本：`video/episodes/SC-094/script.json`、投稿用の文章と出典：同じ場所の `post.md`
- 今回足した部品：`chars.js` の mozart / kotatsu / portal / sheet、`tts.py` の歌声（`"sing"`）、手紙風の字幕（`scenes.js` の mcap）
- 曲は `sound.py` で作ったオリジナル

## 3話版（SC-094-1〜3）
- 1話 YOASOBI「アイドル」（ステージの場面あり）、2話 Ado、3話 Mrs. GREEN APPLE。BGMは入れず、投稿のときにYouTubeの「サウンドを追加」で付ける
- `scenes.js` と `sound.py` は、2話と3話が同じ中身。1話はステージと踊りを足した別の版。台本にあるセリフの場面だけが出る
