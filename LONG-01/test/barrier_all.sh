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
# ---- 第9稿: Y=卵の後ろから見た絵、D・R(60〜)=卵を置いて描き直し、V・S=ブロワなしの魔法、L・T=レーザーと音で浮く球。4コアで約2時間
# (r D 0 110 1; r R 60 92 2; r Y 0 72 1)
# $P -W ignore magicball.py wide 0 96 1 960 8 $OUT/V; $P -W ignore magicball.py slow 0 152 1 960 8 $OUT/S
# $P -W ignore props.py laser 0 120 1 960 14 $OUT/L; $P -W ignore props.py sono 0 120 2 960 16 $OUT/T
# ---- 第10稿: X=盾1枚の中身（4コマおき）と、ブロワが消える前、Z=消えたあと。4コアで約40分
# for q in "X 0 677" "X 700 821" "Z 700 821"; do $P -W ignore barrier.py $q 4 1280 10; done
