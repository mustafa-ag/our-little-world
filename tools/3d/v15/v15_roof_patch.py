# v15 roof builder patch.
# Anchors touched (each asserted unique):
#  1. " // buildings\n"            -> inserts " roofPrep(city);" line before it (rounded/chamfered tower corners, gulf only)
#  2. " // street props\n"         -> inserts " roofDetail(city);" line before it (parapets, plinths, canopies, crowns, roof kit)
#  3. "// ---------- Story: people, quests, places" -> roof_v15.js inserted immediately before it
# Needs: segDist, footAng, centroid, shapeOf, bboxOf, inRing, mat, tex, MATS, REGION_SETS, PLACES, LOC, night, mergeGeometries (all in v14).
import sys,os
src,dst=sys.argv[1],sys.argv[2]
s=open(src).read()
code=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'roof_v15.js')).read()
def rep(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
rep(" // buildings\n"," roofPrep(city);\n // buildings\n")
rep(" // street props\n"," roofDetail(city);\n // street props\n")
A="// ---------- Story: people, quests, places"
rep(A,code+"\n"+A)
open(dst,'w').write(s);print('roof patch ok')
