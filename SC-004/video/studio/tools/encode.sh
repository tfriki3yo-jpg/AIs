#!/bin/bash
set -e; cd "$(dirname "$0")/.."; O=../episodes/$1/out
ffmpeg -y -loglevel error -framerate 30 -i $O/frames/%05d.jpg -i $O/mix_raw.wav -af "volume=${2:-3.4}dB,alimiter=limit=0.84:level=false,aresample=48000" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -vf "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart -shortest $O/$1.mp4
