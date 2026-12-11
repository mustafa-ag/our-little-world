// ---------- v18 trucks: Hudayriyat Island and the mission "Food Trucks" ----------
// Three trucks on an open court by the water. 0 walk over · 1 the burger truck flings the order out of the hatch: catch
// eight, don't catch the onions (Moomoo stacks the tower) · 2 Saddle's handbrake goes: run beside the hatch, jumping the
// cones, while the barista pours · 3 the seagulls dive for the tower: bonk them with the spatula before they tug the
// food off · 4 boss, Sheikh Seagull: egg bombs, a swoop, then a dive at the tower (whack him out of the dive, hit him
// while he is dizzy) · 5 cross the cycle track, Frogger-style, to the bench by the water · 6 cutscene: the picnic.
// Everything is laid out at runtime on open ground (tkPlan); nothing here is a fixed map coordinate.
const TK_LOC='abudhabi_hudayriyat';
const TK={live:0,plan:null,trucks:[],fx:null,stack:null,stackN:0,cups:0,luq:0,free:0,items:[],cones:[],gulls:[],bombs:[],bikes:[],spat:null,kit:null,boss:null,bench:null};
const TK_TRUCKS=[['burger',0xff6f61,0xffc23f,'SMASH DASH','#e23b3b'],['saddle',0xf6f1e7,0x2b2b2e,'SADDLE','#232326'],['luq',0x2ec4b6,0xffbf69,'LUQMA LAB','#c9772e']];
MQ_MENU.push({qid:'q_trucks3d',title:'Food Trucks',place:'Hudayriyat',loc:TK_LOC,stageKey:'trucks_stage'});
{const _mi=mqInject;mqInject=function(){_mi();if(!GD||GD._trk)return;GD._trk=1;
  let at=GD.quests.findIndex(q=>q.id==='q_hudayriyat');GD.quests=GD.quests.filter(q=>q.id!=='q_hudayriyat');if(at<0||at>GD.quests.length)at=GD.quests.length;
  for(const q of GD.quests)if(q.requiresQuests)q.requiresQuests=[...new Set(q.requiresQuests.map(r=>r==='q_hudayriyat'?'q_trucks3d':r))];
  if(S.done.includes('q_hudayriyat')&&!S.done.includes('q_trucks3d'))S.done.push('q_trucks3d');if(S.active==='q_hudayriyat'){S.active=null;S.step=0}
  if(!GD.quests.find(q=>q.id==='q_trucks3d'))GD.quests.splice(at,0,{id:'q_trucks3d',title:'Food Trucks',giver:'moomoo',intro:"Let's drive to Hudayriyat. Food trucks, Saddle if we see it, eat by the water.",
   steps:[{type:'mission',target:'food_trucks',hint:'Food trucks at Hudayriyat'}],complete:'Best drive. Best trucks. Best you.',rewardHearts:2,rewardCoins:18,rewardNpc:'moomoo',rewardRel:4,rewardMemory:'mem_hudayriyat'})}}
// ---- shared unit geometry (scaled per mesh), shared toon materials ----
function tkKit(){if(TK.kit)return TK.kit;const K={box:new THREE.BoxGeometry(1,1,1),sph:new THREE.SphereGeometry(1,14,10),cyl:new THREE.CylinderGeometry(1,1,1,14),wheel:new THREE.CylinderGeometry(1,1,1,14).rotateZ(Math.PI/2),
  cone:new THREE.ConeGeometry(1,1,12),ring:new THREE.RingGeometry(.74,1,30).rotateX(-Math.PI/2),disc:new THREE.CircleGeometry(1,20).rotateX(-Math.PI/2),tor:new THREE.TorusGeometry(1,.12,6,16).rotateY(Math.PI/2),
  dark:new THREE.MeshBasicMaterial({color:0x1c1410}),white:new THREE.MeshBasicMaterial({color:0xffffff}),m:{}};
 K.mat=c=>K.m[c]||(K.m[c]=toonMat(c));return TK.kit=K}
function tkM(geo,c,sx,sy,sz,x=0,y=0,z=0){const K=tkKit(),m=new THREE.Mesh(K[geo],typeof c==='number'?K.mat(c):c);m.scale.set(sx,sy,sz);m.position.set(x,y,z);m.userData.keepGeo=true;return m}
function tkO(geo,c,sx,sy,sz,x,y,z,th=.04){const m=tkM(geo,c,sx,sy,sz,x,y,z);m.castShadow=true;outlined(m,th).children[0].userData.keepGeo=true;return m}
function tkRing(col,r){const m=new THREE.Mesh(tkKit().ring,new THREE.MeshBasicMaterial({color:col,transparent:true,opacity:.85,depthWrite:false}));m.scale.setScalar(r);m.userData.keepGeo=true;return m}
function tkDrop(o){if(!o)return;o.parent&&o.parent.remove(o);if(o.isMesh&&o.material&&o.userData.own)o.material.dispose()}
function tkSquawk(lo){scnTone(lo?520:980,.12,.05,'sawtooth');scnTone(lo?400:760,.2,.05,'sawtooth',.1)}
// ---- the trucks: forward is +z, the serving hatch is on the +x side ----
function tkTruck(i){const [,c1,c2,name,bg]=TK_TRUCKS[i],g=new THREE.Group(),K=tkKit(),u=g.userData;u.wheels=[];
 g.add(tkO('box',c1,2.1,2.15,3.9,0,1.68,-.45,.02));g.add(tkO('box',c2,2,1.4,1.3,0,1.3,2.12,.03));g.add(tkM('box',0x9fd3ea,1.7,.55,.06,0,1.55,2.78));g.add(tkM('box',c2,2.14,.16,3.94,0,.72,-.45));
 for(const sx of[-1,1])for(const sz of[-1.55,1.95]){const w=tkM('wheel',0x22242a,.3,.42,.42,sx*.95,.42,sz);g.add(w);u.wheels.push(w)}
 g.add(tkM('box',K.dark,.06,.9,2.3,1.04,1.95,-.45));g.add(tkM('box',0xfff1e0,.55,.07,2.5,1.3,1.46,-.45));
 const aw=tkM('box',c2,1,.06,2.7,1.5,2.62,-.45);aw.rotation.z=-.28;g.add(aw);
 const sign=new THREE.Mesh(new THREE.PlaneGeometry(2.6,.9),new THREE.MeshBasicMaterial({map:labelTex(name,bg)}));sign.rotation.y=Math.PI/2;sign.position.set(1.07,3.25,-.45);g.add(sign);g.add(tkM('box',c2,.1,1,2.7,1,3.25,-.45));
 // whoever is cooking, leaning out of the hatch: a head, a hat and one arm over the counter
 const ck=new THREE.Group();ck.position.set(1.12,1.42,-.45);ck.add(tkM('box',i===1?0x2b2b2e:0xffffff,.42,.6,.5,0,.3,0));ck.add(tkO('sph',0xe8b58a,.2,.2,.2,0,.8,0,.05));
 ck.add(i===1?tkM('cyl',0x2b2b2e,.21,.1,.21,0,.98,0):tkM('cyl',0xffffff,.17,.3,.17,0,1.1,0));for(const sz of[-1,1])ck.add(tkM('sph',K.dark,.03,.03,.03,.18,.84,sz*.08));
 const arm=new THREE.Group();arm.position.set(.1,.5,.32);arm.add(tkM('box',0xe8b58a,.5,.1,.1,.25,0,0));ck.add(arm);g.add(ck);u.cook=ck;u.arm=arm;
 // where to stand to be served
 const z=tkRing(0xffd36b,.9);z.material.opacity=.0;z.userData.own=1;z.position.set(2.95,.07,-.45);g.add(z);u.zone=z;return g}
