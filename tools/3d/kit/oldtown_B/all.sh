#!/bin/bash
# all.sh [parts...] : rebuild parts (default all) and the GLB
cd "$(dirname "$0")"; P=${@:-"p1 p2 p3 p4 p5"}; PY=$(cat pybin)
for p in $P; do f=$(ls $p*.py); if [ $p = p1 ]; then ../../tools/agent_test/bl.sh - "$PWD/$f" 2>&1 | grep -E "Error|area|p1|line"; elif [ $p != p9 ]; then "$PY" $f || exit 1; fi; done
../../tools/agent_test/bl.sh - "$PWD/p9_build.py" $BL 2>&1 | grep -vE "Draco|^$|Fra:|Blender" | tail -15
