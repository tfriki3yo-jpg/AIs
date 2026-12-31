#!/bin/bash
# 全編の書き出し: build.sh <ep> [並列数]   （tts.py と mix.py を先に実行）
set -e; cd "$(dirname "$0")/.."; O=../episodes/$1/out; rm -rf $O/frames
node tools/render.mjs $1 video ${2:-4}
tools/encode.sh $1
