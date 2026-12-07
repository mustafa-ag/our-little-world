# v15 uk builder: British & European old buildings.
# Anchors touched (each asserted unique):
#  A1 insert v15_uk/uk_v15.js immediately BEFORE "// ---------- Story: people, quests, places"
#  A2 "MATS={facades,shop,roof,nV:V.length," -> prefixed with oldFacades(facades); and nV:facades.length (new materials appended after all V variants)
#  A3 "const vi=b.v!=null?b.v:RS?" -> "let vi=..." ; A4 "[1,2,4,3,2][Math.floor(hv*5)];" -> + "vi=oldPick(b,bi,vi,h);"
#  A5 "sv=Math.floor(hv3*4)*.25" -> metric v for old-world kinds (100 offset flags a shopfront)
#  A6 "const allMats=[...facades,shop,roof];" -> prefixed with oldPost(city); (cornices/parapets)
#  A7 "damacNight(on);adNight(on);londonNight(on)" -> prefixed with oldNight(on);
#  A8 removes the old ukRoofs()+mansards() (replaced by the versions in uk_v15.js)
#  A9 deanPost isRoof: also matches objects tagged userData.ukRoof (dormers, lead flats)
import sys
s=open(sys.argv[1]).read()
code=open('/home/claude/olw3d/v15_uk/uk_v15.js').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
i=s.index("// pitched slate roofs and chimneys for London's rectangular buildings\nfunction ukRoofs(city)");j=s.index("// ---------- Crafted: Edinburgh Old Town")
assert s.count("function ukRoofs(city)")==1 and s.count("function mansards(city,done)")==1 and i<s.index("function mansards(city,done)")<j
s=s[:i]+s[j:]
a="// ---------- Story: people, quests, places";assert s.count(a)==1;s=s.replace(a,code+"\n"+a)
rep("MATS={facades,shop,roof,nV:V.length,","oldFacades(facades);MATS={facades,shop,roof,nV:facades.length,")
rep("const vi=b.v!=null?b.v:RS?","let vi=b.v!=null?b.v:RS?")
rep("[1,2,4,3,2][Math.floor(hv*5)];","[1,2,4,3,2][Math.floor(hv*5)];vi=oldPick(b,bi,vi,h);")
rep("sv=Math.floor(hv3*4)*.25","sv=OLDI>=0&&vi>=OLDI?(b._oshop?100:0):Math.floor(hv3*4)*.25")
rep("const allMats=[...facades,shop,roof];","oldPost(city);const allMats=[...facades,shop,roof];")
a="damacNight(on);adNight(on);londonNight(on)";assert s.count(a)==1;s=s.replace(a,"oldNight(on);"+a)
rep("const isRoof=o=>(o.isMesh||o.isInstancedMesh)&&o.material","const isRoof=o=>o.userData.ukRoof||(o.isMesh||o.isInstancedMesh)&&o.material")
open(sys.argv[2],'w').write(s);print('uk patch ok')
