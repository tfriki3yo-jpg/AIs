# LONG-01 のショート（たて画面、約56秒）
本編（第11稿）の見どころをまとめた1本。最後は「計算のぜんぶは 本編で！」で本編へつなぐ。

- `script.py`：台本。`scenes.js`：たて画面の絵（部屋と実験の映像は `../draft/scenes.js` を使う）
- たて画面の写実CG：`../test/vshort.py`（本番、盾1枚、86枚）と `../test/zoltunnel.py`（最初のゾルトラーク。幅x高さを指定）
- 作り方：`SCRIPT_DIR=short` で `draft/tts.py`、`draft/mix.py`、`SHORT=1` で `draft/render.mjs`。CGは作業フォルダの `vcg/` に置く
- 投稿文は `post.md`。数字は本編と同じ計算
