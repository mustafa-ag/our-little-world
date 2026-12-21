#!/bin/bash
# shots.sh outdir shots.json|dirs [gametest args]: game pictures with this place's LOD refreshed for every camera (composer.render does it)
P=~/Pictures/InkDefenders3D/our-little-world-3d; cd $P; O=kit/preview/kite_B/$1; mkdir -p $O; T=$(mktemp -d); J=$2; shift 2
cat > $T/s.js <<J2
const S=$(cat $J);const o={};await __ev('window.__noRAF=1');for(const s of S)o[s.name]=await __ev('(()=>{const f0=camera.fov,p0=camera.position.clone(),q0=camera.quaternion.clone();if(her&&'+(s.nohim?1:0)+')0;camera.position.set('+s.p+');camera.lookAt(new THREE.Vector3('+s.t+'));camera.fov='+(s.fov||55)+';camera.updateProjectionMatrix();camera.updateMatrixWorld();'+(s.wave!=null?'A2.wave.front='+s.wave+';KIB.root&&kibTick();':'')+'const I=renderer.info;I.autoReset=false;const sm=renderer.shadowMap.autoUpdate;composer.render();renderer.shadowMap.autoUpdate=false;I.reset();composer.render();const n=[I.render.triangles,I.render.calls];I.autoReset=true;renderer.shadowMap.autoUpdate=sm;const d=renderer.domElement.toDataURL("image/jpeg",.88);camera.fov=f0;camera.position.copy(p0);camera.quaternion.copy(q0);camera.updateProjectionMatrix();camera.updateMatrixWorld();return [d,n]})()');return o
J2
tools/agent_test/q.sh game node tools/agent_test/gametest.mjs --root wt/kite/public --place kite_beach_in --fast --out $O --timeout 200 --evalfile $T/s.js "$@" 2>$T/err > $T/r.json
python3 - $T/r.json $O <<'Y'
import json,sys,base64
t=open(sys.argv[1]).read()
try: r=json.loads(t)
except Exception: print('FAIL',t[:300],open(sys.argv[1].replace('r.json','err')).read()[-500:]); sys.exit(1)
e=r.pop('evalfile',{}) or {}
for k,(d,n) in e.items(): open(f'{sys.argv[2]}/{k}.jpg','wb').write(base64.b64decode(d.split(',')[1])); print(k,'tris/calls',n)
print({k:r.get(k) for k in ('loaded','spawn','eval','dbg','pageErrors','error')})
Y
python3 kit/kite_B/sheet.py $O
