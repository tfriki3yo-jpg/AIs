#!/bin/bash
# safe.sh <ep> [列数]  st.sh で作った静止画に、YouTubeショートのボタンや題名が重なる場所を赤く塗って一覧にする → out/safe.jpg
# 赤の範囲は、りきのiPhoneの画面から測った値(2026/12/31)。文字が赤に入っていたら位置を直す
cd "$(dirname "$0")/../../episodes/$1/out"; R=red@0.45:t=fill
ffmpeg -y -loglevel error -pattern_type glob -i 'stills/*.jpg' -vf "drawbox=0:0:1080:220:$R,drawbox=0:1400:1080:520:$R,drawbox=880:1000:200:400:$R,drawbox=0:220:37:1180:$R,drawbox=1043:220:37:780:$R,scale=430:-1,tile=${2:-6}x$(( ($(ls stills/*.jpg|wc -l)+${2:-6}-1)/${2:-6} ))" -frames:v 1 -update 1 safe.jpg
