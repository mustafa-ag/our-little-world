const ev=window.__ev;
return ev(`(()=>{const c=CITY,o={};const lo=n=>{const r=DAM_SET.scene.getObjectByName(n);return nbPlaces(r).map(m=>{const e=m.elements;return[+e[12].toFixed(3),+e[14].toFixed(3),+Math.atan2(e[8],e[10]).toFixed(4),+Math.hypot(e[0],e[2]).toFixed(3)]})};
for(const k of['th_a','th_b','th_c','umbrella','bush'])o[k]=lo(k);
o.spawn=c.spawn;o.C=DMC.c;o.R=DMC.R;o.mama=DMC.mama;o.mamaSpot=DMC.mamaSpot;o.rad=[];for(let i=0;i<360;i++)o.rad.push(+DMC.rad(i/360*Math.PI*2).toFixed(3));
o.roads=c.roads;o.water=c.water;o.lines=c.roadLines;o.half=c.half;o.pois=c.pois;o.foot=c.footLines;o.land=c.land;
o.blds=blds.map(b=>({r:b.r.map(p=>[+p[0].toFixed(2),+p[1].toFixed(2)]),h:b.h}));
o.kids=[];for(const k of cityGroup.children){const r={t:k.userData.nbT,n:k.name,ty:k.type,v:k.visible,im:k.isInstancedMesh?1:0,m:(k.material&&(Array.isArray(k.material)?k.material.map(x=>x.name).join():k.material.name))||''};
 if(k.isInstancedMesh){const l=nbOldList(k);r.c=l.n;r.M=[];const g=nbOG(k);g.computeBoundingBox();r.bb=[g.boundingBox.min.toArray().map(x=>+x.toFixed(2)),g.boundingBox.max.toArray().map(x=>+x.toFixed(2))];for(let i=0;i<l.n;i++){const e=l.M;r.M.push([+e[i*16+12].toFixed(2),+e[i*16+13].toFixed(2),+e[i*16+14].toFixed(2),+Math.atan2(e[i*16+8],e[i*16+10]).toFixed(3),+Math.hypot(e[i*16],e[i*16+1],e[i*16+2]).toFixed(3)])}}
 else{r.p=k.position.toArray().map(x=>+x.toFixed(2))}o.kids.push(r)}
 o.parkedCars=typeof CARV!=='undefined'?Object.keys(CARV):0;
 o.hearts=hearts.map(h=>h.position.toArray());o.car=car.position.toArray();o.people=people.map(p=>[p.userData.npc&&p.userData.npc.id,...p.position.toArray(),p.rotation.y]);
return o})()`)
