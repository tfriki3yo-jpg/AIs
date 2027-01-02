# LONG-01 のショート（たて画面、約56秒）
本編（第11稿）の見どころをまとめた1本。最後は「計算のぜんぶは 本編で！」で本編へつなぐ。

- `script.py`：台本。`scenes.js`：たて画面の絵（部屋と実験の映像は `../draft/scenes.js` を使う）
- たて画面の写実CG：`../test/vshort.py`（本番、盾1枚、86枚）と `../test/zoltunnel.py`（最初のゾルトラーク。幅x高さを指定）
- 作り方：`SCRIPT_DIR=short` で `draft/tts.py`、`draft/mix.py`、`SHORT=1` で `draft/render.mjs`。CGは作業フォルダの `vcg/` に置く
- 投稿文は `post.md`。数字は本編と同じ計算

## 予告編2本（こちらを使う。上の56秒の版は、りきの希望で見送り）
- `teaser1/script.py`：かっこいい版（約30秒）。最初は猫の解説、最後は猫だけ。残り1枚・時速約8kmで真っ暗にして「続きは、本編で！」
- `teaser2/script.py`：笑える版（約27秒）。金額を最初に出し、オチの一言だけピー音で隠す
- 絵は2本とも `scenes.js`。`SCRIPT_DIR` にそれぞれのフォルダを指定して作る
