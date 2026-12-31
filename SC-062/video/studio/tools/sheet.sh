#!/bin/bash
# 静止画を一覧にする: sheet.sh <out.jpg> <列数> files...
o=$1;c=$2;shift 2;n=$#;r=$(((n+c-1)/c));i=();for f in "$@";do i+=(-i "$f");done
l="";k="";for((j=0;j<n;j++));do l+="[$j]scale=432:768[a$j];";k+="[a$j]";done
p="";for((j=0;j<n;j++));do p+="${p:+|}$((j%c*432))_$((j/c*768))";done
ffmpeg -y -loglevel error "${i[@]}" -filter_complex "$l${k}xstack=inputs=$n:layout=$p:fill=black" -frames:v 1 "$o"
