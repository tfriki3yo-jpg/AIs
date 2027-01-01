# 第8稿で足した場面（冒頭の魔法と実物、引きの絵、スローの続き）は下の「第8稿」の所
# 盾86枚（ブロワ516台・LED）、冒頭の魔法（M・N）、卵が割れるCG（H）の全コマ。第7稿の設定。作業フォルダで実行。4コアで約2時間
# できたコマは飛ばすので、止まっても同じコマンドで続きから描ける。barrier.py の L と stack.json（tts.py の stack() の結果）の場所を先に合わせる
# egghit.py は scene.py が作る lab.blend と shot.py を使う
P=${P:-../bl/bin/python}; export TBM=24 OUT=${OUT:-bar7}; mkdir -p $OUT
r(){ n=$1; a=$2; b=$3; s=$4; $P -W ignore barrier.py $n $a $b $s 960 6; }
(r D 0 110 2; r C 0 84 2; r D 1 110 2; r C 1 84 2) & 
(r E 0 96 6; r G 0 84 2; r A 0 100 2; r A 1 100 2) &
($P -W ignore egghit.py 0 84 1 960 10 $OUT/H; r B 0 84 2; r B 1 84 2) & wait
# ---- 第8稿: M=黒い攻撃魔法 N=実物の盾（magic.py）、W=本当の速さの引きの絵、I J K O Q R=スローの続き。4コアで約3時間
(r I 0 58 2; r J 0 14 1; r Q 0 82 2; r K 0 63 2; r O 0 14 1; r R 0 92 2) &
(SB=3 $P -W ignore magic.py magic 0 72 1 960 8 $OUT/M; $P -W ignore magic.py real 0 72 2 960 8 $OUT/N) &
(r W 13 30 1; for k in 0 30 32 34 36 40 44 50 59; do r W $k $((k+1)) 1; done) & wait
for s in A B C D E G H I J K M N O Q R W; do $P bdev.py "$OUT/$s*.exr" & done; wait   # 現像して .jpg にする
