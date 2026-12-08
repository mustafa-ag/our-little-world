#!/usr/bin/env python3
"""v16 places builder: fixes in the hand-crafted places.
usage: python3 v16_places_patch.py <in index.html> <out index.html>

Anchors touched (each asserted unique):
 A1  '// ---------- Story: people, quests, places'      -> places_v16.js inserted immediately before it (anchor kept)
 A2  'roofPrep(city);'                                  -> + 'placesPreV16(city);'   (before buildings are built: Dean stone mix, Frankfurt nave removed from generic buildings)
 A3  'if(DNC)deanPost(city);if(HWC)hwPost(city);'       -> + 'placesV16(city);'      (after all crafted places + roofs)
 A4  'deanNight(on);fraNight(on);oadNight(on)}'         -> + 'placesNight(on);' inside setNight
 A5  'skyFrame(P,dt);'                                  -> 'placesFrame(dt);skyFrame(P,dt);'  (planar reflection pass, water tone, animation clock)
 A6  deanPost body: ' const all=city.buildings;...o.material.roughness=.85}}' -> ' deanRoofs(city)}'  (gabled/crow-stepped Dean roofs instead of overlapping hips)
 A7  Dean dormer loop 'if(L<5)continue;const tx=...if(inRing(mx+nx*.8,mz+nz*.8,r))' -> only on walls parallel to the long axis
 A8  edi rock 'const mesh=new THREE.Mesh(g,rm);mesh.castShadow=mesh.receiveShadow=true;cityGroup.add(mesh);' -> + 'EDC.rockMesh=mesh;'
 A9  edi fountain 'f.position.set(fx,0,fz);f.traverse(...);cityGroup.add(f);' -> + 'EDC.fGroup=f;'
 A10 london bridge rail material -> balustradeMat()
 A11 fra Steg 'F.steg=[(a0[0]+a1[0])/2,(a0[1]+a1[1])/2]}' -> + F.stegL={a0,a1,ux,uz,nx,nz,L}
 A12/A13 amman: ammanSlopeHouses(...) -> pvAmmanTerraces(...) (citadel slopes and theatre hill)
 A14 amman citadel candidate filter 'if(d<10||d>40||((i*3+j*5)%2))continue;' -> 'if(d<9||d>42)continue;' (denser; spacing enforced in pvAmmanTerraces)
"""
import sys, os
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
code = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v16_places', 'places_v16.js')).read()

def R(a, b):
    global s
    assert s.count(a) == 1, ('anchor not unique/missing', a[:80], s.count(a))
    s = s.replace(a, b)

STORY = '// ---------- Story: people, quests, places'
R(STORY, code + '\n' + STORY)
R('roofPrep(city);', 'roofPrep(city);placesPreV16(city);')
R('if(DNC)deanPost(city);if(HWC)hwPost(city);', 'if(DNC)deanPost(city);if(HWC)hwPost(city);placesV16(city);')
R('deanNight(on);fraNight(on);oadNight(on)}', 'deanNight(on);fraNight(on);oadNight(on);placesNight(on)}')
R('skyFrame(P,dt);', 'placesFrame(dt);skyFrame(P,dt);')
# A6: deanPost -> deanRoofs
i = s.index(' const all=city.buildings;city.buildings=all.filter(b=>!DNC.red.has(b));ukRoofs(city);')
j = s.index("o.material.color.set(0x8a4632);o.material.roughness=.85}}", i) + len("o.material.color.set(0x8a4632);o.material.roughness=.85}}")
assert j - i < 800
s = s[:i] + ' deanRoofs(city)}' + s[j:]
R('if(L<5)continue;const tx=(q[0]-a[0])/L,tz=(q[1]-a[1])/L;let nx=-tz,nz=tx;const mx=(a[0]+q[0])/2,mz=(a[1]+q[1])/2;if(inRing(mx+nx*.8,mz+nz*.8,r))',
  'if(L<5)continue;const tx=(q[0]-a[0])/L,tz=(q[1]-a[1])/L;{const ob=deanOBB(r),lu=ob.W>=ob.D?[ob.c,ob.s]:[-ob.s,ob.c];if(Math.abs(tx*lu[0]+tz*lu[1])<.8)continue}let nx=-tz,nz=tx;const mx=(a[0]+q[0])/2,mz=(a[1]+q[1])/2;if(inRing(mx+nx*.8,mz+nz*.8,r))')
R('const mesh=new THREE.Mesh(g,rm);mesh.castShadow=mesh.receiveShadow=true;cityGroup.add(mesh);',
  'const mesh=new THREE.Mesh(g,rm);mesh.castShadow=mesh.receiveShadow=true;cityGroup.add(mesh);EDC.rockMesh=mesh;')
R('f.position.set(fx,0,fz);f.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true}});cityGroup.add(f);',
  'f.position.set(fx,0,fz);f.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true}});cityGroup.add(f);EDC.fGroup=f;')
R('const rail=[],lamps=[];const rm=new THREE.MeshStandardMaterial({color:0x2f5a44,roughness:.5,metalness:.3});',
  'const rail=[],lamps=[];const rm=balustradeMat();')
R('F.steg=[(a0[0]+a1[0])/2,(a0[1]+a1[1])/2]}', 'F.steg=[(a0[0]+a1[0])/2,(a0[1]+a1[1])/2];F.stegL={a0,a1,ux,uz,nx,nz,L}}')
R('ammanSlopeHouses(cands,ammanCit)}', 'pvAmmanTerraces(cands,ammanCit)}')
R('ammanSlopeHouses(cands,(x,z)=>ammanTh(x,z,true))}', 'pvAmmanTerraces(cands,(x,z)=>ammanTh(x,z,true))}')
R('if(d<10||d>40||((i*3+j*5)%2))continue;', 'if(d<9||d>42)continue;')
open(dst, 'w').write(s)
print('v16 places ok')
