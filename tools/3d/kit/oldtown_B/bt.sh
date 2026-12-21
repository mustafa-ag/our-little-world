#!/bin/bash
# bt.sh out [gametest args]: build the page, run the test, make a contact sheet
R=~/Pictures/InkDefenders3D/our-little-world-3d; cd $R/wt/oldtown && python3 tools/3d/v20/v20_patch.py ../../kit/build/v19.html public/3d/index.html | tail -1 | cut -c1-20
O=$1; cd $R/kit/oldtown_B; ./gt.sh "$@"; cd $R/kit/preview/oldtown_B/$O; python3 -c "
import json;r=json.load(open('r.json'));print(r.get('loaded'),repr(r.get('dbg')),r['pageErrors'],r.get('spawn'),r.get('error'));print(str(r.get('evalfile'))[:1500])"
rm -f sheet.png; IH=${IH:-780} $R/kit/oldtown_B/sheet.sh "$PWD/sheet.png" ${W:-1580} ${H:-1570} spawn.jpg $(ls *.jpg | grep -v spawn)
