# 部分再生成（試験版）

既存の build.sh は変更しない。新しい回へ studio をコピーしてから、tts.py と mix.py を実行し、以下を使う。SC-095の完成データでは実行しない。

```sh
python3 studio/tools/partial_render.py SC-xxx full --workers 4
# scenes.js の局所修正後（例：0〜120コマ）
python3 studio/tools/partial_render.py SC-xxx partial --workers 4 --ranges 0-120 --confirm-local-scene-edit
studio/tools/encode.sh SC-xxx # プレビューのみ
# 完成版は必ず全編再生成してから encode/fin3 を実行
python3 studio/tools/partial_render.py SC-xxx full --workers 4
studio/tools/encode.sh SC-xxx
```

範囲は両端を含む。場面境界・遷移も含める。変更の影響範囲は自動判定しない。共有部品・タイムライン・素材・並列数の変更時は full を使う。ブラウザやOSの更新後も full を使う。同じ回の同時実行は禁止。失敗時は full で復旧する。キャッシュは out 内に置き、Gitに入れない。

## Claudeによる旧版381e19dの検証
TEST-01、1788コマ、4並列。全編118.5/116.5秒、143コマ11.1秒、encode 54.5秒。合計約172→66秒。1787/1788一致、1315番の差はstage.jsのglowに起因（Claude担当）。旧版では範囲漏れを検出できなかった。新版の速度・同一性は未確認。

## 新版の再検証（未実施）
- 新しいテスト回で full の時間と部分再生成の時間を計測。ハッシュ計算込みの総時間も測る。
- 部分再生成結果を別の作業場所に退避し、修正後の全編再生成と全コマのハッシュ・ピクセルを比較する。差があれば採用しない。
- タイムライン変更、共通部品変更、欠落コマ、範囲外指定、途中失敗で再利用を拒否することを確認。
- st.sh と safe.sh で画面を確認し、完成動画の解像度・長さ・音量・ピーク・黒画面・音声同期を確認。

実行環境による差や描画の順序依存は未確認。新版の速度改善は未計測。既存の書き出し方法を維持する。

新版は1秒ごと、セリフの開始・中間・終了、指定範囲の前後のコマを別フォルダで比較する。場面そのものの境界は自動判定しない。抜き取り検査なので完全保証ではない。描画順依存による誤拒否もあり得る。完成版は必ずfullを実行する（運用ルールであり既存encode/fin3の強制ガードではない）。Node、Playwright、Chromiumの版とブラウザ実体のハッシュを記録する。Linuxのflockで同ツール同士の同時実行を拒否する。従来のbuild.sh等との同時実行は引き続き禁止。音響・投稿文・圧縮用の一部ファイルはハッシュ対象外。encodeは毎回別途必要。
