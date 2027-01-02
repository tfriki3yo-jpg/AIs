#!/bin/bash
# 完成版の映像をそのまま使い、音だけBGMなしに差し替える: encode_nobgm.sh <ep> <dB>
set -e; cd "$(dirname "$0")/.."; O=../episodes/$1/out
ffmpeg -y -loglevel error -i $O/$1.mp4 -i $O/mix_nobgm.wav -map 0:v -map 1:a -c:v copy -af "volume=${2:-3.4}dB,alimiter=limit=0.84:level=false,aresample=48000" -c:a aac -b:a 256k -movflags +faststart -shortest $O/$1_BGMなし.mp4