function tkLoc(T,lx,lz){const c=Math.cos(T.h),s=Math.sin(T.h);return[T.x+c*lx+s*lz,T.z-s*lx+c*lz]}
function tkPut(T){T.g.position.set(T.x,groundAt(T.x,T.z),T.z);T.g.rotation.y=T.h;[T.hx,T.hz]=tkLoc(T,2.95,-.45);[T.ox,T.oz]=tkLoc(T,1.6,-.45)}
function tkBump(pos,rad){for(const T of TK.trucks)for(const lz of[-1.5,.2,1.9]){const [cx,cz]=tkLoc(T,0,lz),dx=pos.x-cx,dz=pos.z-cz,d=Math.hypot(dx,dz)||.01,m=1.25+rad;if(d<m){pos.x=cx+dx/d*m;pos.z=cz+dz/d*m}}}
// Saddle's runaway line: out of its parking slot and round the court, hatch side inward
function tkOrbit(th){const p=TK.plan,r=p.Ro+(p.slotR-p.Ro)*Math.max(0,1-th/1.3),c=Math.cos(th),s=Math.sin(th)*p.od;return[p.c[0]+r*(c*p.u[0]+s*p.a[0]),p.c[1]+r*(c*p.u[1]+s*p.a[1])]}
function tkSaddleAt(T,th){const [x,z]=tkOrbit(th),[x2,z2]=tkOrbit(th+.02);T.th=th;T.x=x;T.z=z;T.h=Math.atan2(x2-x,z2-z);tkPut(T)}
// ---- the plan: bench by the water, an open court inland of it, the cycle track in between ----
// real buildings only: palms, trees and parked things are small solids she can walk round, so they don't rule a spot out
function tkInBld(x,z,m){for(const b of blds){const q=b.bb;if(!q||(q[2]-q[0]<2.6&&q[3]-q[1]<2.6))continue;if(x<q[0]-m||x>q[2]+m||z<q[1]-m||z>q[3]+m)continue;if(inRing(x,z,b.r)||ringDist(x,z,b.r)<m)return true}return false}
function tkSmall(x,z,R){let n=0;for(const b of blds){const q=b.bb;if(!q||q[2]-q[0]>=2.6||q[3]-q[1]>=2.6)continue;if(Math.hypot((q[0]+q[2])/2-x,(q[1]+q[3])/2-z)<R)n++}return n}
function tkOpen(x,z,cl=1.5){if(!onLand(x,z)||inRoad(x,z)||tkInBld(x,z,cl))return false;for(const pl of(CITY.pools||[]))if(inPoly(x,z,pl))return false;return true}
function tkDisc(x,z,R){if(!tkOpen(x,z,2))return false;for(let k=0;k<16;k++){const a=k/16*6.283,c=Math.cos(a),s=Math.sin(a);if(!tkOpen(x+c*R,z+s*R,1.2)||!tkOpen(x+c*R*.55,z+s*R*.55,1.2))return false}return true}
function tkPlan(){const sp=CITY.spawn;let wd=null;
 for(let r=3;r<90&&!wd;r+=1.5)for(let k=0;k<32;k++){const a=k/32*6.283,sx=Math.sin(a),cz=Math.cos(a);if(!walkable(sp[0]+sx*r,sp[1]+cz*r)){wd=[sx,cz];break}}
 let bench=null;
 if(wd){const px=wd[1],pz=-wd[0];for(const off of[8,-8,13,-13,4,-4,0]){const ox=sp[0]+px*off-wd[0]*6,oz=sp[1]+pz*off-wd[1]*6;if(!walkable(ox,oz))continue;let e=0;while(e<60&&walkable(ox+wd[0]*e,oz+wd[1]*e))e+=.5;if(e>=60||e<4.5)continue;
   const x=ox+wd[0]*(e-3.8),z=oz+wd[1]*(e-3.8);if(tkOpen(x,z,1.2)&&tkOpen(x-wd[0]*2,z-wd[1]*2,1)&&!inBuilding(x,z,1.2)){bench={x,z,face:Math.atan2(wd[0],wd[1])};break}}}
 if(!bench){const f=freeNear(sp[0],sp[1],4,30,1,1.5)[0]||sp;bench={x:f[0],z:f[1],face:wd?Math.atan2(wd[0],wd[1]):0}}
 let C=null;
 for(const R of[16.5,13,10]){for(let dx=-80;dx<=80;dx+=5)for(let dz=-80;dz<=80;dz+=5){const d=Math.hypot(dx,dz);if(d<R+24||d>82)continue;if(wd&&dx*wd[0]+dz*wd[1]>-.2*d)continue;const x=bench.x+dx,z=bench.z+dz;if(!tkDisc(x,z,R))continue;
   let ok=true;for(let i=1;i<12&&ok;i++){const t=i/12;if(!walkable(bench.x+dx*t,bench.z+dz*t)||tkInBld(bench.x+dx*t,bench.z+dz*t,.6))ok=false}if(!ok)continue;const sc=Math.abs(d-(R+31))+Math.min(8,tkSmall(x,z,R))*2.5;if(!C||sc<C.sc)C={x,z,R,sc}}if(C)break}
 if(!C){const f=freeNear(sp[0],sp[1],28,70,1,2.5)[0]||[sp[0]+30,sp[1]];C={x:f[0],z:f[1],R:10}}
 const d=Math.hypot(C.x-bench.x,C.z-bench.z)||1,u=[(C.x-bench.x)/d,(C.z-bench.z)/d],a=[-u[1],u[0]],R=C.R,tw=9.7,tc=[bench.x+u[0]*(5.2+tw/2),bench.z+u[1]*(5.2+tw/2)];
 const okT=s=>{for(const dd of[-tw/2,0,tw/2]){const x=tc[0]+u[0]*dd+a[0]*s,z=tc[1]+u[1]*dd+a[1]*s;if(!walkable(x,z)||tkInBld(x,z,1))return false}return true};
 let Ln=8,Lp=8;while(Lp<30&&okT(Lp+2))Lp+=2;while(Ln<30&&okT(-Ln-2))Ln+=2;
 return{c:[C.x,C.z],R,u,a,bench,slotR:R-4,Ro:R-6.5,sp:Math.max(5.6,Math.min(9,R-6.6)),od:1,track:{c:tc,w:tw,Ln,Lp,start:[tc[0]+u[0]*(tw/2+1.6),tc[1]+u[1]*(tw/2+1.6)]}}}
function tkBuild(){const p=TK.plan=tkPlan();TK.fx=mqAdd(new THREE.Group(),false);TK.trucks=[];TK.items=[];TK.cones=[];TK.gulls=[];TK.bombs=[];TK.bikes=[];TK.boss=null;TK.bench=null;TK.free=0;
 for(let i=0;i<3;i++){const g=tkTruck(i);mqAdd(g,false);TK.trucks.push({g,i,x:0,z:0,h:0,th:0,v:0})}
 const [Bg,Sd,Lq]=TK.trucks,dc=(x,z)=>Math.hypot(x-p.c[0],z-p.c[1]);
 tkSaddleAt(Sd,2);if(dc(Sd.hx,Sd.hz)>dc(Sd.x,Sd.z))p.od=-1;tkSaddleAt(Sd,0);
 for(const [T,sg] of[[Bg,-1],[Lq,1]]){T.x=p.c[0]+p.u[0]*p.slotR+p.a[0]*sg*p.sp;T.z=p.c[1]+p.u[1]*p.slotR+p.a[1]*sg*p.sp;T.h=Math.atan2(p.a[0],p.a[1]);tkPut(T);if(dc(T.hx,T.hz)>dc(T.x,T.z)){T.h+=Math.PI;tkPut(T)}}}
// ---- food ----
function tkFood(kind){const g=new THREE.Group(),K=tkKit();
 if(kind==='burger'){g.add(tkO('sph',0xd9a05b,.2,.09,.2,0,-.07,0,.06));g.add(tkM('cyl',0x5a3220,.2,.06,.2,0,0,0));g.add(tkM('cyl',0x6fbf4a,.22,.02,.22,0,.04,0));g.add(tkO('sph',0xe0a85e,.2,.13,.2,0,.09,0,.06))}
 else if(kind==='fries'){g.add(tkO('box',0xe23b3b,.24,.26,.12,0,0,0,.06));for(let i=0;i<4;i++){const f=tkM('box',0xffd23f,.04,.22,.04,-.08+i*.055,.2,(i%2?.02:-.02));f.rotation.z=(i-1.5)*.12;g.add(f)}}
 else{g.add(tkO('sph',0x9a4fc0,.21,.2,.21,0,0,0,.06));const s=tkM('cone',0x6fbf4a,.05,.16,.05,0,.26,0);g.add(s);for(const sx of[-1,1]){g.add(tkM('sph',K.white,.05,.05,.05,sx*.08,.04,.17));g.add(tkM('sph',K.dark,.025,.025,.025,sx*.08,.04,.21));const b=tkM('box',K.dark,.1,.022,.02,sx*.08,.11,.19);b.rotation.z=sx*.5;g.add(b)}}
 g.scale.setScalar(1.7);return g}
// the tower Moomoo carries: eight boxes, then the luqaimat, then a tray with the two lattes
function tkStack(n,cups,luq){if(!TK.stack){const s=TK.stack=new THREE.Group();scene.add(s);const u=s.userData;u.food=[];
  for(let i=0;i<8;i++){const b=new THREE.Group();if(i%2){b.add(tkO('box',0xe23b3b,.3,.2,.22,0,.1,0,.05));b.add(tkM('box',0xffd23f,.26,.06,.18,0,.22,0))}else{b.add(tkO('box',0xd9b27a,.36,.2,.36,0,.1,0,.05));b.add(tkM('box',0xe23b3b,.37,.05,.37,0,.1,0))}b.rotation.y=(i%3-1)*.22;s.add(b);u.food.push(b)}
  u.luq=new THREE.Group();u.luq.add(tkO('box',0x2ec4b6,.34,.16,.34,0,.08,0,.05));for(let i=0;i<4;i++)u.luq.add(tkM('sph',0xc9772e,.06,.06,.06,-.08+(i%2)*.16,.18,-.08+((i/2)|0)*.16));s.add(u.luq);
  u.tray=new THREE.Group();u.tray.add(tkM('box',0x6b4f3a,.44,.03,.3,0,.015,0));for(const sx of[-1,1]){const c=cupMesh();c.position.set(sx*.1,.12,0);c.userData.steam.visible=false;u.tray.add(c)}s.add(u.tray)}
 TK.stackN=Math.max(0,Math.min(8,n|0));if(cups!=null)TK.cups=cups;if(luq!=null)TK.luq=luq;const u=TK.stack.userData;let y=0;
 u.food.forEach((b,i)=>{b.visible=i<TK.stackN;b.position.y=i*.22});y=TK.stackN*.22;u.luq.visible=!!TK.luq;u.luq.position.y=y;if(TK.luq)y+=.18;u.tray.visible=!!TK.cups;u.tray.position.y=y}
function tkStackTick(t){const s=TK.stack;if(!s)return;const on=TK.live&&MS.on&&MS.id==='food_trucks'&&(TK.stackN+TK.cups+TK.luq)>0;
 if(!on){s.visible=false;return}if(TK.free){s.visible=true;return}MM.carry2=MM.ready?1:0;if(!MM.ready||!MM.root.visible){s.visible=false;return}s.visible=true;
 handPos(MM.bones,'Left',_cp.a);handPos(MM.bones,'Right',_cp.b);s.position.copy(_cp.a).add(_cp.b).multiplyScalar(.5);s.position.y-=.05;s.rotation.set(Math.sin(t*5)*.02*MM.speed,MM.face,Math.sin(t*4.3)*.025*(1+MM.speed))}
{const _pt=poseTick;poseTick=function(dt,t){_pt(dt,t);try{tkStackTick(t)}catch(e){dbgNote('truck tower',e)}}}
// where the tower is (the gulls aim here)
function tkTw(){const p=TK.plan;return MM.ready&&MM.root&&MM.root.visible?MM.root.position:{x:p.c[0],z:p.c[1]}}
function tkSpat(){if(!TK.spat){const g=new THREE.Group();g.add(tkO('cyl',0x33343c,.022,.5,.022,0,.25,0,.3));g.add(tkO('box',0xcfd6dd,.17,.26,.02,0,.63,0,.08));g.visible=false;scene.add(g);TK.spat=g}return TK.spat}
function tkCbStop(){cbStop();if(TK.spat)TK.spat.visible=false}
// ---- gulls ----
function tkGullMesh(s,crown){const g=new THREE.Group(),k=new THREE.Group(),K=tkKit(),u=g.userData;k.scale.setScalar(s);g.add(k);u.k=k;g.rotation.order='YXZ';
 k.add(tkO('sph',0xffffff,.42,.36,.62,0,.62,0));k.add(tkO('sph',0xffffff,.27,.27,.27,0,1.05,.42,.05));
 const bk=tkM('cone',0xffa62b,.09,.34,.09,0,1,.78);bk.rotation.x=Math.PI/2;k.add(bk);k.add(tkM('box',0xb9c0cc,.3,.05,.34,0,.64,-.66));
 for(const sx of[-1,1]){k.add(tkM('sph',K.white,.07,.07,.07,sx*.12,1.12,.6));k.add(tkM('sph',K.dark,.035,.035,.035,sx*.12,1.12,.66));const b=tkM('box',K.dark,.14,.03,.03,sx*.12,1.21,.63);b.rotation.z=sx*.5;k.add(b);
  const w=new THREE.Group();w.position.set(sx*.3,.74,0);w.add(tkM('box',0xb9c0cc,.78,.06,.5,sx*.42,0,-.05));k.add(w);u[sx>0?'wl':'wr']=w;k.add(tkM('cyl',0xffa62b,.03,.3,.03,sx*.13,.2,0))}
 if(crown){const c=new THREE.Group();c.add(tkM('cyl',0xffd23f,.17,.1,.17,0,0,0));for(let i=0;i<4;i++)c.add(tkM('cone',0xffd23f,.05,.14,.05,Math.cos(i*1.571)*.13,.11,Math.sin(i*1.571)*.13));c.position.set(0,1.37,.4);k.add(c);u.crown=c}
 return g}
