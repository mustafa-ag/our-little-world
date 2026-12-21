#!/bin/bash
# commit.sh "message": mirror the build scripts and notes into the branch, commit, push (own branch only)
R=~/Pictures/InkDefenders3D/our-little-world-3d; cd $R/wt/oldtown; [ "$(git branch --show-current)" = claude/v21-oldtown-b ] || exit 1
D=tools/3d/kit/oldtown_B; mkdir -p $D/tex; cp $R/kit/oldtown_B/*.{py,sh,js,html,json,mjs} $D/; cp $R/kit/oldtown_B/tex/* $D/tex/; cp $R/assets_plan/oldtown/* $D/
git add $D tools/3d/v20/edinburghb_v20.js public/3d/index.html public/3d/models/oldtown_B.glb
git commit -qm "$1

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin claude/v21-oldtown-b 2>&1 | tail -2; git log --oneline -1; git status --short | head
