#!/bin/bash
# sheet.sh out.png w h img... : contact sheet through our own hidden Chrome (no image tools on this Mac)
O=$1; W=$2; H=$3; shift 3; T=$(mktemp -d); D="$(cd "$(dirname "$0")" && pwd)"
{ echo '<body style="margin:0;background:#777;display:flex;flex-wrap:wrap;gap:4px;font:12px sans-serif">'; for f in "$@"; do echo "<img src=\"file://$(cd "$(dirname "$f")"&&pwd)/$(basename "$f")\" style=\"height:${IH:-300}px\">"; done; } > $T/i.html
"$D/../../tools/agent_test/q.sh" game "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --user-data-dir=$T/p --no-first-run --allow-file-access-from-files --hide-scrollbars --window-size=$W,$H --screenshot="$O" file://$T/i.html >/dev/null 2>&1; rm -rf $T