function tkFlap(g,ph,amp=.7){const u=g.userData,a=.22+Math.sin(ph)*amp;u.wl.rotation.z=a;u.wr.rotation.z=-a}
function tkGullSpawn(){const p=TK.plan,g=tkGullMesh(.8),a=Math.random()*6.283,G={g,a,r:p.R+26,r1:p.R*.55+Math.random()*4,y:5.4+Math.random()*1.6,st:'in',t:0,w:(Math.random()<.5?-1:1)*(.55+Math.random()*.3),x:0,z:0,ph:Math.random()*6,face:0,ring:null};TK.fx.add(g);TK.gulls.push(G);return G}
function tkGullGone(G){tkDrop(G.g);tkDrop(G.ring);TK.gulls=TK.gulls.filter(x=>x!==G)}
function tkGullsTick(M,dt,t,P){const p=TK.plan,tw=tkTw();
 const cap=M.count>=5?4:3;M.spawnT-=dt;if(TK.gulls.filter(G=>G.st!=='hit').length<cap&&M.spawnT<=0){tkGullSpawn();M.spawnT=1.1}
 M.diveT-=dt;if(M.diveT<=0){const c=TK.gulls.filter(G=>G.st==='circle');if(c.length){const G=c[(Math.random()*c.length)|0];G.st='tele';G.t=0;G.tg=M.count>=2&&Math.random()<.28?'her':'mm';tkSquawk();
   G.ring=tkRing(0xff3b3b,1.1);G.ring.userData.own=1;TK.fx.add(G.ring);M.diveT=Math.max(.95,2.3-M.count*.13)}else M.diveT=.3}
 for(const G of TK.gulls.slice()){G.t+=dt;G.ph+=dt*(G.st==='circle'||G.st==='in'?7:16);const g=G.g;let pitch=0;
  if(G.st==='in'||G.st==='circle'){if(G.st==='in'){G.r+=(G.r1-G.r)*Math.min(1,dt*1.6);if(Math.abs(G.r-G.r1)<.6)G.st='circle'}G.a+=G.w*dt;G.x=p.c[0]+Math.cos(G.a)*G.r;G.z=p.c[1]+Math.sin(G.a)*G.r;G.h=G.y+Math.sin(t*1.7+G.ph)*.25;G.face=Math.atan2(-Math.sin(G.a)*G.w,Math.cos(G.a)*G.w)}
  else if(G.st==='tele'){const T=G.tg==='her'?P:tw;G.face=angLerp(G.face,Math.atan2(T.x-G.x,T.z-G.z),Math.min(1,dt*8));G.h=G.y+Math.sin(G.t*30)*.08;pitch=.5;G.ring.position.set(T.x,groundAt(T.x,T.z)+.08,T.z);if(G.t>.65){G.st='dive';G.t=0;G.x0=G.x;G.z0=G.z;G.tx=T.x;G.tz=T.z}}
  else if(G.st==='dive'){const T=G.tg==='her'?{x:G.tx,z:G.tz}:tw,k=Math.min(1,G.t/1.25),e=k*k*(3-2*k),ty=G.tg==='her'?1.25:1.3+TK.stackN*.2;G.x=G.x0+(T.x-G.x0)*e;G.z=G.z0+(T.z-G.z0)*e;G.h=G.y+(ty-G.y)*k;pitch=.7*(1-k);
   G.ring.position.set(T.x,groundAt(T.x,T.z)+.08,T.z);G.ring.scale.setScalar(1.1-.5*k);
   if(k>=1){if(G.tg==='her'){if(!driving&&Math.hypot(P.x-G.x,P.z-G.z)<1.15&&P.y-groundAt(P.x,P.z)<1.5)cbHurt(G.x,G.z,6);G.st='flee';G.t=0}else{G.st='tug';G.t=0}}}
  else if(G.st==='tug'){G.x=tw.x+Math.sin(G.face+Math.PI)*.55;G.z=tw.z+Math.cos(G.face+Math.PI)*.55;G.h=1.3+TK.stackN*.2+Math.abs(Math.sin(G.t*18))*.12;pitch=.35;if(G.ring)G.ring.position.set(tw.x,groundAt(tw.x,tw.z)+.08,tw.z);
   if(G.t>.62){if(M.food>0){M.food--;tkStack(M.food);sfx('lose');toast(['He took a burger!','MY FRIES!','Not the fries!','That one was mine!'][M.food%4]);if(MM.ready)mmJump()}G.st='flee';G.t=0}}
  else if(G.st==='flee'){if(G.ring){tkDrop(G.ring);G.ring=null}const dx=G.x-p.c[0],dz=G.z-p.c[1],d=Math.hypot(dx,dz)||1;G.x+=dx/d*6*dt;G.z+=dz/d*6*dt;G.h+=(G.y-G.h)*Math.min(1,dt*2.2)+dt*1.5;G.face=angLerp(G.face,Math.atan2(dx,dz),Math.min(1,dt*6));
   if(G.t>1.5){G.st='circle';G.a=Math.atan2(G.z-p.c[1],G.x-p.c[0]);G.r=Math.max(G.r1,Math.min(p.R+4,d))}}
  else if(G.st==='hit'){G.vy-=18*dt;G.x+=G.vx*dt;G.z+=G.vz*dt;G.h+=G.vy*dt;g.rotation.x+=dt*15;if(G.t>.9||G.h<.1){_hv.set(G.x,groundAt(G.x,G.z)+Math.max(.2,G.h),G.z);splash(_hv,8,0xffffff,.9);tkGullGone(G);continue}}
  g.position.set(G.x,groundAt(G.x,G.z)+G.h,G.z);if(G.st!=='hit'){g.rotation.set(pitch,G.face,0);tkFlap(g,G.ph)}}}
// her swing against anything with wings (CB.extraHit): small gulls low enough to reach
function tkWhack(px,pz,face,reach,who){if(who==='mm')return false;let any=false;const M=MS,fx=Math.sin(face),fz=Math.cos(face);
 for(const G of TK.gulls){if(G.st==='hit'||G.st==='in'||G.st==='circle'||G.h>4.2)continue;const dx=G.x-px,dz=G.z-pz,d=Math.hypot(dx,dz)||.01;if(d<reach+.75&&(d<1.3||(dx*fx+dz*fz)/d>0)){
   G.st='hit';G.t=0;G.vx=dx/d*8;G.vz=dz/d*8;G.vy=6.5;if(G.ring){tkDrop(G.ring);G.ring=null}M.count++;sfx('bonk');CB.shake=Math.max(CB.shake,.14);_hv.set(G.x,groundAt(G.x,G.z)+G.h+.5,G.z);splash(_hv,9,0xffffff,1);any=true}}
 return any}
// the swing turns her toward the nearest thing with wings
{const _ca=cbAttack;cbAttack=function(){try{if(TK.live&&MS.on&&MS.id==='food_trucks'&&CB.on&&CB.armed&&!dlg&&!SC.lock&&!driving&&CB.cool<=0){const P=her.position;let bd=4.6,bx=0,bz=0,ok=false;
   for(const G of TK.gulls){if(G.st==='hit'||G.st==='in'||G.st==='circle'||G.h>4.6)continue;const d=Math.hypot(G.x-P.x,G.z-P.z);if(d<bd){bd=d;bx=G.x;bz=G.z;ok=true}}
   const B=CB.boss;if(B&&B.tk&&!B.gone&&B.y<4.6){const d=Math.hypot(B.x-P.x,B.z-P.z);if(d<bd+1){bx=B.x;bz=B.z;ok=true}}
   if(ok&&bd>.3)ps.face=Math.atan2(bx-P.x,bz-P.z)}}catch(e){}_ca()}}
// ---- Sheikh Seagull ----
function tkBossSpawn(){cbInit();const p=TK.plan,T3=TK.trucks[2],g=tkGullMesh(2.3,true),B={tk:1,g,x:T3.x,z:T3.z,y:18,ax:p.c[0],az:p.c[1],AR:p.R,hp:9,hp0:9,stage:0,st:'idle',t:0,face:0,gone:false,rad:.95,ang:0,n:0,mmHit:false,tickFn:tkBossTick,hitFn:tkBossHit,name:'Sheikh Seagull'};
 TK.fx.add(g);g.visible=false;B.stars=new THREE.Group();for(let i=0;i<3;i++){const s=new THREE.Mesh(new THREE.OctahedronGeometry(.16,0),new THREE.MeshBasicMaterial({color:0xffd23f}));s.position.set(Math.cos(i*2.094)*.9,0,Math.sin(i*2.094)*.9);B.stars.add(s)}B.stars.visible=false;TK.fx.add(B.stars);
 B.mark=new THREE.Mesh(new THREE.PlaneGeometry(1.7,26).rotateX(-Math.PI/2).translate(0,0,13),new THREE.MeshBasicMaterial({color:0xff3b3b,transparent:true,opacity:.4,depthWrite:false}));B.mark.visible=false;TK.fx.add(B.mark);
 B.ring=tkRing(0xff3b3b,1.5);B.ring.visible=false;TK.fx.add(B.ring);TK.boss=B;return B}
function tkBossPlace(B){B.g.position.set(B.x,groundAt(B.x,B.z)+B.y,B.z);B.g.rotation.y=B.face}
function tkBossGo(B){B.st='rise';B.t=0;B.g.rotation.set(0,B.face,0);B.stars.visible=false;B.mark.visible=false;B.ring.visible=false}
function tkBombsClear(){for(const b of TK.bombs){tkDrop(b.g);tkDrop(b.ring)}TK.bombs=[]}
function tkBossHit(who){const B=TK.boss;if(!B||B.gone||who==='mm'||B.st==='lose'||B.st==='pop')return;
 if(B.st==='dizzy'){B.hp--;sfx('bonk');CB.shake=.22;B.pulse=.25;_hv.set(B.x,groundAt(B.x,B.z)+1.6,B.z);splash(_hv,14,0xffffff,1.5);
  if(B.hp<=0){B.st='lose';B.t=0;B.stars.visible=false;sfx('pop')}
  else if(B.hp===6||B.hp===3){B.stage++;B.st='pop';B.t=0;B.stars.visible=false;sfx('pop');toast(B.stage===1?'His crown is slipping!':'One more round!')}return}
 if((B.st==='dive'||B.st==='tug'||B.st==='swoop')&&B.y<4.4){const tw=tkTw();let dx=B.x-tw.x,dz=B.z-tw.z,d=Math.hypot(dx,dz);if(d<2.2){if(d<.01){dx=1;dz=0;d=1}B.x=tw.x+dx/d*2.2;B.z=tw.z+dz/d*2.2}
  B.st='fall';B.t=0;B.y0=B.y;B.mark.visible=false;B.ring.visible=false;sfx('bonk');CB.shake=.3;_hv.set(B.x,groundAt(B.x,B.z)+B.y+1,B.z);splash(_hv,16,0xffffff,1.6);cbTip('tkdown','Got him! Hit him while he is dizzy!',3);return}
 sfx('boing');cbTip('tkhigh',"Wait for him to dive at the tower, then swing!",4)}
