#!/bin/bash
# go.sh p2_kiosks.py ...   runs parts on the newest kite blend (each saves the next one), then `x` = export, `b` = build the game file
P=~/Pictures/InkDefenders3D/our-little-world-3d; cd $P
for s in "$@"; do F=$(ls blend/kite_v*.blend | tail -1)
 case $s in x) tools/agent_test/bl.sh $F kit/kite_B/p9_export.py 2>&1 | grep -E "EXPORT|Error|error|line";; b) (cd wt/kite && python3 tools/3d/v20/v20_patch.py ../../kit/build/v19.html public/3d/index.html);;
 *) tools/agent_test/bl.sh $F kit/kite_B/$s 2>&1 | grep -vE "^Blender|^$|Draco|INFO";; esac; done
