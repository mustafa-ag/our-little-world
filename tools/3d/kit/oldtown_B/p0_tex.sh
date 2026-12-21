#!/bin/bash
# Draws the tiles in our own hidden Chrome and saves them: tex/*.jpg + atlas.json
D="$(cd "$(dirname "$0")" && pwd)"; T=$(mktemp -d)
"$D/../../tools/agent_test/q.sh" game "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --user-data-dir="$T" --no-first-run --allow-file-access-from-files --virtual-time-budget=60000 --dump-dom "file://$D/p0_tex.html" > "$T/dom.html" 2>/dev/null
python3 - "$T/dom.html" "$D/tex/" <<'P'
import re,sys,base64,os
s=open(sys.argv[1]).read();n=0
for i,t in re.findall(r'<p id="(\w+)">([^<]*)</p>',s):
    if i=='json': open(sys.argv[2]+'atlas.json','w').write(t.replace('&amp;','&'));print('json');continue
    b=base64.b64decode(t.split(',')[1]);open(sys.argv[2]+i+'.jpg','wb').write(b);print(i,len(b)//1024,'KB')
P
rm -rf "$T"