function tkBossTick(B,dt,t,P){B.t+=dt;const M=MS,g=B.g,tw=tkTw(),gyP=groundAt(P.x,P.z),toT=Math.atan2(tw.x-B.x,tw.z-B.z);let pitch=0,roll=0,fl=9,amp=.6;
 if(B.st==='rise'){B.y+=(6.6-B.y)*Math.min(1,dt*2.4);B.face=angLerp(B.face,toT,dt*3);fl=14;if(B.t>1.1){if(B.stage>=1&&!B.swooped){B.swooped=true;B.st='swoopAim';B.t=0;const a=Math.random()*6.283;B.sx=Math.sin(a);B.sz=Math.cos(a);B.px=P.x;B.pz=P.z}else{B.swooped=false;B.st='bomb';B.t=0;B.n=3+B.stage;B.dropT=.7;B.ang=Math.atan2(B.z-B.az,B.x-B.ax)}}}
 else if(B.st==='bomb'){const r=Math.min(9,B.AR*.55);B.ang+=dt*1.15;const tx=B.ax+Math.cos(B.ang)*r,tz=B.az+Math.sin(B.ang)*r;B.face=angLerp(B.face,Math.atan2(tx-B.x,tz-B.z),Math.min(1,dt*6));B.x+=(tx-B.x)*Math.min(1,dt*3);B.z+=(tz-B.z)*Math.min(1,dt*3);B.y+=(6.6-B.y)*Math.min(1,dt*3);
  B.dropT-=dt;if(B.dropT<=0&&B.n>0){B.n--;B.dropT=.78;const lead=.45*ps.speed,bx=P.x+Math.sin(ps.face)*lead,bz=P.z+Math.cos(ps.face)*lead,eg=tkO('sph',0xfffbe8,.22,.28,.22,B.x,0,B.z,.08),ring=tkRing(0xff3b3b,1.5);ring.userData.own=1;ring.position.set(bx,groundAt(bx,bz)+.08,bz);TK.fx.add(eg);TK.fx.add(ring);TK.bombs.push({g:eg,ring,x0:B.x,z0:B.z,y0:B.y+.4,x:bx,z:bz,t:0,T:1.15});sfx('squirt')}
  if(B.n<=0&&B.dropT<=-.5){B.st='aim';B.t=0;tkSquawk(1);cbTip('tkdive','He is going for the tower! Swing as he dives!',6)}}
 else if(B.st==='aim'){B.face=angLerp(B.face,toT,Math.min(1,dt*7));B.y+=(6-B.y)*Math.min(1,dt*3);fl=20;amp=.9;pitch=.35;B.ring.visible=true;B.ring.position.set(tw.x,groundAt(tw.x,tw.z)+.09,tw.z);B.ring.scale.setScalar(1.5+Math.sin(t*12)*.12);
  if(B.t>1.05-B.stage*.12){B.st='dive';B.t=0;B.x0=B.x;B.z0=B.z;B.y0=B.y}}
 else if(B.st==='dive'){const T=1.3-B.stage*.13,k=Math.min(1,B.t/T),e=k*k*(3-2*k),a=Math.atan2(B.x0-tw.x,B.z0-tw.z),ex=tw.x+Math.sin(a)*1.5,ez=tw.z+Math.cos(a)*1.5;B.x=B.x0+(ex-B.x0)*e;B.z=B.z0+(ez-B.z0)*e;B.y=B.y0+(.55-B.y0)*k;B.face=toT;pitch=.6*(1-k);fl=6;B.ring.position.set(tw.x,groundAt(tw.x,tw.z)+.09,tw.z);
  if(k>=1){B.st='tug';B.t=0}}
 else if(B.st==='tug'){B.face=toT;B.y=.55+Math.abs(Math.sin(B.t*16))*.15;pitch=.3;fl=18;if(B.t>.8-B.stage*.1){B.ring.visible=false;if(M.food>0){M.food--;tkStack(M.food);sfx('lose');toast(M.food?'He got one! Guard the tower!':'He ate the LOT!');if(MM.ready)mmJump()}tkSquawk(1);tkBossGo(B)}}
 else if(B.st==='swoopAim'){const sx=B.px-B.sx*13,sz=B.pz-B.sz*13;B.x+=(sx-B.x)*Math.min(1,dt*3.5);B.z+=(sz-B.z)*Math.min(1,dt*3.5);B.y+=(1.3-B.y)*Math.min(1,dt*3);B.face=Math.atan2(B.sx,B.sz);fl=16;B.mark.visible=true;B.mark.position.set(sx,groundAt(B.px,B.pz)+.07,sz);B.mark.rotation.y=B.face;B.mark.material.opacity=.22+.22*Math.abs(Math.sin(t*10));
  if(B.t>1.05){B.st='swoop';B.t=0;B.x=sx;B.z=sz;B.run=0;B.mark.visible=false;tkSquawk(1);cbTip('tkswoop','Step aside! Or swing as he passes',6)}}
 else if(B.st==='swoop'){const v=15;B.x+=B.sx*v*dt;B.z+=B.sz*v*dt;B.run+=v*dt;B.y=1.3;pitch=.15;roll=Math.sin(B.t*9)*.15;fl=4;amp=.25;if(!driving&&Math.hypot(P.x-B.x,P.z-B.z)<1.25&&P.y-gyP<1.2)cbHurt(B.x-B.sx,B.z-B.sz,9);if(B.run>26)tkBossGo(B)}
 else if(B.st==='fall'){const k=Math.min(1,B.t/.45);B.y=B.y0*(1-k*k);g.rotation.z=k*6.283;fl=30;if(k>=1){B.y=0;B.st='dizzy';B.t=0;B.mmHit=false;sfx('thud');CB.shake=.35}}
 else if(B.st==='dizzy'){B.y=0;roll=Math.sin(t*9)*.16;fl=3;amp=.15;B.stars.visible=true;B.stars.position.set(B.x,groundAt(B.x,B.z)+3.6,B.z);B.stars.rotation.y=t*4;if(B.t>3.5-B.stage*.3)tkBossGo(B)}
 else if(B.st==='pop'){B.face+=dt*15;B.y+=(1.2-B.y)*Math.min(1,dt*5);fl=22;if(g.userData.crown)g.userData.crown.rotation.z=.35*B.stage;if(B.t>.8)tkBossGo(B)}
 else if(B.st==='lose'){const k=Math.min(1,B.t/1.6);B.face+=dt*18*(1-k*.85);B.y=Math.sin(k*Math.PI)*1.4;fl=24*(1-k);amp=.4;if(g.userData.crown)g.userData.crown.rotation.z=1.1;
  if(k>=1&&!B.gone){B.gone=true;B.y=0;B.stars.visible=false;B.mark.visible=false;B.ring.visible=false;B.face=Math.atan2(P.x-B.x,P.z-B.z);g.rotation.set(0,B.face,0);tkBossPlace(B);_hv.set(B.x,1.4,B.z);splash(_hv,16,0xffffff,1.5);CB.onBoss&&CB.onBoss();return}}
 let sy=1;if(B.pulse>0){B.pulse-=dt;sy=1+B.pulse}
 tkBossPlace(B);if(B.st!=='fall')g.rotation.set(pitch,B.face,roll);g.scale.set(1,sy,1);tkFlap(g,t*fl,amp);
 if(!driving&&B.y<1&&B.st!=='swoop'){const dx=P.x-B.x,dz=P.z-B.z,d=Math.hypot(dx,dz)||.01,m=B.rad+.4;if(d<m){P.x=B.x+dx/d*m;P.z=B.z+dz/d*m}}}
function tkBombsTick(dt,P){for(const b of TK.bombs.slice()){b.t+=dt;const k=Math.min(1,b.t/b.T),gy=groundAt(b.x,b.z);b.g.position.set(b.x0+(b.x-b.x0)*k,gy+b.y0*(1-k*k),b.z0+(b.z-b.z0)*k);b.ring.scale.setScalar(1.5-.5*k);
  if(k>=1){_hv.set(b.x,gy+.2,b.z);splash(_hv,12,0xfffbe8,1.3);sfx('spill');if(!driving&&Math.hypot(P.x-b.x,P.z-b.z)<1.4&&P.y-gy<1.2)cbHurt(b.x,b.z,6);tkDrop(b.g);tkDrop(b.ring);TK.bombs=TK.bombs.filter(x=>x!==b)}}}
// ---- the cycle track ----
function tkBike(c){const g=new THREE.Group();for(const z of[-.52,.52])g.add(tkM('tor',0x22242a,.33,.33,.33,0,.33,z));g.add(tkM('box',0x33343c,.05,.05,1.05,0,.62,0));g.add(tkM('box',0x33343c,.05,.42,.05,0,.82,-.25));
 const b=tkO('sph',c,.2,.34,.24,0,1.2,-.08,.06);b.rotation.x=.5;g.add(b);g.add(tkM('sph',0xe8b58a,.13,.13,.13,0,1.58,.16));g.add(tkM('sph',0xffffff,.15,.11,.17,0,1.67,.16));return g}
const TK_LANES=[[-3.8,1,6.4,[0,13,27,40]],[-1.7,1,9.2,[0,1.8,3.6,24,45]],[1.7,-1,5.2,[0,9,18,34]],[3.8,-1,7.8,[0,2,21,23,42]]];// [across, direction, speed, spacings]
function tkTrack(){const p=TK.plan,k=p.track,g=new THREE.Group(),L=k.Ln+k.Lp,zc=(k.Lp-k.Ln)/2;g.position.set(k.c[0],groundAt(k.c[0],k.c[1]),k.c[1]);g.rotation.y=Math.atan2(p.a[0],p.a[1]);
 const base=tkM('box',0x2f6fb5,k.w,.05,L,0,.03,zc);base.receiveShadow=true;g.add(base);g.add(tkM('box',0xe9e2d0,1.3,.07,L,0,.04,zc));for(const x of[-2.75,2.75])g.add(tkM('box',0xffffff,.1,.062,L,x,.035,zc));for(const x of[-k.w/2,k.w/2])g.add(tkM('box',0xffffff,.18,.07,L,x,.04,zc));
 for(const z of[-k.Ln-.9,k.Lp+.9])g.add(tkO('box',0x4f9f52,k.w+1,1.1,1.5,0,.55,z,.02));mqAdd(g,false);
 const cols=[0xff4f93,0x3d8bfd,0xffc23f,0x2ec4b6,0xc77dff,0xff6f61];let n=0;TK.bikes=[];
 TK_LANES.forEach(([d,dir,v,sp])=>{for(const s0 of sp){if(s0>L-3)continue;const bg=tkBike(cols[n++%6]);TK.fx.add(bg);TK.bikes.push({g:bg,d,dir,v,s:-k.Ln+((s0+n*3.1)%L)})}})}
