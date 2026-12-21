return JSON.parse(__ev(`(()=>{const r=v=>Math.round(v*100)/100;const o={};
o.blds=blds.length;let s=0;for(const b of blds){const q=b.bb;s=(s+q[0]*3.1+q[1]*7.7+q[2]*1.3+q[3]*5.9+b.h*11)%1e6}o.bldsum=r(s);
o.bldh={};for(const b of blds){const w=r(b.bb[2]-b.bb[0]);const k=b.h+'|'+(w<4?w:'big');o.bldh[k]=(o.bldh[k]||0)+1}
o.small=blds.filter(b=>b.bb[2]-b.bb[0]<4).map(b=>[r((b.bb[0]+b.bb[2])/2),r((b.bb[1]+b.bb[3])/2),r(b.bb[2]-b.bb[0]),b.h]);
o.spawn=CITY.spawn;o.f=EDC.fountain;o.gate=EDC.gate;o.mile=EDC.mile;o.her=her.position.toArray().map(r);o.yaw=[ps.face,yaw,pitch,camDist];
o.people=people.map(p=>[p.userData.npc&&p.userData.npc.id,r(p.position.x),r(p.position.y),r(p.position.z)]);
o.car=[r(car.position.x),r(car.position.z)];
o.markers=(typeof markers!=='undefined'?markers:[]).map(m=>[r(m.position.x),r(m.position.y),r(m.position.z)]);
try{const c=hstCourse();o.heist={L:r(c.L),path:c.path.map(p=>p.map(r))}}catch(e){o.heist=String(e)}
const g=[];for(let i=0;i<400;i++){const x=-370+(i%20)*39,z=-370+Math.floor(i/20)*39;g.push(groundAt(x,z)+(walkable(x,z)?100:0)+(inBuilding(x,z,.5)?1000:0))}o.groundsum=r(g.reduce((a,b)=>a+b,0));
o.near=camera.near;o.far=camera.far;o.fog=scene.fog.density;o.hemi=hemiL.intensity;
o.kids=cityGroup.children.filter(c=>c.visible).map(c=>{let t=0,n=0;c.traverse(m=>{if(m.isMesh&&m.visible){n++;const G=m.geometry;t+=(G.index?G.index.count:G.attributes.position.count)/3*(m.isInstancedMesh?m.count:1)}});return [c.name||c.type,(c.material&&c.material.name)||'',c.isInstancedMesh?c.count:0,n,Math.round(t)]}).filter(k=>k[4]>1500).sort((a,b)=>b[4]-a[4]).slice(0,60);
return JSON.stringify(o)})()`));
