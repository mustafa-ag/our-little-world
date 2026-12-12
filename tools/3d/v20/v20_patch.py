"""v20: the Cartoon look, place by place. Mama's house first (house_v20.js + models/mamahouse_fn.glb).
usage: python3 v20_patch.py <v19 index.html> <out index.html> [mama house glb url]
Build chain: v18 (f6f42954) -> v19_patch.py -> this. Models: tools/3d/kit/style_mamahouse_fn.py (Blender, EXPORT=<path>)."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
s = open(sys.argv[1]).read()
def R(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)
url = sys.argv[3] if len(sys.argv) > 3 else 'models/mamahouse_fn.glb'
R("ak:'", "amh:'%s',ak:'" % url)
code = open(os.path.join(here, 'house_v20.js')).read()
A = "// ---------- Story: people, quests, places"
R(A, code + "\n" + A)
open(sys.argv[2], 'w').write(s)
print('v20 ok', len(s))