function tkBikesTick(M,dt,t,P){const p=TK.plan,k=p.track,L=k.Ln+k.Lp,px=P.x-k.c[0],pz=P.z-k.c[1],dP=px*p.u[0]+pz*p.u[1],sP=px*p.a[0]+pz*p.a[1],gy=groundAt(k.c[0],k.c[1]);let ring=false;
 for(const b of TK.bikes){b.s+=b.dir*b.v*dt;if(b.s>k.Lp)b.s-=L;else if(b.s<-k.Ln)b.s+=L;const x=k.c[0]+p.u[0]*b.d+p.a[0]*b.s,z=k.c[1]+p.u[1]*b.d+p.a[1]*b.s;b.g.position.set(x,gy+.03,z);b.g.rotation.y=Math.atan2(p.a[0]*b.dir,p.a[1]*b.dir);
  const e=Math.min(b.s+k.Ln,k.Lp-b.s);b.g.scale.setScalar(Math.max(.01,Math.min(1,e/1.5)));const ds=(sP-b.s)*b.dir;
  if(Math.abs(dP-b.d)<1.3&&ds>0&&ds<7)ring=true;
  if(!driving&&Math.abs(sP-b.s)<.95&&Math.abs(dP-b.d)<.72&&P.y-gy<.9&&cbHurt(x,z,5))break}
 M.bellT-=dt;if(ring&&M.bellT<=0){M.bellT=1.1;scnTone(1900,.07,.035,'triangle');scnTone(1900,.09,.035,'triangle',.11)}
 if(Math.abs(dP)<.6&&Math.abs(sP)<Math.max(k.Ln,k.Lp)&&!M.half){M.half=1;toast("Halfway! Don't look at the peloton.")}}
