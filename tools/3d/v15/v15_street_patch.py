# v15 street-level patch. Anchors touched (each must occur exactly once):
#  1. "palm:palmParts(),tree:treeParts()};"   -> palm:palmV15(),tree:treeV15()};streetMatsV15();   (inside setupOnce, MATS literal)
#  2. " parkedCars(city);\n"                   -> also calls streetV15(city,palms,lamps) (end of buildCity, after crafted placement)
#  3. "// ---------- Story: people, quests, places" -> street_v15.js inserted immediately before it
import sys,os
src,dst=sys.argv[1],sys.argv[2];s=open(src).read()
code=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'v15_street','street_v15.js')).read()
def rep(a,b):
  global s;assert s.count(a)==1,a;s=s.replace(a,b)
rep("palm:palmParts(),tree:treeParts()};","palm:palmV15(),tree:treeV15()};streetMatsV15();")
rep(" parkedCars(city);\n"," parkedCars(city);streetV15(city,palms,lamps);\n")
A="// ---------- Story: people, quests, places"
rep(A,code+"\n"+A)
open(dst,'w').write(s);print('street patch ok')
