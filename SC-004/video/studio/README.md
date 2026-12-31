# 動画スタジオ（科学×コメディ Shorts）

台本データ → 声 → 時間軸 → 3D映像 → 音の合成 → MP4 を、プログラムだけで作る仕組みです。

## 作り方
1. `episodes/<回>/script.json` にセリフ、声、間を書く
2. VOICEVOXエンジンを起動し（ポート50021）、`python studio/tools/tts.py episodes/<回>` … 声と `out/timeline.json` ができる。必要なPython部品は numpy、scipy
3. `episodes/<回>/scenes.js` に場面を書く。場面の開始と終了はセリフIDから決まるので、声を作り直しても映像がずれない
4. `studio/tools/st.sh <回> 6 1.0,5.5,20` … 指定した秒の静止画を一覧で確認
5. `python studio/tools/mix.py episodes/<回>` … BGM、効果音、声の合成。効果音を鳴らす位置は `episodes/<回>/sound.py` に回ごとに書く
6. `studio/tools/build.sh <回> 4` … 全編を書き出す（4並列で約5分）

初回と再起動後は `studio/setup.sh <作業フォルダ>`（部品の用意と声エンジンの起動。初回は約1分）。Playwright（Chromium）とffmpegも必要です。

## 使い回せる部品
| 部品 | 場所 |
|---|---|
| 俺、ハカル（頭部センサー交換式）、猫、審査員、匿名の人物 | `lib/chars.js` ore / hakaru / cat / judge / person |
| 猫の引っ越し道具（帽子、スーツケース、ダンボール、トラック） | `lib/chars.js` moverCap / suitcase / carton / truck |
| スカンク、ドリアン、缶、靴下、足、王冠、フラスコ、ドーム、目薬 | `lib/chars.js` |
| 臭いの煙 | `lib/chars.js` stink |
| 字幕、注記、順位ボード | `lib/stage.js` caption / note / board |
| 144p化、モザイク、ニュースの中継小窓 | `lib/stage.js` pixelate / inset |
| ニュース番組、数式と宇宙、対数の塔、入場ゲート、匿名インタビュー | `episodes/SC-069/scenes.js` の場面5、6、5、2、9 |
| 全順位の発表表（倍率つき）、未測定スタンプ、鼻の審査員 | `episodes/SC-069-v2/scenes.js` の場面5、3 |
| 効果音16種、BGM、こもった声、低い声 | `tools/mix.py` |

## 決まりごと
- 答えが出ないときは画質を落とす。猫は毎回無言で判定する。誰も異変にツッコまない
- 数値には注記を付け、測っていないものに順位を付けない
- VOICEVOXのクレジットを概要欄に必ず書く
