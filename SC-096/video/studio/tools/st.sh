#!/bin/bash
# st.sh <ep> <列数> t1,t2..  静止画を作って一覧にする
cd "$(dirname "$0")/.."; O=../episodes/$1/out; rm -f $O/stills/*; timeout 170 node tools/render.mjs $1 stills $3 && tools/sheet.sh $O/sheet.jpg $2 $O/stills/*.jpg
