#!/bin/bash
# concat chapters + subscribe overlays (start, c04 start, c07 spoken "channel" ~60.5s, end) -> final mp4
set -e
cd "$(dirname "$0")"
mkdir -p final
: > final/list.txt; off=0; declare -A ST
for i in $(seq -w 1 12); do c=c$i; ST[$c]=$off; echo "file '$PWD/chapters/$c.mp4'" >> final/list.txt
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 chapters/$c.mp4); off=$(python3 -c "print($off+$d)"); done
T1=3; T2=$(python3 -c "print(${ST[c04]}+2.5)"); T3=$(python3 -c "print(${ST[c07]}+60.3)"); T4=$(python3 -c "print($off-6)")
echo "total $off subs $T1 $T2 $T3 $T4"
SUB=../../overlays/subscribe.mov
ffmpeg -v error -y -f concat -safe 0 -i final/list.txt -i $SUB -i $SUB -i $SUB -i $SUB -filter_complex "
[1:v]setpts=PTS-STARTPTS+$T1/TB[s1];[2:v]setpts=PTS-STARTPTS+$T2/TB[s2];[3:v]setpts=PTS-STARTPTS+$T3/TB[s3];[4:v]setpts=PTS-STARTPTS+$T4/TB[s4];
[0:v][s1]overlay=eof_action=pass[a];[a][s2]overlay=eof_action=pass[b];[b][s3]overlay=eof_action=pass[c];[c][s4]overlay=eof_action=pass,format=yuv420p[v];
[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[au]" -map "[v]" -map "[au]" \
 -c:v libx264 -profile:v high -preset veryfast -b:v 6500k -maxrate 8000k -bufsize 13000k -r 30 -c:a aac -b:a 192k -movflags +faststart final/Nokundi-Gwadar-Full.mp4
ffprobe -v error -show_entries format=duration,bit_rate -of csv=p=0 final/Nokundi-Gwadar-Full.mp4