// ---- everything of ours goes when the mission stops ----
function tkStop(){if(!TK.live)return;TK.live=0;for(const G of TK.gulls)tkDrop(G.ring);tkBombsClear();TK.items=[];TK.cones=[];TK.gulls=[];TK.bikes=[];TK.trucks=[];TK.boss=null;TK.bench=null;TK.fx=null;TK.plan=null;TK.free=0;TK.stackN=TK.cups=TK.luq=0;
 if(TK.stack)TK.stack.visible=false;if(TK.spat)TK.spat.visible=false;MM.hold=null;MM.goal=null;MM.carry2=0;CB.onKO=null;CB.onBoss=null;if(CB.boss&&CB.boss.tk)CB.boss=null}
{const _ms=mqStop;mqStop=function(k){try{tkStop()}catch(e){dbgNote('trucks stop',e)}_ms(k)}}
{const _pf=placesFrame;placesFrame=function(dt){_pf(dt);if(TK.live&&MS.on&&MS.id==='food_trucks'&&MS.phase==='cross')MM.beside=1}}
// ================= Mission: Food Trucks =================
MISSIONS.food_trucks={
 stage(n){S.got.trucks_stage=n;save()},
 mine(){return MS.on&&MS.id==='food_trucks'},
 enter(){const M=MS;M.phase='';mqHud(false);
  if(LOC!==TK_LOC){mqCard('Off to Hudayriyat…');const go=()=>{if(!this.mine()||LOC===TK_LOC)return;if(dlg||SC.on){setTimeout(go,600);return}travel(TK_LOC)};setTimeout(go,1100);return}
  TK.live=1;try{tkBuild()}catch(e){dbgNote('trucks build',e);TK.live=0;mqCard('Food Trucks');return}
  const st=S.got.trucks_stage||0,p=TK.plan;mqCard('Food Trucks');tkStack(st>=1?8:0,st>=2?2:0,st>=4?1:0);
  let waited=0;const go=()=>{if(!this.mine()||MS.phase)return;if((cine||dlg)&&waited<9){waited+=.4;setTimeout(go,400);return}
   M.phase='walk';mqGoal(p.c[0]-p.u[0]*4,p.c[1]-p.u[1]*4,'Food trucks');mqCard('Walk over to the food trucks');
   if(st===0)say('Moomoo',["Hudayriyat! Smell that? Burgers. Fries. The sea.","Three trucks over there, Juju. Race u."],null,MM.root)};setTimeout(go,700)},
 arrive(){const M=MS,st=S.got.trucks_stage||0;M.phase='talk';mqNoGoal();
  if(st===0)say('The Cook',["Order for… 'Moomoo and his princess'? Eight items!","House rule: we don't hand food over. We THROW it. Catch!","Anything purple is an onion. Do not catch the onions."],()=>this.startCatch());
  else if(st===1)this.startChase();else if(st===2)this.startGulls();else if(st===3)this.startBoss();else this.startCross()},
 // 1 ---- catch the order
 startCatch(){const M=MS;M.phase='catch';M.count=0;M.need=8;M.thrown=0;M.spawnT=.9;M.armT=0;tkStack(0,0,0);toast('Run under the gold rings to catch!')},
 throwOne(){const M=MS,p=TK.plan,T=TK.trucks[0],P=her.position,onion=M.thrown>1&&Math.random()<.27,rad=Math.max(4,p.slotR-4.5);M.thrown++;let lx=p.c[0],lz=p.c[1];
  for(let i=0;i<8;i++){const a=Math.random()*6.283,r=1+Math.random()*(rad-1);lx=p.c[0]+Math.cos(a)*r;lz=p.c[1]+Math.sin(a)*r;const d=Math.hypot(lx-P.x,lz-P.z);if(onion?d<3:(d>2.2&&d<9.5))break}
  if(onion&&Math.random()<.6){const ax=P.x+Math.sin(ps.face)*ps.speed*.8,az=P.z+Math.cos(ps.face)*ps.speed*.8;if(Math.hypot(ax-p.c[0],az-p.c[1])<rad+2){lx=ax;lz=az}}
  const kind=onion?'onion':(M.thrown%2?'burger':'fries'),g=tkFood(kind),ring=tkRing(onion?0xff3b3b:0xffd36b,1.15);ring.userData.own=1;ring.position.set(lx,groundAt(lx,lz)+.08,lz);TK.fx.add(g);TK.fx.add(ring);
  TK.items.push({g,ring,kind,x0:T.ox,z0:T.oz,y0:2.1,lx,lz,T:onion?2.1:Math.max(2,2.6-M.count*.06),t:0,h:4.4+Math.random()*1.4});M.armT=.35;sfx('swing')},
 catchTick(dt,t){const M=MS,P=her.position;M.spawnT-=dt;if(M.spawnT<=0&&TK.items.length<4){this.throwOne();M.spawnT=Math.max(1.05,1.75-M.count*.08)}
  const arm=TK.trucks[0].g.userData.arm;M.armT=Math.max(0,M.armT-dt);arm.rotation.z=M.armT>0?1.3*Math.sin(M.armT/.35*Math.PI):.15*Math.sin(t*3);
  for(const it of TK.items.slice()){it.t+=dt;const k=Math.min(1,it.t/it.T),gy=groundAt(it.lx,it.lz),x=it.x0+(it.lx-it.x0)*k,z=it.z0+(it.lz-it.z0)*k,y=gy+it.y0*(1-k)+4*it.h*k*(1-k);it.g.position.set(x,y,z);it.g.rotation.x+=dt*5;it.g.rotation.z+=dt*3;
   it.ring.scale.setScalar(1.15-.55*k);it.ring.material.opacity=.45+.4*k;let gone=false;
   if(k>.4&&!driving&&Math.hypot(P.x-x,P.z-z)<1.05&&Math.abs(y-(P.y+1.15))<.95){gone=true;
    if(it.kind==='onion'){sfx('ouch');CB.shake=.22;if(M.count>0){M.count--;tkStack(M.count)}toast(['ONION! My eyes!','Not the purple ones!','Onion. Moomoo dropped one, crying.'][M.thrown%3])}
    else{M.count++;tkStack(M.count);sfx('grab');_hv.set(x,y,z);splash(_hv,5,0xffd36b,.7);if(M.count<M.need&&M.count%3===0)toast(['Nice hands!','Moomoo: stack it on me!',"She's on fire!"][(M.count/3|0)%3])}}
   else if(k>=1){gone=true;_hv.set(it.lx,gy+.15,it.lz);if(it.kind==='onion')splash(_hv,6,0x9a4fc0,.8);else{splash(_hv,9,it.kind==='fries'?0xffd23f:0x8a5a33,1);sfx('spill');cbTip('tkmiss',['Five second rule!','That one is for the gulls.','The floor ate it.'][M.thrown%3],5)}}
   if(gone){tkDrop(it.g);tkDrop(it.ring);TK.items=TK.items.filter(x2=>x2!==it)}}
  mqCard(`Catch the order · ${M.count}/${M.need} · leave the onions`);
  if(M.count>=M.need){M.phase='talk';for(const it of TK.items){tkDrop(it.g);tkDrop(it.ring)}TK.items=[];arm.rotation.z=0;chime('step');
   say('The Cook',["Eight out of eight! Tip jar's on the left."],()=>say('Moomoo',["I'm a tower. I can't see my feet.","Wait. Juju. White truck. Is that… SADDLE? We SEE it!","Two lattes, please! …why is it moving. WHY IS IT MOVING."],()=>this.startChase(),MM.root))}},
 // 2 ---- Saddle rolls away
 startChase(){const M=MS,p=TK.plan,T=TK.trucks[1];this.stage(1);M.phase='chase';M.fill=0;M.said=0;M.brakeT=5;M.honk=0;T.v=0;tkSaddleAt(T,0);tkStack(8,0,0);
  for(const c of TK.cones)tkDrop(c.g);TK.cones=[];const rl=p.Ro-2.95;
  for(let i=0;i<6;i++){const th=1.9+i*1.047,bar=i%3===2,x=p.c[0]+rl*(Math.cos(th)*p.u[0]+Math.sin(th)*p.od*p.a[0]),z=p.c[1]+rl*(Math.cos(th)*p.u[1]+Math.sin(th)*p.od*p.a[1]),g=new THREE.Group();
   if(bar){g.add(tkO('box',0xff8a3d,1.5,.22,.14,0,.45,0,.03));for(const sx of[-1,1])g.add(tkM('box',0xffffff,.1,.5,.16,sx*.7,.25,0));g.rotation.y=Math.atan2(x-p.c[0],z-p.c[1])+Math.PI/2}
   else{g.add(tkO('cone',0xff8a3d,.2,.6,.2,0,.3,0,.06));g.add(tkM('box',0xff8a3d,.44,.04,.44,0,.02,0));g.add(tkM('cyl',0xffffff,.13,.1,.13,0,.36,0))}
   g.position.set(x,groundAt(x,z),z);TK.fx.add(g);TK.cones.push({g,x,z,r:bar?.8:.5})}
  cbStart({armed:false});CB.onKO=null;CB.onHurt=()=>{M.fill=Math.max(0,M.fill-.1);toast(['Oof! Mind the cones','Jump them, Juju!','Cone 1, Juju 0'][(Math.random()*3)|0])};
  mqHud('bar');$('mbn').textContent='Lattes';mqGoal(T.hx,T.hz,'Hatch');toast(mobile?'Run beside the hatch! Jump the cones':'Run beside the hatch! Space jumps the cones')},
 chaseTick(dt,t){const M=MS,p=TK.plan,T=TK.trucks[1],P=her.position,u=T.g.userData;M.brakeT-=dt;let vt=3.4+M.fill*1.2;
  if(M.brakeT<0){if(!M.honk){M.honk=1;scnTone(330,.35,.06,'square');scnTone(415,.35,.05,'square');toast('BRAKES!')}if(M.brakeT>-.9)vt=.6;else if(M.brakeT>-2.2)vt=5.2;else{M.brakeT=4.5+Math.random()*3;M.honk=0}}
  T.v+=(vt-T.v)*Math.min(1,dt*3);const r=Math.hypot(T.x-p.c[0],T.z-p.c[1])||1;tkSaddleAt(T,T.th+T.v*dt/r);for(const w of u.wheels)w.rotation.x+=T.v*dt/.42;T.g.position.y+=Math.abs(Math.sin(t*9))*.02;u.arm.rotation.z=.5+.3*Math.sin(t*11);
  const inz=!driving&&Math.hypot(P.x-T.hx,P.z-T.hz)<2.1;M.fill=Math.max(0,Math.min(1,M.fill+(inz?dt/10:-dt*.03)));u.zone.material.opacity=.85;u.zone.material.color.set(inz?0x5fd39a:0xffd36b);u.zone.scale.setScalar(inz?1+.08*Math.sin(t*14):.9);
  for(const c of TK.cones)if(!driving&&Math.hypot(P.x-c.x,P.z-c.z)<c.r&&P.y-groundAt(c.x,c.z)<.42)cbHurt(c.x,c.z,4);
  if(markers[0])markers[0].position.set(T.hx,0,T.hz);$('mhb').style.width=(M.fill*100)+'%';
  const q=M.fill>=.75?3:M.fill>=.5?2:M.fill>=.2?1:0;if(q>M.said){M.said=q;toast(['',"Barista: Espresso's in!",'Barista: Milk! Keep up, keep up!','Barista: Lids… where are the LIDS…'][q])}
  mqCard(inz?`Stay with the hatch! · lattes ${Math.round(M.fill*100)}%`:`Run beside Saddle's hatch · lattes ${Math.round(M.fill*100)}%`);
  if(M.fill>=1){M.phase='talk';T.v=0;u.zone.material.opacity=0;u.arm.rotation.z=0;for(const c of TK.cones)tkDrop(c.g);TK.cones=[];tkCbStop();mqHud(false);mqNoGoal();tkStack(8,2,0);sfx('grab');chime('step');
   say('Saddle',["Found the handbrake! Two lattes. On the house, for the cardio."],()=>say('Moomoo',["We saw Saddle. We CHASED Saddle. Best day.","Burgers, fries, lattes. Nothing can stop us n—","…Juju. Why is the sky full of seagulls."],()=>this.startGulls(),MM.root))}},
 // 3 ---- the gulls
 startGulls(){const M=MS,p=TK.plan;this.stage(2);M.phase='gulls';M.count=0;M.need=10;M.food=8;M.spawnT=.2;M.diveT=2.6;M.refill=0;tkStack(8,2,0);
  if(MM.ready){MM.hold=null;MM.goal={x:p.c[0],z:p.c[1],speed:4.4,stop:.3}}
  cbStart();CB.tool=tkSpat();CB.extraHit=tkWhack;mqHud('fight');CB.onKO=()=>{M.phase='talk';say('Moomoo',["Shake it off! They're just birds. Loud, rude birds.","Stay close to me and swing when they dive."],()=>{cbLives();M.phase='gulls'},MM.root)};
  toast(mobile?'Guard the tower! Tap Hit when they dive':'Guard the tower! F swings the spatula')},
 gullsTick(dt,t){const M=MS,p=TK.plan,P=her.position;
  if(MM.ready&&!MM.hold&&Math.hypot(MM.root.position.x-p.c[0],MM.root.position.z-p.c[1])<.8){MM.goal=null;MM.hold={x:p.c[0],z:p.c[1],face:Math.atan2(-p.u[0],-p.u[1])}}
  tkGullsTick(M,dt,t,P);mqCard(`Guard the tower · gulls bonked ${Math.min(M.count,M.need)}/${M.need} · food left ${M.food}`);
  if(M.food<=2&&M.count<M.need){M.phase='talk';M.refill++;say('Moomoo',["They got nearly everything. I am a very short tower now."],()=>say('The Cook',["ORDER UP! Refill, on the house. Best show we've had all week."],()=>{M.food=8;tkStack(8);sfx('grab');M.phase='gulls'}),MM.root);return}
  if(M.count>=M.need){M.phase='talk';for(const G of TK.gulls.slice())tkGullGone(G);chime('step');say('Moomoo',["They're leaving! Ha! Tell ur friends!","…why are they all bowing."],()=>this.startBoss(),MM.root)}},
 // 4 ---- Sheikh Seagull
 startBoss(){const M=MS,p=TK.plan;this.stage(3);M.phase='talk';if(M.food==null||M.food<3)M.food=8;tkStack(M.food,2,0);for(const G of TK.gulls.slice())tkGullGone(G);tkBombsClear();if(TK.boss){tkDrop(TK.boss.g);tkDrop(TK.boss.stars);tkDrop(TK.boss.mark);tkDrop(TK.boss.ring)}
  const B=tkBossSpawn(),hold=()=>{if(MM.ready){MM.goal=null;MM.hold={x:p.c[0],z:p.c[1],face:Math.atan2(-p.u[0],-p.u[1])};MM.root.position.x=p.c[0];MM.root.position.z=p.c[1]}};hold();
  const fight=()=>{if(!this.mine())return;hold();B.g.visible=true;cbStart();CB.tool=tkSpat();CB.extraHit=null;CB.boss=B;mqHud('boss');$('mbn').textContent='Sheikh Seagull';tkBossGo(B);M.phase='boss';toast('Dodge the eggs. Swing when he dives at the tower!');
   CB.onKO=()=>{M.phase='talk';say('Moomoo',["Breathe. He's big, but he's still a seagull.","Eggs: keep moving. When he dives for the food, that's ur swing."],()=>{B.hp=B.hp0-B.stage*3;tkBombsClear();tkBossGo(B);cbLives();M.phase='boss'},MM.root)};
   CB.onBoss=()=>{M.phase='talk';tkBombsClear();mqHud(false);tkCbStop();const next=()=>{if(!this.mine())return;B.g.visible=false;tkStack(Math.max(3,M.food),2,1);chime('quest');this.startCross()};
    try{sceneGullPeace(next)}catch(e){dbgNote('gull peace',e);if(SC.on)scEnd();next()}}};
  try{sceneGullIntro(fight)}catch(e){dbgNote('gull intro',e);if(SC.on)scEnd();fight()}},
 bossTick(dt,t){const M=MS,B=TK.boss,P=her.position;if(!B)return;tkBombsTick(dt,P);$('mhb').style.width=Math.max(0,B.hp/B.hp0*100)+'%';
  mqCard(B.st==='dizzy'?"He's dizzy! Hit him!":B.st==='aim'||B.st==='dive'||B.st==='tug'?'He is diving at the tower. Swing!':B.st==='swoopAim'||B.st==='swoop'?'Swoop! Step out of the red line':`Dodge the eggs · food left ${M.food}`);
  if(M.food<=0&&B.st!=='lose'&&!B.gone){M.phase='talk';tkBombsClear();say('Moomoo',["He ate the lot. All of it. I'm holding two lattes and my feelings."],()=>say('The Cook',["Round two! Same again, on the house!"],()=>{M.food=8;tkStack(8);sfx('grab');B.hp=B.hp0-B.stage*3;tkBossGo(B);M.phase='boss'}),MM.root)}},
 // 5 ---- the cycle track
 startCross(){const M=MS,p=TK.plan,b=p.bench;this.stage(4);M.phase='cross';M.bellT=0;M.half=0;M.hits=0;MM.hold=null;MM.goal=null;if(TK.luq===0)tkStack(Math.max(3,TK.stackN||8),2,1);tkCbStop();
  if(!TK.bench){const bm=benchMesh();bm.position.set(b.x,groundAt(b.x,b.z),b.z);bm.rotation.y=b.face;mqAdd(bm,false);TK.bench=bm;tkTrack()}
  cbStart({armed:false});CB.onKO=null;CB.onHurt=()=>{M.hits++;const s=p.track.start;her.position.x=s[0];her.position.z=s[1];ps.vy=3;toast(['Sorry! SORRY!','"On ur left!" Too late.','Tring tring! Back to the kerb.','They do not brake. Ever.'][M.hits%4])};
  mqHud(false);mqGoal(b.x-Math.sin(b.face)*1.2,b.z-Math.cos(b.face)*1.2,'Our spot');toast('Cross the cycle track. Mind the bikes!')},
 crossTick(dt,t){const M=MS,p=TK.plan,b=p.bench,P=her.position;tkBikesTick(M,dt,t,P);mqCard('Cross the cycle track to the bench by the water');
  if(!driving&&Math.hypot(P.x-b.x,P.z-b.z)<2.6){M.phase='talk';mqNoGoal();tkCbStop();for(const k of TK.bikes)tkDrop(k.g);TK.bikes=[];
   const end=()=>{if(!this.mine())return;S.got.trucks_stage=0;save();mqWin()};try{sceneTruckPicnic(end)}catch(e){dbgNote('picnic scene',e);if(SC.on)scEnd();end()}}},
 tick(dt,t){const M=MS,p=TK.plan,P=her.position;if(!p||!TK.live)return;
  if(!driving){tkBump(P,.4);if(MM.ready&&!MM.hold)tkBump(MM.root.position,.35)}
  if(M.phase==='walk'){if(!driving&&Math.hypot(P.x-p.c[0],P.z-p.c[1])<p.R*.62+2)this.arrive()}
  else if(driving){mqCard('Hop out of the car first')}
  else if(M.phase==='catch')this.catchTick(dt,t);else if(M.phase==='chase')this.chaseTick(dt,t);else if(M.phase==='gulls')this.gullsTick(dt,t);else if(M.phase==='boss')this.bossTick(dt,t);else if(M.phase==='cross')this.crossTick(dt,t)}};
