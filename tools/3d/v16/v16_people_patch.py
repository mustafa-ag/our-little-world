# v16 people: real animated figures instead of capsule NPCs, plus ambient pedestrians.
# Anchors touched (each asserted unique):
#  A1 "her=herG.scene;scene.add(her);"                      -> prefixed with window.HERG=herG;
#  A2 "function personMesh(n){const g=new THREE.Group(),col=n.colors||{};" -> tries personV16(n) first (capsules stay as fallback)
#  A3 "if(mixer)mixer.update(dt);"                           -> + pplTick(dt);
#  A4 "function spawnPeople(){for(const p of people){cityGroup.remove(p);p.userData.dom&&p.userData.dom.remove()}people=[];" -> + pplPeds();
#  A5 code block (v16_people/people_v16.js) inserted immediately before "// ---------- Story: people, quests, places"
import sys,os
s=open(sys.argv[1]).read()
def R(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
R("her=herG.scene;scene.add(her);","window.HERG=herG;her=herG.scene;scene.add(her);")
R("function personMesh(n){const g=new THREE.Group(),col=n.colors||{};","function personMesh(n){{const v=window.HERG&&personV16(n);if(v)return v}const g=new THREE.Group(),col=n.colors||{};")
R("if(mixer)mixer.update(dt);","if(mixer)mixer.update(dt);pplTick(dt);")
R("function spawnPeople(){for(const p of people){cityGroup.remove(p);p.userData.dom&&p.userData.dom.remove()}people=[];","function spawnPeople(){for(const p of people){cityGroup.remove(p);p.userData.dom&&p.userData.dom.remove()}people=[];pplPeds();")
code=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'v16_people','people_v16.js')).read()
a="// ---------- Story: people, quests, places"
assert s.count(a)==1
s=s.replace(a,code+"\n"+a)
open(sys.argv[2],'w').write(s);print('people ok')
