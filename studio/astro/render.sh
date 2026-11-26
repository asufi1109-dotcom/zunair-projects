#!/bin/bash
# usage: render.sh c01 c02 ...   (skips chapters that already have chapters/cXX.mp4; delete a file to re-render just that chapter)
cd /workspace/projects/ef183650-e56e-4a03-b707-47a1dd883163/studio/nokundi/full/rem
for c in "$@"; do
  out=../chapters/$c.mp4
  [ -s $out ] && { echo "$c skip"; continue; }
  s=$(date +%s)
  npx remotion render /tmp/nkf Chapter /tmp/$c.mp4 --props=../props/$c.json --concurrency=2 --crf=17 --offthreadvideo-cache-size-in-bytes=400000000 --offthreadvideo-threads=1 --log=error --audio-codec=aac --audio-bitrate=192k && mv /tmp/$c.mp4 $out && echo "$c done $(( $(date +%s)-s ))s" || echo "$c FAIL"
done
