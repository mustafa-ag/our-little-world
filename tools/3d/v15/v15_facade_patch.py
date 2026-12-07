# v15 facade builder patch.
# Anchors touched:
#  1. " const facades=V.map(v=>facade(v,plaster)),shop=shopfront();"  -> uses facade15/shopfront15
#  2. "// ---------- Story: people, quests, places" -> facade_v15.js inserted immediately before it
import sys
s=open(sys.argv[1]).read()
code=open('/home/claude/olw3d/v15_facade/facade_v15.js').read()
a=" const facades=V.map(v=>facade(v,plaster)),shop=shopfront();"
assert s.count(a)==1,a
s=s.replace(a," const facades=V.map(v=>facade15(v,plaster)),shop=shopfront15();")
a="// ---------- Story: people, quests, places"
assert s.count(a)==1,a
s=s.replace(a,code+"\n"+a)
open(sys.argv[2],'w').write(s)
