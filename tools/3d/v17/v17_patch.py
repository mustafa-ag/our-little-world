import sys
s=open(sys.argv[1]).read()
def R(a,b):
    global s
    assert s.count(a)==1,a[:80]
    s=s.replace(a,b)
core=open('/home/claude/olw3d/kit_core.js').read(); game=open('/home/claude/olw3d/kit_game.js').read()
R("tex:'tex/',base:''};","kitc:'/_blob/KITC_ID',kitp:'/_blob/KITP_ID',kith:'/_blob/KITH_ID',tex:'tex/',base:''};")
R("L(gl,AS.amman,'amman'),\n","L(gl,AS.amman,'amman'),L(gl,AS.kitc,'kitc'),L(gl,AS.kitp,'kitp'),L(gl,AS.kith,'kith'),\n")
R("]).then(([hdr,herG,propsG,carG,so2G,dtG,damG,babaG,lonG,oadG,fraG,deanG,amG])=>{","]).then(([hdr,herG,propsG,carG,so2G,dtG,damG,babaG,lonG,oadG,fraG,deanG,amG,kcG,kpG,khG])=>{kitLoad(kcG);kitLoad(kpG);pkLoad(khG);")
A="// ---------- Story: people, quests, places"
R(A,core+"\n"+game+"\n"+A)
open(sys.argv[2],'w').write(s);print('v17 ok',len(s))
