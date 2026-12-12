"""v20: the Cartoon look, place by place.
usage: python3 v20_patch.py <v19 index.html> <out index.html>
Build chain: v18 (git show f6f429542a4273ac9f185c0098d2387be82246bd:public/3d/index.html) -> v19_patch.py -> this.
Loads, in order: fn_core_v20.js (the shared per-place registry, fnPlace), house_v20.js (Mama's house), then every other
*_v20.js in this folder in name order. A new place = a new <place>_v20.js file here; nothing else in this script changes.
Models live in public/3d/models/<place>_fn.glb, built by tools/3d/kit/style_<place>_fn.py in Blender."""
import sys, os, glob
here = os.path.dirname(os.path.abspath(__file__))
s = open(sys.argv[1]).read()
def R(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)
R("ak:'", "amh:'models/mamahouse_fn.glb',ak:'")
first = ['fn_core_v20.js', 'house_v20.js']
rest = sorted(os.path.basename(p) for p in glob.glob(os.path.join(here, '*_v20.js')) if os.path.basename(p) not in first)
code = "\n".join(open(os.path.join(here, f)).read() for f in first + rest)
A = "// ---------- Story: people, quests, places"
R(A, code + "\n" + A)
open(sys.argv[2], 'w').write(s)
print('v20 ok', len(s), first + rest)
