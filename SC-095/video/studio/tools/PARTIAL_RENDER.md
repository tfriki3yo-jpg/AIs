# 部分再生成（試験版）

既存の build.sh は変更しない。新しい回へ studio をコピーしてから、tts.py と mix.py を実行し、以下を使う。SC-095の完成データでは実行しない。

```sh
python3 studio/tools/partial_render.py SC-xxx full --workers 4
# scenes.js の局所修正後（例：0〜120コマ）
python3 studio/tools/partial_render.py SC-xxx partial --workers 4 --ranges 0-120 --confirm-local-scene-edit
studio/tools/encode.sh SC-xxx
```

範囲は両端を含む。場面境界・遷移も含める。変更の影響範囲は自動判定しない。共有部品・タイムライン・素材・並列数の変更時は full を使う。ブラウザやOSの更新後も full を使う。同じ回の同時実行は禁止。失敗時は full で復旧する。キャッシュは out 内に置き、Gitに入れない。

## 検証（未実施）
- 新しいテスト回で full の時間と部分再生成の時間を計測。ハッシュ計算込みの総時間も測る。
- 部分再生成結果を別の作業場所に退避し、修正後の全編再生成と全コマのハッシュ・ピクセルを比較する。差があれば採用しない。
- タイムライン変更、共通部品変更、欠落コマ、範囲外指定、途中失敗で再利用を拒否することを確認。
- st.sh と safe.sh で画面を確認し、完成動画の解像度・長さ・音量・ピーク・黒画面・音声同期を確認。

実行環境による差や描画の順序依存は未確認。速度改善も未計測。既存の書き出し方法を維持する。
