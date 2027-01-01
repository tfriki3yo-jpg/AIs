# 盾86枚（ブロワ516台・LED）、冒頭の魔法（M・N）、卵が割れるCG（H）の全コマ。第7稿の設定。作業フォルダで実行。4コアで約2時間
# できたコマは飛ばすので、止まっても同じコマンドで続きから描ける。barrier.py の L と stack.json（tts.py の stack() の結果）の場所を先に合わせる
# egghit.py は scene.py が作る lab.blend と shot.py を使う
P=${P:-../bl/bin/python}; export TBM=24 OUT=${OUT:-bar7}; mkdir -p $OUT
r(){ n=$1; a=$2; b=$3; s=$4; $P -W ignore barrier.py $n $a $b $s 960 6; }
(r M 0 50 1; r D 0 110 2; r C 0 84 2; r D 1 110 2; r C 1 84 2) & 
(r N 0 50 1; r E 0 96 6; r G 0 84 2; r A 0 100 2; r A 1 100 2) &
($P -W ignore egghit.py 0 84 1 960 10 $OUT/H; r B 0 84 2; r B 1 84 2) & wait
for s in A B C D E G H M N; do $P bdev.py "$OUT/$s*.exr" & done; wait   # 現像して .jpg にする
