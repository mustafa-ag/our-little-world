#!/bin/bash
# run.sh out "parts" [test args]: (re)build parts ("-" = none), page, test, sheet; log in cache/run_<out>.txt
cd "$(dirname "$0")"; O=$1; P=$2; shift 2; rm -f ../preview/oldtown_B/$O/sheet.png
{ [ "$P" = tex ] && { ./p0_tex.sh; P=p1; }; [ "$P" != - ] && ./all.sh $P 2>&1 | grep -E "Error|total|MB|KB|line" | cut -c1-500; ./bt.sh $O "$@"; } > cache/run_$O.txt 2>&1
