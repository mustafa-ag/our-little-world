#!/bin/bash
# commit.sh "message": copies the kit and plan into the branch, commits and pushes claude/v22-kite-b only
P=~/Pictures/InkDefenders3D/our-little-world-3d; cd $P/wt/kite || exit 1; [ "$(git branch --show-current)" = claude/v22-kite-b ] || exit 1
mkdir -p tools/3d/kit/kite_B/plan; cp ../../kit/kite_B/*.py ../../kit/kite_B/*.sh ../../kit/kite_B/*.js* tools/3d/kit/kite_B/ 2>/dev/null; cp ../../assets_plan/kite/* tools/3d/kit/kite_B/plan/
git add tools/3d/kit/kite_B tools/3d/v20/kiteb_v20.js public/3d/index.html public/3d/models/kite_B.glb; git commit -qm "$1

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q -u origin claude/v22-kite-b; git log --oneline | head -1
