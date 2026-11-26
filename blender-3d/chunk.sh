#!/bin/bash
# render remaining frames for at most ~1080s (background job cap is 1200s), finish any complete scene
cd /workspace/projects/0592bfac-e646-47e8-af07-49c8ff51afd7/cyc
B=/workspace/blender-root/run-blender.sh; END=$(( $(date +%s) + 1080 ))
find out -name 'f_*.png' -size -1k -delete
for n in diff steer turbo; do
  mkdir -p out/$n
  if [ $(ls out/$n/f_*.png 2>/dev/null | wc -l) -lt 150 ]; then
    left=$(( END - $(date +%s) )); [ $left -lt 60 ] && break
    timeout $left $B -b --python $n.py --python-expr "import bpy; s=bpy.context.scene; s.frame_step=2; s.render.use_overwrite=False; s.render.use_placeholder=True; s.render.filepath='$PWD/out/$n/f_'" -a >> out/$n.log 2>&1
    find out -name 'f_*.png' -size -1k -delete
  fi
  c=$(ls out/$n/f_*.png 2>/dev/null | wc -l)
  if [ $c -ge 150 ] && [ ! -f out/$n.mp4 ]; then python3 finish.py $n; fi
done
for n in diff steer turbo; do echo $n $(ls out/$n/f_*.png 2>/dev/null | wc -l); done; ls out/*.mp4 2>/dev/null