// ================= Scene: Sheikh Seagull lands on the Luqma Lab =================
function sceneGullIntro(done){const p=TK.plan,T3=TK.trucks[2],B=TK.boss;
 const fin=scnOnce(()=>{try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('gull intro done',e)}}),bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{hbInit();const face=Math.atan2(T3.x-p.c[0],T3.z-p.c[1]),F=scnFrame(p.c[0],p.c[1],face),D=Math.hypot(T3.x-p.c[0],T3.z-p.c[1]),hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},mm=scnMM(),roof=2.78;let flag={};
  const perch=y=>{B.x=T3.x;B.z=T3.z;B.y=y;B.face=face+Math.PI;B.g.visible=true;tkBossPlace(B);B.g.rotation.set(0,B.face,0)};
  const place=()=>{const h=F.pt(1,1.3),m=F.pt(-.5,0);hs.pin=h;hs.face=face;her.position.x=h[0];her.position.z=h[1];ps.face=face;her.rotation.y=face;if(mm){MM.goal=null;MM.hold={x:m[0],z:m[1],face};MM.root.position.x=m[0];MM.root.position.z=m[1];MM.face=face}};
  const camBoss=(k,cut)=>{const c=F.pt(2.2-.5*k,D-7+.6*k);scCam(c[0],F.y+2.1,c[1],T3.x,F.y+roof+1.5,T3.z,cut)};
  const steps=[
   {dur:.45,enter(){scnFade(true)},exit(){place();perch(18);scnFade(false);scnCam(F,2.4,1.7,-3.8,0,3,D,true)}},
   // 1 the little ones scatter; something big comes down on the roof
   {dur:3.4,enter(){flag={};scCap('Moomoo','Why did all the little ones just… leave?',2.2)},
    tick(k,dt,sec){scnCam(F,2.4-.5*k,1.7,-3.8,0,3+.7*k,D);B.y=18+(roof-18)*scnEase((k-.4)/.45);tkBossPlace(B);tkFlap(B.g,sec*14,.8);if(k>=.85&&!flag.l){flag.l=1;CB.shake=.5;sfx('thud')}}},
   // 2 close on him
   {dur:3.6,enter(){flag={};camBoss(0,true);tkSquawk(1);scCap('Sheikh Seagull','WHO has been bonking my nephews?',3)},tick(k,dt,sec){camBoss(k);tkFlap(B.g,sec*5,.3);B.g.rotation.x=Math.sin(sec*3)*.05}},
   // 3 the two of them
   {dur:4.4,enter(){flag={};scnCam(F,-.3,1.5,5.4,.25,1.25,.6,true);scnPose(hs,{RA:[-.12,.08,1],RF:[-.05,.12,1]});if(mm)scnPose(ms,{SP:[0,1,-.22],NK:[0,1,-.1]});scCap('Moomoo','He has a crown. Juju. He has a tiny CROWN.',2.2)},
    tick(k,dt,sec){scnCam(F,-.3,1.5,5.4-.4*k,.25,1.25,.6);if(sec>2.4&&!flag.a){flag.a=1;scCap('Juju',"Hi. We'd like to keep our fries, please.",1.9)}},exit(){scnPose(hs,null);scnPose(ms,null)}},
   // 4 he is not having it
   {dur:3.2,enter(){flag={};camBoss(1,true);scCap('Sheikh Seagull','The tower. Hand it over. This is MY island.',2.8)},tick(k,dt,sec){camBoss(1);tkFlap(B.g,sec*16,.9);if(k>.72&&!flag.s){flag.s=1;tkSquawk(1);CB.shake=.3}}}];
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);scPlay(scnSteps('gull intro',steps,bail),fin,()=>{});
 }catch(e){dbgNote('gull intro',e);fin()}}
// ================= Scene: one fry, for the road =================
function sceneGullPeace(done){const B=TK.boss,p=TK.plan,props=[];
 const fin=scnOnce(()=>{for(const o of props){try{o.parent&&o.parent.remove(o)}catch(e){}}try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('gull peace done',e)}}),bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{hbInit();let dx=her.position.x-B.x,dz=her.position.z-B.z,dl=Math.hypot(dx,dz)||1;if(!navOk(B.x+dx/dl*2.1,B.z+dz/dl*2.1)||dl<.2){dx=p.c[0]-B.x;dz=p.c[1]-B.z;dl=Math.hypot(dx,dz)||1}dx/=dl;dz/=dl;
  const face=Math.atan2(-dx,-dz),F=scnFrame(B.x+dx*2.1,B.z+dz*2.1,face),hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},mm=scnMM(),v=new THREE.Vector3(),bx0=B.x,bz0=B.z;let flag={};
  const fry=tkM('box',0xffd23f,.035,.16,.035);fry.visible=false;scene.add(fry);props.push(fry);MS.objs.push(fry);
  const beak=()=>v.set(B.x+Math.sin(B.face)*1.75,groundAt(B.x,B.z)+B.y+2.35,B.z+Math.cos(B.face)*1.75);
  const place=()=>{hs.pin=[F.x,F.z];hs.face=face;her.position.x=F.x;her.position.z=F.z;ps.face=face;her.rotation.y=face;if(mm){const m=F.pt(-1.2,-.3);MM.goal=null;MM.hold={x:m[0],z:m[1],face};MM.root.position.x=m[0];MM.root.position.z=m[1];MM.face=face}
   B.x=bx0;B.z=bz0;B.y=0;B.face=face+Math.PI;B.g.visible=true;B.g.scale.set(1,1,1);tkBossPlace(B);B.g.rotation.set(0,B.face,0);B.stars.visible=false};
  const cam=(k,cut)=>scnCam(F,4.8-.3*k,1.5,1.05,0,1.5,1.05,cut);
  const steps=[
   {dur:.45,enter(){scnFade(true)},exit(){place();scnFade(false);cam(0,true)}},
   {dur:3.6,enter(){scCap('Sheikh Seagull','…Fine. FINE. Nobody has ever hit me with a spatula before.',3.2)},tick(k,dt,sec){cam(k);B.g.rotation.z=Math.sin(sec*4)*.08;tkFlap(B.g,sec*3,.12)}},
   // she holds out a fry; he thinks about it; he takes it
   {dur:4.2,enter(){flag={};B.g.rotation.z=0;fry.visible=true;scnPose(hs,(t,dt,Bn,f)=>scnAim(Bn,f,'Right',beak(),.08));hs.after=Bn=>{if(!flag.eat){handPos(Bn,'Right',v);fry.position.copy(v);fry.position.y+=.07}};scCap('Juju','One fry. For the road.',2.2)},
    tick(k,dt,sec){cam(1);const hop=k>.45&&k<.62?Math.abs(Math.sin((k-.45)/.17*Math.PI)):0;if(k>.45){const e=scnEase((k-.45)/.17);B.x=bx0+dx*.45*e;B.z=bz0+dz*.45*e}B.y=hop*.4;tkBossPlace(B);B.g.rotation.x=k>.62?.25*Math.abs(Math.sin((k-.62)*22)):0;tkFlap(B.g,sec*4,.15);
     if(k>=.64&&!flag.eat){flag.eat=1;fry.visible=false;scnTone(240,.07,.06,'square');scnTone(200,.07,.06,'square',.12);scnPose(hs,null)}},exit(){hs.after=null;scnPose(hs,null);fry.visible=false;B.g.rotation.x=0}},
   // a bow, and off he goes
   {dur:4.4,enter(){flag={};scCap('Sheikh Seagull','The court is yours. Tonight.',2.2)},
    tick(k,dt,sec){scnCam(F,4.5,1.5+1.2*scnEase((k-.4)/.6),1.05,0,1.5+4*scnEase((k-.4)/.6),1.05+2*k);if(k<.38){B.g.rotation.x=.55*Math.sin(k/.38*Math.PI);tkFlap(B.g,sec*3,.12)}
     else{const e=(k-.38)/.62;B.g.rotation.x=-.3*e;B.y=e*e*17;B.x-=dx*dt*7;B.z-=dz*dt*7;tkBossPlace(B);tkFlap(B.g,sec*15,.85)}
     if(sec>2.7&&!flag.m){flag.m=1;scCap('Moomoo','Did we just make peace with a seagull?',1.7);if(mm)mmNod(.9)}}},
   // dessert
   {dur:3.2,enter(){flag={};B.g.visible=false;scnCam(F,2.8,1.6,-3,-.5,1.2,.4,true);scCap('Luqma Lab','For defending the court. Luqaimat, on the house, habibti!',2.9)},tick(k){if(k>.3&&!flag.l){flag.l=1;tkStack(TK.stackN,2,1);sfx('grab');chime('heart')}}}];
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);scPlay(scnSteps('gull peace',steps,bail),fin,()=>{});
 }catch(e){dbgNote('gull peace',e);fin()}}
