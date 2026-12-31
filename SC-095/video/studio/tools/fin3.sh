#!/bin/bash
# fin3.sh <ep> <音量dB> <Bの開始コマ>  完成版 / 曲なし版 / リミックス用 の3本と軽量版を作って検査する
set -e; cd "$(dirname "$0")/../../episodes/$1/out"; mkdir -p drive; V="-c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709"; A="-c:a aac -b:a 256k -movflags +faststart"; F="volume=$2dB,alimiter=limit=0.84:level=false,aresample=48000"; S=$(python3 -c "print($3/30)")
ffmpeg -y -loglevel error -framerate 30 -i frames/%05d.jpg -i mix_raw.wav -af "$F" $V $A -shortest $1.mp4 &
ffmpeg -y -loglevel error -framerate 30 -start_number $3 -i frames/%05d.jpg -ss $S -i mix_nobgm.wav -af "$F" $V $A -shortest $1_remix.mp4 &
wait
ffmpeg -y -loglevel error -i $1.mp4 -ss 0 -i mix_nobgm.wav -map 0:v -map 1:a -c:v copy -af "$F" $A -shortest $1_nobgm.mp4
for n in $1 $1_remix $1_nobgm; do (ffmpeg -y -loglevel error -i $n.mp4 -c:v libx264 -preset fast -b:v 780k -maxrate 2400k -bufsize 4000k -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart drive/$n.mp4)& done; wait
for n in $1 $1_remix $1_nobgm; do echo "== $n"; ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames -show_entries format=duration,size -of compact $n.mp4; ffmpeg -hide_banner -nostats -i $n.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"; done
ffmpeg -hide_banner -nostats -i drive/$1.mp4 -an -vf blackdetect=d=0.05:pix_th=0.05,freezedetect=n=0.0005:d=1 -f null - 2>&1 | grep -E "black_start|freeze_" || true
ffmpeg -hide_banner -nostats -i $1.mp4 -vn -af silencedetect=n=-50dB:d=0.6 -f null - 2>&1 | grep silence_ || true
ls -l drive
