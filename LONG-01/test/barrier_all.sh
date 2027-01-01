# 盾77枚（LED式）と、球が卵に当たる写実CGの全コマ（第5稿で使った設定）。作業フォルダで実行する。4コアで約2時間
# できたコマは飛ばすので、止まっても同じコマンドで続きから描ける
# barrier.py の L（作業フォルダ）と、盾の時刻を読む stack.json（tts.py の stack() の結果）の場所を、先に自分の環境に合わせる
# egghit.py は scene.py が作る lab.blend と shot.py を使う
P=${P:-../bl/bin/python}; export TBM=24 OUT=${OUT:-bar5}; mkdir -p bar2 $OUT
$P -W ignore egghit.py 0 84 1 960 10 bar2/H
r(){ $P -W ignore barrier.py $1 0 $2 $3 960 6; }
r A 100 2; r D 110 2; r C 84 2; r B 84 2; r E 96 6; r G 84 2; r F 130 2
for a in "A 1 100" "C 1 84" "D 1 110" "B 1 84"; do $P -W ignore barrier.py $a 2 960 6; done
for s in A B C D E F G; do $P bdev.py "$OUT/$s*.exr" & done; $P bdev.py 'bar2/H*.exr' & wait; cp bar2/H*.jpg $OUT/   # 現像して .jpg にする
