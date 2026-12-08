import sys
s=open(sys.argv[1]).read()
def R(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
# Dean river / Heriot-Watt loch: a glossy surface caught pale blotches; slightly rougher water reads dark with soft reflections
R("water.material.envMapIntensity=.12;water.material.roughness=.06}","water.material.envMapIntensity=.12;water.material.roughness=.5}")
# weir stone read as a black bar: lighter, wetter stone
R("new THREE.BoxGeometry(L,.4,1.4),'#5f5950'","new THREE.BoxGeometry(L,.4,1.4),'#9a9182'")
R("new THREE.BoxGeometry(L,.12,.3),'#6f685d'","new THREE.BoxGeometry(L,.12,.3),'#aaa192'")
# lawn tufts read as weeds: smaller, sparser
R("GRD.tuftGeo=mkTuft(.55,.36,3);","GRD.tuftGeo=mkTuft(.34,.19,3);")
R("seed:3,h:'.36',","seed:3,h:'.19',")
R("const sp=phone?.95:.7,","const sp=phone?1.25:.95,")
open(sys.argv[2],'w').write(s);print('v16 fix ok')
