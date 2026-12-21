// look switching, heist stage 1 at night, anniversary stage 3 (Sir Haar): returns facts + pictures (see pics.py)
const S=s=>new Promise(r=>setTimeout(r,s*1000)),E=c=>__ev(c),R={};
const st=()=>JSON.parse(E(`JSON.stringify({vis:cityGroup.children.filter(c=>c.visible&&c!==FNP.root).length,kids:cityGroup.children.length,root:!!FNP.root,otb:!!OTB.root,blds:blds.length,lights:cityGroup.children.filter(c=>c.isLight).length,far:LODM.sets.map(s=>s.dists[s.dists.length-1]).filter(d=>d===150).length,fount:EDC.fGroup.children.filter(c=>c.visible).length,az:sunDir.toArray().map(v=>+v.toFixed(2)),geos:renderer.info.memory.geometries,tex:renderer.info.memory.textures,night,dbg:document.getElementById('dbg')?document.getElementById('dbg').textContent:''})`));
const snap=()=>E(`(composer.render(),renderer.domElement.toDataURL('image/jpeg',.85))`);
R.cartoon1=st();E('fnSet(false);lookSet(true)');await S(3);R.bright=st();R.p_bright=snap();E('fnSet(false);lookSet(false)');await S(2);R.real=st();
E('fnSet(true)');for(let i=0;i<40&&!E('!!OTB.root');i++)await S(.5);await S(3);R.cartoon2=st();
// heist
E(`MS.on=true;MS.id='jewel_heist';MS.phase='';MISSIONS.jewel_heist.startSneak()`);await S(2);for(let i=0;i<14&&E('!!dlg');i++){E(`if(dlg)dlgNext()`);await S(.4)}
await S(2);R.heist=JSON.parse(E(`JSON.stringify({on:MS.on,phase:MS.phase,night,path:HST.course.path,L:HST.course.L,look:HST.look.length,bins:HST.bins.length,blocked:HST.course.path.slice(1).flatMap((q,i)=>{const p=HST.course.path[i],o=[];for(let k=0;k<=20;k++){const x=p[0]+(q[0]-p[0])*k/20,z=p[1]+(q[1]-p[1])*k/20;if(!navOk(x,z))o.push([i,k,+x.toFixed(1),+z.toFixed(1),inBuilding(x,z,.3)])}return o}),ok:HST.course.path.slice(1).every((q,i)=>{const p=HST.course.path[i];for(let k=0;k<=20;k++)if(!navOk(p[0]+(q[0]-p[0])*k/20,p[1]+(q[1]-p[1])*k/20))return false;return true})})`));R.p_heist=snap();
E(`(()=>{const p=HST.course.path[1];her.position.set(p[0]+2,groundAt(p[0],p[1]),p[1]);yaw=1.57})()`);await S(1.5);R.p_heist2=snap();R.heist2=JSON.parse(E(`JSON.stringify({phase:MS.phase,susp:MS.susp})`));
E(`MS.phase='';mqStop&&mqStop(true)`);await S(1);
// anniversary stage 3
E(`her.position.set(CITY.spawn[0],0,CITY.spawn[1]);S.got.anv2=3;MS.on=true;MS.id='anniv';MS.phase='';a2Kit(null)`);for(let i=0;i<30&&!E('!!A2.kit');i++)await S(.5);
E(`MISSIONS.anniv.startEdin()`);await S(1);R.stops=JSON.parse(E(`JSON.stringify({n:MS.a2stops.length,stops:MS.a2stops.map(s=>[s.x,s.z,groundAt(s.x,s.z),navOk(s.x,s.z)]),arena:A2.arena})`));
E(`closeDlg&&closeDlg();MISSIONS.anniv.startHaar()`);await S(2);R.haar=JSON.parse(E(`JSON.stringify({boss:!!CB.boss,hp:CB.boss&&CB.boss.hp,phase:MS.phase,x:CB.boss&&CB.boss.x,z:CB.boss&&CB.boss.z,open:a2Openness(A2.arena.x!=null?A2.arena.x:A2.arena[0],A2.arena.z!=null?A2.arena.z:A2.arena[1])})`));
E(`(()=>{const A=A2.arena,x=A.x!=null?A.x:A[0],z=A.z!=null?A.z:A[1];her.position.set(x+3,groundAt(x+3,z),z)})()`);await S(1.5);R.p_haar=snap();R.end=st();return R;
