#!/bin/bash
# gt.sh <outname> [gametest args...]  : one game test of wt/oldtown, output JSON next to the pictures
R=~/Pictures/InkDefenders3D/our-little-world-3d; O=$R/kit/preview/oldtown_B/$1; mkdir -p "$O"; shift; cd $R
tools/agent_test/q.sh game node kit/oldtown_B/gametest.mjs --root wt/oldtown/public --place edinburgh_oldtown --fast --timeout 280 --out "$O" "$@" > "$O/r.json" 2> "$O/log.txt"
