"""v18: Avaturn Moomoo as a companion on retargeted animations, the cutscene/pose core, combat, an optional
cartoon look, and the first real mission (Coffee Run: Bean Gang, the milk thief, Full Fat, latte cutscene, delivery, charades).
usage: python3 v18_patch.py <v17 index.html> <out index.html> <moomoo glb url>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
s = open(sys.argv[1]).read()
def R(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)
code = "\n".join(open(os.path.join(here, f + '_v18.js')).read() for f in ['core', 'moomoo', 'mission', 'combat', 'look', 'scenes', 'mall', 'anniv', 'flowers', 'trucks', 'heist'] + [m for m in os.environ.get('V18_EXTRA', '').split(',') if m] if os.path.exists(os.path.join(here, f + '_v18.js')))
R("import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';",
  "import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';\nimport * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';")
R("tex:'tex/',base:''};", "mm:'%s',tex:'tex/',base:''};" % sys.argv[3])
R("@media (pointer:coarse){#keys{display:none}",
  "#mhud{top:calc(max(12px,env(safe-area-inset-top)) + 128px);left:12px;display:none;width:min(250px,54vw);padding:8px 12px}"
  ".mr{display:flex;align-items:center;gap:8px;margin:3px 0}.ml{width:64px;font-size:13px;opacity:.85;white-space:nowrap}"
  ".mb{flex:1;height:10px;border-radius:6px;background:rgba(255,255,255,.18);overflow:hidden}.mb i{display:block;height:100%;width:0;border-radius:6px;transition:width .15s,background .3s}#mh2{background:#b07a4a}#mhb{background:#ff4f5e}"
  "#mlives{color:#ff4f93;letter-spacing:2px;font-size:17px}#atk{background:rgba(255,79,147,.55)}"
  "body.talking #mhud{opacity:.4}\n@media (pointer:coarse){#keys{display:none}")
R("'I am up on the steps of SO2. Come say hi. Press E (or tap Talk) when you are close.'",
  "'I am right here with you, and I will follow you everywhere.','Talk to me when you are ready for a mission (press E, or tap Talk).'")
# cutscenes: lock her input, or walk her to a point
R("if(dlg||document.body.classList.contains('panel')){ix=iy=0}",
  "if(dlg||SC.lock||document.body.classList.contains('panel')){ix=iy=0}{const a=scInput(yaw);if(a&&!dlg){ix=a[0];iy=a[1]}}")
# test hook: only when the page is opened with ?dbg (never the case inside the artifact viewer)
code += "\nif(location.search.includes('dbg'))window.__ev=c=>eval(c);"
R("<title>Our Little World 3D</title>", "<title>Our Little World 3D</title>\n<meta name=\"claude:search\" content=\"A third-person 3D adventure game set in stylised cities. The player walks, runs, jumps and drives with a companion, and plays missions with small fights, bosses and cutscenes, such as a coffee run and a mall shopping spree. Cartoon look with a frosted-glass HUD; an open-world life-sim.\">")
A = "// ---------- Story: people, quests, places"
R(A, code + "\n" + A)
open(sys.argv[2], 'w').write(s)
print('v18 ok', len(s))
