# 盾が割れる写実CGの全コマ（第3稿で使った設定）。作業フォルダで実行する。4コアで約80〜90分
# できたコマは飛ばすので、止まっても同じコマンドで続きから描ける
# barrier.py の L（作業フォルダ）と、盾の時刻を読む timeline.json の場所を、先に自分の環境に合わせる
P=${P:-../bl/bin/python}; export TBM=24
r(){ $P -W ignore barrier.py $1 0 $2 $3 960 6; }
r A 100 2; r D 110 2; r C 84 2; r B 84 2; r E 96 6; r G 84 2; r F 130 2
for a in "A 1 100" "C 1 84" "D 1 110" "B 1 84"; do $P -W ignore barrier.py $a 2 960 6; done
for s in A B C D E F G; do $P bdev.py "bar/$s*.exr" & done; wait   # 現像して .jpg にする