// ================= Scene: the picnic on the bench by the water =================
function sceneTruckPicnic(done){const props=[];let F=null;
 const fin=scnOnce(()=>{for(const o of props){try{o.parent&&o.parent.remove(o)}catch(e){}}TK.free=0;
  try{if(F){const q=F.pt(SCN.SEAT_X,.8);her.position.x=q[0];her.position.z=q[1];ps.face=F.face}}catch(e){}try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('picnic done',e)}});
 const bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{hbInit();const b=TK.plan.bench,f=b.face;F=scnFrame(b.x,b.z,f);const hs={sit:0,pose:null,pw:0,ph:0},ms={sit:0,pose:null,pw:0},mm=scnMM(),v=new THREE.Vector3(),v2=new THREE.Vector3();let flag={},ph=0;
  const seatH=F.pt(SCN.SEAT_X,SCN.SEAT_Z),seatM=F.pt(-SCN.SEAT_X,SCN.SEAT_Z),sy=F.y+SCN.SEAT_Y,add=(m,l,y,fw)=>{const q=F.pt(l,fw);m.position.set(q[0],y,q[1]);scene.add(m);props.push(m);MS.objs.push(m);return m};
  const box=add(tkFood('fries'),0,sy+.16,-.02);box.rotation.y=f;box.scale.setScalar(1.1);
  const fry=add(tkM('box',0xffd23f,.03,.14,.03),0,sy+.3,0),fry2=add(tkM('box',0xffd23f,.03,.14,.03),0,sy+.3,0),fry3=add(tkM('box',0xffd23f,.03,.14,.03),0,sy+.3,0);fry.visible=fry2.visible=fry3.visible=false;
  const cupH=add(cupMesh(),.82,sy+.1,-.02),cupM=add(cupMesh(),-.82,sy+.1,-.02);
  const gl=add(tkGullMesh(.55),3,F.y,1.9);gl.visible=false;gl.rotation.y=f+Math.PI;
  const headOf=(Bn,out)=>{(Bn.Head||Bn.Neck||Bn.Hips).getWorldPosition(out);return out};
  // where his hand should end up when he feeds her: just in front of her mouth, on his side. She sits closer than his arm is long, so the
  // elbow has to bend by however much the target is inside his reach (a straight arm went over her head).
  const q1=new THREE.Vector3(),q2=new THREE.Vector3(),q3=new THREE.Vector3(),reach=(Bn,S,tgt,min)=>{const a=Bn[S+'Arm'],b=Bn[S+'ForeArm'],c=Bn[S+'Hand'];if(!a||!b||!c)return min;a.getWorldPosition(q1);b.getWorldPosition(q2);c.getWorldPosition(q3);
   const A=q1.distanceTo(q2)+q2.distanceTo(q3)+.06,L=q1.distanceTo(tgt);return L<A?Math.max(min,Math.min(1.2,Math.tan(Math.acos(Math.max(.25,L/A)))/1.41)):min},mouthOf=out=>{headOf(HB,out);out.y+=.03;out.x+=Math.sin(f)*.1+(seatM[0]-seatH[0])*.22;out.z+=Math.cos(f)*.1+(seatM[1]-seatH[1])*.22;return out};
  const place=()=>{hs.pin=seatH;hs.face=f;hs.sit=1;her.position.x=seatH[0];her.position.z=seatH[1];ps.face=f;her.rotation.y=f;if(mm){MM.goal=null;MM.hold={x:seatM[0],z:seatM[1],face:f};MM.root.position.x=seatM[0];MM.root.position.z=seatM[1];MM.face=f;ms.sit=1}
   TK.free=1;MM.carry2=0;if(TK.stack){const q=F.pt(-1.5,.05);TK.stack.position.set(q[0],F.y,q[1]);TK.stack.rotation.set(0,f,0);TK.stack.userData.tray.visible=false}};
  const camLake=(k,cut)=>scnCam(F,2.5-.3*k,1.6,2.5,0,.9,.1,cut),camClose=(k,cut)=>scnCam(F,.9-.2*k,1.35,2.2,0,1,.05,cut);
  const steps=[
   {dur:.45,enter(){scnFade(true)},exit(){place();scnFade(false);camLake(0,true)}},
   // 1 they made it
   {dur:3.8,enter(){flag={};scCap('Moomoo','Burgers. Fries. Saddle. The sea.',2)},tick(k,dt,sec){camLake(k);if(sec>2.1&&!flag.a){flag.a=1;scCap('Juju','And one very angry seagull.',1.6)}}},
   // 2 he feeds her a fry
   {dur:4.8,enter(){flag={};camClose(0,true);scCap('Moomoo','Open. Quality control.',1.9);scnPose(hs,{SP:[-.1,1,.06],NK:[-.28,1,.12]});
     if(mm){scnPose(ms,(t,dt,Bn,face)=>{if(flag.aim){mouthOf(v)}else{box.getWorldPosition(v);v.y+=.2}return scnAim(Bn,face,'Left',v,reach(Bn,'Left',v,.12))});ms.after=Bn=>{if(flag.aim&&!flag.eat){handPos(Bn,'Left',v2);fry.position.copy(v2);fry.position.y+=.06}}}},
    tick(k,dt,sec){camClose(k);if(k>.25&&!flag.aim){flag.aim=1;fry.visible=true;if(!mm){headOf(HB,v);fry.position.copy(v)}}
     if(k>.62&&!flag.eat){flag.eat=1;fry.visible=false;scnTone(240,.06,.06,'square');scnTone(200,.06,.06,'square',.1);scnPose(ms,null);if(A.Nod){A.Nod.reset().play();anim.nodT=.9}}
     if(k>.72&&!flag.c){flag.c=1;scCap('Juju','…Okay. Ten out of ten.',1.6)}},exit(){ms.after=null;scnPose(ms,null);scnPose(hs,null);fry.visible=false}},
   // 3 her turn: she offers him one, then eats it herself
   {dur:5.2,enter(){flag={};camClose(1,true);scCap('Juju','Your turn. Aaah…',1.7);fry2.visible=true;if(mm)scnPose(ms,{SP:[.12,1,.05],NK:[.3,1,.16]});
     scnPose(hs,(t,dt,Bn,face)=>{if(flag.back)return{RA:[-.2,-.1,.75],RF:[.3,.95,.25]};if(mm)headOf(MM.bones,v);else{const q=F.pt(-.4,.2);v.set(q[0],sy+.7,q[1])}v.y-=.05;return scnAim(Bn,face,'Right',v,reach(Bn,'Right',v,.1))});hs.after=Bn=>{if(!flag.eat){handPos(Bn,'Right',v2);fry2.position.copy(v2);fry2.position.y+=.06}}},
    tick(k,dt,sec){camClose(1);if(k>.46&&!flag.back){flag.back=1;scCap('Juju','Mine.',1.1)}if(k>.6&&!flag.eat){flag.eat=1;fry2.visible=false;scnTone(240,.06,.06,'square');scnTone(200,.06,.06,'square',.1)}
     if(k>.66&&!flag.c){flag.c=1;scnPose(hs,null);if(mm)scnPose(ms,t=>({NK:[.26*Math.sin(t*9),1,.1]}));scCap('Moomoo','Betrayal. On food truck night.',2)}},exit(){hs.after=null;scnPose(hs,null);scnPose(ms,null);fry2.visible=false}},
   // 4 the lattes
   {dur:3.8,enter(){flag={};ph=0;camLake(1,true);scCap('Moomoo','To Saddle. We saw it. We chased it.',2);const cl=()=>.12*Math.max(0,1-Math.abs(ph-.55)/.08),up=()=>scnEase(ph/.4);
     scnPose(hs,()=>({RA:[-.35-.25*cl(),-.5+.5*up(),.6],RF:[-.3-.3*cl(),.2+.6*up(),.5]}));hs.after=Bn=>{handPos(Bn,'Right',v2);cupH.position.copy(v2);cupH.position.y-=.02};
     if(mm){scnPose(ms,()=>({LA:[.35+.25*cl(),-.5+.5*up(),.6],LF:[.3+.3*cl(),.2+.6*up(),.5]}));ms.after=Bn=>{handPos(Bn,'Left',v2);cupM.position.copy(v2);cupM.position.y-=.02}}},
    tick(k){ph=k;camLake(1);if(k>=.55&&!flag.k){flag.k=1;scnTone(1568,.5,.06,'triangle');scnTone(2093,.6,.05,'triangle',.03);scCap(null,'Cheers.',1.4)}},
    exit(){hs.after=null;ms.after=null;scnPose(hs,null);scnPose(ms,null);let q=F.pt(.84,-.02);cupH.position.set(q[0],sy+.1,q[1]);q=F.pt(-.84,-.02);cupM.position.set(q[0],sy+.1,q[1])}},
   // 5 a very small visitor
   {dur:5.4,enter(){flag={};gl.visible=true;scnCam(F,-1.7,.5,3.6,.15,.8,.3,true);scCap('Small gull','…',1.2)},
    tick(k,dt,sec){scnCam(F,-1.7+.2*k,.5,3.6,.15,.8,.3);const hopIn=scnEase(k/.22),q=F.pt(3-2.6*hopIn,1.9);let y=k<.22?Math.abs(Math.sin(k/.22*Math.PI*3))*.25:0;
     if(k>.62&&k<.8)y=Math.abs(Math.sin((k-.62)/.18*Math.PI*2))*.3;if(k>.86){const e=(k-.86)/.14;y=e*e*6;q[0]+=Math.cos(f)*e*5;q[1]-=Math.sin(f)*e*5}
     gl.position.set(q[0],F.y+y,q[1]);tkFlap(gl,sec*(k>.86?18:4),k>.86?.8:.12);gl.rotation.set(0,f+Math.PI,k>.3&&k<.5?.3*Math.sin((k-.3)*30):0);
     if(k>.26&&!flag.a){flag.a=1;scCap('Moomoo','No. Absolutely not.',1.5)}
     if(k>.48&&!flag.t){flag.t=1;scnPose(hs,{RA:[-.1,.2,1],RF:[0,.45,.9]});handPos(HB,'Right',v);flag.from=v.clone();fry3.visible=true}
     if(flag.t&&!flag.got){const e=Math.min(1,(k-.48)/.13);fry3.position.lerpVectors(flag.from,gl.position,e);fry3.position.y+=Math.sin(e*Math.PI)*.8+.5*e;if(e>=1){flag.got=1;fry3.visible=false;scnTone(1300,.08,.05,'triangle');scnPose(hs,null);scCap('Juju',"He's a baby.",1.3)}}
     if(k>.8&&!flag.b){flag.b=1;scCap('Moomoo',"You're feeding the enemy.",1.5)}},exit(){gl.visible=false;fry3.visible=false;scnPose(hs,null)}},
   // 6 the photo
   {enter(){scnPose(hs,{SP:[-.14,1,0],NK:[-.2,1,.05]});if(mm)scnPose(ms,{LA:[.8,-.15,-.1],LF:[.9,-.1,.25],SP:[.1,1,0]});scnCam(F,0,1.15,3.1,0,.95,0,true);scCap('Moomoo','One for the wall. Smile.',2.4);
     hs.ph=0;const nx=()=>{if(hs.ph<2){hs.ph=2;scNext()}};try{takePhoto('Food trucks at Hudayriyat',nx)}catch(e){nx()}},
    tick(){scnCam(F,0,1.15,3.1,0,.95,0);const pn=document.body.classList.contains('panel');if(hs.ph===0&&pn)hs.ph=1;else if(hs.ph===1&&!pn){hs.ph=2;scNext()}}},
   // 7 and then just the water
   {dur:5.6,enter(){flag={};scnCam(F,0,1.75,-2.4,0,1.6,16,true);scnPose(hs,{SP:[-.16,1,0]});if(mm)scnPose(ms,{SP:[.16,1,0]})},
    tick(k,dt,sec){scnCam(F,0,1.75+.35*k,-2.4-.3*k,0,1.6+.4*k,16);if(sec>1&&!flag.a){flag.a=1;scCap('Moomoo','Same time next week?',1.8)}if(sec>3.1&&!flag.b){flag.b=1;scCap('Juju',"Only if the seagull's invited.",1.9);chime('heart')}}}];
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);scPlay(scnSteps('picnic scene',steps,bail),fin,()=>{if(document.body.classList.contains('panel'))closePanel();photoReq=null});
 }catch(e){dbgNote('picnic scene',e);fin()}}
