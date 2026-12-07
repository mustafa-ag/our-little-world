# v15 sky/light/water patch.
# Anchors touched:
#  1. "// ---------- Story: people, quests, places" : sky_v15.js inserted immediately BEFORE it (anchor kept).
#  3. AS sky:'sky.json' -> sky:'sky_tiny.json' (a 16x8 HDR, ~700 B; the procedural sky replaces the 6 MB HDRI right after setup). sky_tiny.json must be published next to index.html.
#  2. frame loop: "sun.position.set(P.x+sunDir.x*300,sunDir.y*300,P.z+sunDir.z*300);sun.target.position.set(P.x,0,P.z);" -> "skyFrame(P,dt);"
# Everything else is hooked from inside the block: wraps buildCity and setNight, overrides THREE fog chunks,
# replaces the last composer pass's grade shader, extends water.material.onBeforeCompile.
import sys
s=open(sys.argv[1]).read()
code=open('/home/claude/olw3d/v15_sky/sky_v15.js').read()
a="// ---------- Story: people, quests, places"
assert s.count(a)==1
s=s.replace(a,code+"\n"+a)
a="sun.position.set(P.x+sunDir.x*300,sunDir.y*300,P.z+sunDir.z*300);sun.target.position.set(P.x,0,P.z);"
assert s.count(a)==1
s=s.replace(a,"skyFrame(P,dt);")
a="sky:'sky.json'"
assert s.count(a)==1
s=s.replace(a,"sky:'sky_tiny.json'")
open(sys.argv[2],'w').write(s);print('sky patch ok')
