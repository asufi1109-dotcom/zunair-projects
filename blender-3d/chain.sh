#!/bin/bash
cd /workspace/projects/0592bfac-e646-47e8-af07-49c8ff51afd7/cyc
B=/workspace/blender-root/run-blender.sh
while [ $(ls out/diff/f_*.png 2>/dev/null | wc -l) -lt 150 ] || ! grep -q "Blender quit" out/diff.log; do sleep 20; done
python3 finish.py diff
for n in steer turbo; do mkdir -p out/$n; $B -b --python $n.py --python-expr "import bpy; s=bpy.context.scene; s.frame_step=2; s.render.filepath='$PWD/out/$n/f_'" -a > out/$n.log 2>&1; python3 finish.py $n; done
ls -la out/*.mp4
