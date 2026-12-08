# v16 ground builder patch.  usage: python3 v16_ground_patch.py in.html out.html
# Anchors touched (each asserted unique):
#  A1 "tree:treeV15()};streetMatsV15();"            -> appends groundMatsV16();
#  A2 " parkedCarsV16(city);streetV15(city,palms,lamps);" -> appends groundV16(city);
#  A3 "// ---------- Story: people, quests, places"   -> ground_v16.js inserted immediately before it
import sys,os
s=open(sys.argv[1]).read()
code=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'v16_ground','ground_v16.js')).read()
def R(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
R("tree:treeV15()};streetMatsV15();","tree:treeV15()};streetMatsV15();groundMatsV16();")
R(" parkedCarsV16(city);streetV15(city,palms,lamps);"," parkedCarsV16(city);streetV15(city,palms,lamps);groundV16(city);")
A="// ---------- Story: people, quests, places"
R(A,code+"\n"+A)
open(sys.argv[2],'w').write(s);print('ground ok')
