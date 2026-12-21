#!/bin/bash
# wait.sh out : wait (max 9 min) for a finished contact sheet
f=~/Pictures/InkDefenders3D/our-little-world-3d/kit/preview/oldtown_B/$1/sheet.png; for i in $(seq 108); do [ -s $f ] && sleep 1 && exit 0; sleep 5; done; echo timeout
