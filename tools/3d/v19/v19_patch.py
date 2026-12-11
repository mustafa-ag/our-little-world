"""v19: the long anniversary, and a third look (Menu → Look: Fortnite, beta) (Kite Beach, Mama's house and Tiger, Edinburgh and Sir Haar, then the rocket ride and fireworks).
usage: python3 v19_patch.py <v18 index.html> <out index.html> [anniv kit glb url]
Models come from tools/3d/kit/build_anniv.py (Blender) -> public/3d/models/anniv_kit.glb."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
s = open(sys.argv[1]).read()
def R(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)
url = sys.argv[3] if len(sys.argv) > 3 else 'models/anniv_kit.glb'
R("tex:'tex/',base:''};", "ak:'%s',akb:'%s',tex:'tex/',base:''};" % (url, sys.argv[4] if len(sys.argv) > 4 else 'models/kitebeach_fn.glb'))
R("'Fireworks over the lake · Downtown Dubai'", "'Our places, Tiger, a boss and fireworks · about 25 min'")
R("head(wrap,'Look');btn(wrap,LOOK.on?'Look: Cartoon':'Look: Realistic',LOOK.on?'Tap for the realistic look':'Tap for the cartoon look',true,()=>{lookSet(!LOOK.on);openMenu()});box.prepend(wrap)}",
  "head(wrap,'Look');lookMenu(wrap);box.prepend(wrap)}")
code = open(os.path.join(here, 'anniv2_v19.js')).read() + "\n" + open(os.path.join(here, 'lookfn_v19.js')).read()
A = "// ---------- Story: people, quests, places"
R(A, code + "\n" + A)
open(sys.argv[2], 'w').write(s)
print('v19 ok', len(s))
