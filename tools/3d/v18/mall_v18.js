// ---------- v18 mall: Yas Mall, an indoor level built entirely by code, and the mission "Baba's Card" ----------
// 1 the spree: grab ten bags down the concourse before Baba's nap ends (runaway trolleys bite, shoppers get in the way,
// Moomoo carries the growing tower) · 2 boss: the Sale Rack charges in straight lines, dodge so it crashes, then whack it
// with the handbag · 3 cutscene: the till, the total, and Baba's phone going ding.
const MALL='yas_mall_in';const ML={W:9,L:84,AW:13,AL:112,bags:[],haz:[],stack:null,stackN:0};
{const _mi=mqInject;mqInject=function(){_mi();if(!GD||GD._mall)return;GD._mall=1;PLACES[MALL]={name:'Yas Mall',region:'gulf',interior:1};PPL_PEDLOC[MALL]=7;
  GD.quests=GD.quests.filter(q=>q.id!=='q_baba_card'&&q.id!=='q_baba_spree');for(const q of GD.quests)if(q.requiresQuests)q.requiresQuests=[...new Set(q.requiresQuests.map(r=>r==='q_baba_spree'||r==='q_baba_card'?'q_baba_spree3d':r))];
  if(S.done.includes('q_baba_spree')&&!S.done.includes('q_baba_spree3d'))S.done.push('q_baba_spree3d');if(S.active==='q_baba_card'||S.active==='q_baba_spree'){S.active=null;S.step=0}
  const at=GD.quests.findIndex(q=>q.id==='q_coffee_run3d');GD.quests.splice(at+1,0,{id:'q_baba_spree3d',title:"Baba's Card",giver:'baba',intro:"Habibti, take my card. Buy ONE sensible thing. I am going to have a little nap.",
   steps:[{type:'mission',target:'baba_spree',hint:'Shopping at Yas Mall'}],complete:"One. Sensible. Thing. …Fine. They are very nice socks.",rewardHearts:3,rewardCoins:30,rewardNpc:'baba'})}}
{const _bh=buildHome;buildHome=function(){if(LOC===MALL)return buildMall();_bh()}}
{const _tc=toggleCar;toggleCar=function(){if(LOC===MALL)return;_tc()}}
function bonesOf(root){const B={};root.traverse(o=>{if(o.isBone)B[o.name.replace(/^mixamorig:?/,'')]=o});return B}
function mallSolid(x0,z0,x1,z1,h){blds.push({r:[[x0,z0],[x1,z0],[x1,z1],[x0,z1]],bb:[x0,z0,x1,z1],h})}
function shopTex(name,bg,ink){const c=document.createElement('canvas');c.width=512;c.height=256;const x=c.getContext('2d');x.fillStyle='#fbf4ea';x.fillRect(0,0,512,256);
 x.fillStyle=bg;x.fillRect(0,0,512,66);x.fillStyle=ink||'#fff';x.font='700 42px Fredoka,system-ui,sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(name,256,35);
 const g=x.createLinearGradient(0,80,0,244);g.addColorStop(0,'#bfe3f2');g.addColorStop(1,'#e9f6fb');x.fillStyle=g;x.fillRect(28,82,456,160);x.strokeStyle='#5a4a42';x.lineWidth=6;x.strokeRect(28,82,456,160);
 const cols=['#ff4f93','#3d8bfd','#ffc23f','#2ec4b6','#c77dff','#ff6f61'];for(let i=0;i<5;i++){const px=74+i*91,c2=cols[(i+name.length)%6];x.fillStyle='#5a4a42';x.beginPath();x.arc(px,112,9,0,7);x.fill();
  x.fillStyle=c2;x.beginPath();x.moveTo(px-12,126);x.lineTo(px+12,126);x.lineTo(px+26,216);x.lineTo(px-26,216);x.closePath();x.fill()}
 x.fillStyle='#5a4a42';x.fillRect(236,150,40,92);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t}
const SHOPS=['Too Many Dresses','Shoes Shoes Shoes','Another Bag','Oud Mood','Sparkle','Just Looking','Size 38?','Karak & Co','Glow Up','Tiny Expensive Things','Heels on Wheels','Abaya Avenue','Scarves, Mostly','Returns (Closed)'];
function buildMall(){clearCity();const {W,L,AW,AL}=ML;
 CITY={spawn:[0,8],pois:[],buildings:[],roadLines:[],footLines:[[[-3.2,12],[-3.2,78]],[[3.2,78],[3.2,12]],[[-6.2,18],[-6.2,72]],[[6.2,72],[6.2,18]]],land:[]};water.visible=false;car.visible=false;
 lands=[{p:[[[-W,0],[W,0],[W,L],[AW,L],[AW,AL],[-AW,AL],[-AW,L],[-W,L]]],bb:[-AW,0,AW,AL]},{p:[[[40,40],[52,40],[52,52],[40,52]]],bb:[40,40,52,52]}];
 const add=(m,x,y,z)=>{m.position.set(x,y,z);cityGroup.add(m);return m},bx=(w,h,d,c,x,y,z,o)=>add(new THREE.Mesh(new THREE.BoxGeometry(w,h,d),toonMat(c,o)),x,y,z);
 // floor: big warm checker tiles
 const fc=document.createElement('canvas');fc.width=fc.height=128;const fx=fc.getContext('2d');fx.fillStyle='#f6ecdc';fx.fillRect(0,0,128,128);fx.fillStyle='#ead6ba';fx.fillRect(0,0,64,64);fx.fillRect(64,64,64,64);
 const ft=new THREE.CanvasTexture(fc);ft.colorSpace=THREE.SRGBColorSpace;ft.wrapS=ft.wrapT=THREE.RepeatWrapping;ft.repeat.set(AW/2,AL/4);
 const floor=add(new THREE.Mesh(new THREE.PlaneGeometry(AW*2,AL).rotateX(-Math.PI/2),toonMat(0xffffff,{map:ft})),0,.005,AL/2);floor.receiveShadow=true;
 bx(200,1,260,0xcbb89a,0,-.52,AL/2);
 const wall=(x0,z0,x1,z1,c=0xf3e7d6,out)=>{bx(x1-x0,6.5,z1-z0,c,(x0+x1)/2,3.25,(z0+z1)/2);const o=out||[0,0];mallSolid(x0+Math.min(0,o[0]),z0+Math.min(0,o[1]),x1+Math.max(0,o[0]),z1+Math.max(0,o[1]),6.5)};
 wall(-W-1,0,-W,L-1,undefined,[-14,0]);wall(W,0,W+1,L-1,undefined,[14,0]);wall(-W-1,-1,W+1,0,undefined,[0,-14]);wall(-AW-1,L-1,-W,L);wall(W,L-1,AW+1,L);wall(-AW-1,L,-AW,AL,undefined,[-14,0]);wall(AW,L,AW+1,AL,undefined,[14,0]);wall(-AW-1,AL,AW+1,AL+1,0xe9d8c2,[0,14]);
 // shopfronts: one painted panel each, seven a side
 const bgs=['#ff4f93','#3d8bfd','#2ec4b6','#c77dff','#ff6f61','#f0a02a','#3aa76d'];
 for(let s=-1;s<=1;s+=2)for(let i=0;i<7;i++){const k=i+(s>0?7:0),p=new THREE.Mesh(new THREE.PlaneGeometry(11,5.4),new THREE.MeshBasicMaterial({map:shopTex(SHOPS[k],bgs[(i+(s>0?3:0))%7])}));p.rotation.y=-s*Math.PI/2;add(p,s*(W-.03),2.75,6+i*12)}
 // planters and kiosk carts down the middle
 for(const z of[16,44,72]){const pot=add(tMesh(new THREE.CylinderGeometry(.9,.7,.7,18),0xe8ded0),0,.35,z),b=add(tMesh(new THREE.SphereGeometry(.85,14,10),0x5fbf6a),0,1.2,z);b.scale.y=.8;pot.castShadow=b.castShadow=false;mallSolid(-.85,z-.85,.85,z+.85,1.8)}
 for(const z of[30,58]){const c=add(tMesh(new THREE.BoxGeometry(2.2,1.1,1.3),z===30?0xffc23f:0x2ec4b6),0,.55,z),a=add(tMesh(new THREE.BoxGeometry(2.6,.12,1.7),0xffffff),0,2.2,z);c.castShadow=a.castShadow=false;
  for(const sx of[-1,1])bx(.06,1.1,.06,0x5a4a42,sx*1.05,1.65,z);mallSolid(-1.15,z-.7,1.15,z+.7,2.3)}
 // atrium: four pillars, the till at the far end
 for(const [x,z] of[[-6,90],[6,90],[-6,104],[6,104]]){const p=add(tMesh(new THREE.CylinderGeometry(.7,.7,6.5,18),0xf0c9a4),x,3.25,z);p.castShadow=false;mallSolid(x-.65,z-.65,x+.65,z+.65,6.5)}
 bx(5,1.05,1.1,0x6b4f3a,0,.525,109.5);bx(5.1,.08,1.2,0xfff1e0,0,1.09,109.5);mallSolid(-2.5,108.95,2.5,110.05,1.1);
 {const sg=new THREE.Mesh(new THREE.PlaneGeometry(3.2,.8),new THREE.MeshBasicMaterial({map:labelTex('PAY HERE','#ff4f93')}));sg.rotation.y=Math.PI;add(sg,0,4,AL-.04)}
 // Baba's garden (only ever seen in the cutscene): a patch of grass far outside the mall
 {const gr=add(new THREE.Mesh(new THREE.CircleGeometry(6,24).rotateX(-Math.PI/2),toonMat(0x86c659)),46,.01,46);gr.receiveShadow=true;const ch=add(tMesh(new THREE.BoxGeometry(.6,.45,.6),0xb9824f),45.2,.225,46.6);add(tMesh(new THREE.BoxGeometry(.6,.6,.08),0xb9824f),45.2,.7,46.9);
  add(tMesh(new THREE.CylinderGeometry(.35,.3,.55,14),0xffffff),46.6,.28,46.5);add(tMesh(new THREE.SphereGeometry(.13,10,8),0xff6f61),46.6,.66,46.5);bx(3,2.6,.3,0xf3e7d6,46,1.3,48.2);add(tMesh(new THREE.SphereGeometry(1,12,10),0x5fbf6a),48.6,1,47.6)}
 her.position.set(0,0,8);her.visible=true;driving=false;ps.face=0;yaw=Math.PI;camDist=Math.min(Math.max(camDist,4.5),6.5)}
// ---- props ----
function bagMesh(c){const g=new THREE.Group(),b=tMesh(new THREE.BoxGeometry(.4,.34,.17),c);b.position.y=.17;g.add(b);for(const sz of[-1,1]){const h=new THREE.Mesh(new THREE.TorusGeometry(.1,.012,5,12,Math.PI),toonMat(0x5a4a42));h.position.set(0,.34,sz*.06);g.add(h)}return g}
const BAGC=[0xff4f93,0x3d8bfd,0xffc23f,0x2ec4b6,0xc77dff,0xff6f61,0xffffff,0x3aa76d];
function mallBags(){for(const b of ML.bags)b.g.parent&&b.g.parent.remove(b.g);ML.bags=[];
 for(let i=0;i<12;i++){const high=i>=10,s=i%2?1:-1,x=high?0:s*6.9,z=high?(i===10?30:58):9+i*7.3,y=high?2.8:1.0,g=new THREE.Group();
  if(!high){const p=tMesh(new THREE.CylinderGeometry(.34,.4,.78,14),0xffffff);p.position.y=.39;p.castShadow=false;g.add(p)}
  const bag=bagMesh(BAGC[i%8]);bag.scale.setScalar(1.3);bag.position.y=y-.2;g.add(bag);const ring=new THREE.Mesh(new THREE.TorusGeometry(.5,.03,8,28).rotateX(Math.PI/2),new THREE.MeshBasicMaterial({color:0xffd36b}));ring.position.y=y+.02;g.add(ring);
  g.position.set(x,0,z);mqAdd(g);ML.bags.push({g,bag,ring,x,z,y,high})}}
function trolleyMesh(){const g=new THREE.Group(),b=tMesh(new THREE.BoxGeometry(.7,.45,1),0xc9d3df);b.position.y=.62;g.add(b);const h=tMesh(new THREE.BoxGeometry(.7,.06,.06),0xff4f5e);h.position.set(0,.98,-.55);g.add(h);
 const dark=new THREE.MeshBasicMaterial({color:0x1c1410}),white=new THREE.MeshBasicMaterial({color:0xffffff});
 for(const sx of[-1,1]){for(const sz of[-1,1]){const w=tMesh(new THREE.SphereGeometry(.09,8,6),0x22242a);w.position.set(sx*.3,.09,sz*.4);g.add(w)}
  const e=new THREE.Mesh(new THREE.SphereGeometry(.09,10,8),white);e.position.set(sx*.16,.7,.5);g.add(e);const p=new THREE.Mesh(new THREE.SphereGeometry(.045,8,6),dark);p.position.set(sx*.16,.69,.575);g.add(p);
  const br=new THREE.Mesh(new THREE.BoxGeometry(.16,.03,.03),dark);br.position.set(sx*.16,.82,.52);br.rotation.z=sx*.5;g.add(br)}
 const m=new THREE.Mesh(new THREE.BoxGeometry(.3,.05,.03),dark);m.position.set(0,.52,.51);g.add(m);return g}
function mallHaz(){for(const h of ML.haz)h.g.parent&&h.g.parent.remove(h.g);ML.haz=[];[23,37,51,65,79].forEach((z,i)=>{const g=trolleyMesh();mqAdd(g);ML.haz.push({g,z,x:0,ph:i*1.7,spd:.85+i*.09,stun:0,cd:0})})}
// the tower of bags Moomoo carries
function mallStack(n){if(!ML.stack){ML.stack=new THREE.Group();scene.add(ML.stack);for(let i=0;i<12;i++){const b=bagMesh(BAGC[i%8]);b.position.y=i*.36;b.rotation.y=(i%3-1)*.25;ML.stack.add(b)}}
 ML.stackN=n;ML.stack.children.forEach((b,i)=>b.visible=i<n);MM.carry2=n>0&&MM.ready?1:0}
function mallStackTick(t){const s=ML.stack;if(!s)return;if(!ML.stackN||!MM.ready||!MM.root.visible||ML.stackFree){if(!ML.stackFree)s.visible=false;return}s.visible=true;
 handPos(MM.bones,'Left',_cp.a);handPos(MM.bones,'Right',_cp.b);s.position.copy(_cp.a).add(_cp.b).multiplyScalar(.5);s.position.y-=.05;s.rotation.set(Math.sin(t*5)*.02*MM.speed,MM.face,Math.sin(t*4.3)*.025*(1+MM.speed))}
// ---- the Sale Rack ----
function rackMesh(){const g=new THREE.Group(),steel=0xb9c0cc,base=tMesh(new THREE.BoxGeometry(2.6,.12,.7),0x4a4f5c);base.position.y=.22;g.add(base);
 for(const sx of[-1,1]){const p=tMesh(new THREE.CylinderGeometry(.05,.05,2,8),steel);p.position.set(sx*1.2,1.25,0);g.add(p);for(const sz of[-1,1]){const w=tMesh(new THREE.SphereGeometry(.11,10,8),0x22242a);w.position.set(sx*1.15,.11,sz*.3);g.add(w)}}
 const bar=tMesh(new THREE.CylinderGeometry(.05,.05,2.5,8),steel);bar.rotation.z=Math.PI/2;bar.position.y=2.2;g.add(bar);g.userData.dress=[];
 BAGC.slice(0,6).forEach((c,i)=>{const dg=new THREE.ConeGeometry(.34,1.3,4);dg.rotateY(Math.PI/4);const d=tMesh(dg,c);d.scale.z=.4;d.position.set(-1+i*.4,1.5,0);g.add(d);g.userData.dress.push(d)});
 const sign=new THREE.Mesh(new THREE.BoxGeometry(1.7,.7,.1),new THREE.MeshBasicMaterial({map:labelTex('SALE 90%','#e23b3b')}));sign.position.y=2.75;g.add(sign);
 const dark=new THREE.MeshBasicMaterial({color:0x1c1410}),white=new THREE.MeshBasicMaterial({color:0xffffff});
 for(const sx of[-1,1]){const e=new THREE.Mesh(new THREE.SphereGeometry(.13,12,10),white);e.position.set(sx*.3,3.25,.06);g.add(e);const p=new THREE.Mesh(new THREE.SphereGeometry(.065,10,8),dark);p.position.set(sx*.3,3.24,.17);g.add(p);
  const b=new THREE.Mesh(new THREE.BoxGeometry(.3,.05,.05),dark);b.position.set(sx*.32,3.44,.1);b.rotation.z=sx*.5;g.add(b)}
 return g}
function rackSpawn(x,z,R){cbInit();const g=rackMesh(),B={g,x,z,ax:x,az:z-2,AR:R,y:0,hp:9,hp0:9,stage:0,st:'idle',t:0,face:Math.PI,dir:0,run:0,gone:false,rad:1.35,aimT:1.3,second:false,mmHit:false,tickFn:rackTick,hitFn:rackHit,name:'The Sale Rack'};
 CB.root.add(g);B.stars=new THREE.Group();for(let i=0;i<3;i++){const s=new THREE.Mesh(new THREE.OctahedronGeometry(.16,0),new THREE.MeshBasicMaterial({color:0xffd23f}));s.position.set(Math.cos(i*2.094)*.9,0,Math.sin(i*2.094)*.9);B.stars.add(s)}B.stars.visible=false;CB.root.add(B.stars);
 B.mark=new THREE.Mesh(new THREE.PlaneGeometry(1.5,9).rotateX(-Math.PI/2).translate(0,0,5.5),new THREE.MeshBasicMaterial({color:0xff3b3b,transparent:true,opacity:.4,depthWrite:false}));B.mark.visible=false;CB.root.add(B.mark);
 g.position.set(x,0,z);g.rotation.y=B.face;CB.boss=B;return B}
function rackGo(){const B=CB.boss;if(B){B.st='aim';B.t=0;B.aimT=1.3}}
function rackHit(who){const B=CB.boss;if(!B||B.gone||B.st==='lose'||B.st==='pop')return;
 if(B.st!=='dizzy'){if(who!=='mm'){sfx('boing');cbTip('rack','Make it crash first, then hit it!',4)}return}
 if(who==='mm'){if(B.mmHit)return;B.mmHit=true}
 B.hp--;sfx('bonk');CB.shake=.22;B.pulse=.25;_hv.set(B.x,1.6,B.z);splash(_hv,12,BAGC[B.hp%6],1.5);
 if(B.hp<=0){B.st='lose';B.t=0;B.stars.visible=false;sfx('pop')}
 else if(B.hp===6||B.hp===3){B.stage++;B.st='pop';B.t=0;B.stars.visible=false;sfx('pop');toast(B.stage===1?'It is losing its stock!':'Almost sold out!');for(let i=0;i<2;i++){const d=B.g.userData.dress.find(d=>d.visible);if(d)d.visible=false}}}
function rackTick(B,dt,t,P){B.t+=dt;const toP=Math.atan2(P.x-B.x,P.z-B.z),g=B.g;let rz=0,sy=1;
 if(B.st==='idle'){B.face=angLerp(B.face,toP,dt*2)}
 else if(B.st==='aim'){B.face=angLerp(B.face,toP,dt*6);rz=Math.sin(t*38)*.04;B.mark.visible=true;B.mark.position.set(B.x,.06,B.z);B.mark.rotation.y=B.face;B.mark.material.opacity=.25+.25*Math.abs(Math.sin(t*10));
  if(B.t>=B.aimT){B.dir=B.face;B.st='charge';B.t=0;B.run=0;B.mark.visible=false;sfx('swing')}}
 else if(B.st==='charge'){const v=12.5+B.stage*1.5,sx=Math.sin(B.dir),sz=Math.cos(B.dir),nx=B.x+sx*v*dt,nz=B.z+sz*v*dt;
  if(B.run<24&&navOk(nx+sx*1.1,nz+sz*1.1)&&navOk(nx,nz)){B.x=nx;B.z=nz;B.run+=v*dt;rz=.1;if(!driving&&Math.hypot(P.x-B.x,P.z-B.z)<B.rad+.45&&P.y<1.6)cbHurt(B.x-sx,B.z-sz,10)}
  else{CB.shake=.4;sfx('thud');_hv.set(B.x,1.5,B.z);splash(_hv,14,BAGC[(Math.random()*6)|0],1.5);
   const n=6+B.stage*2;for(let i=0;i<n;i++){const a=B.dir+Math.PI+(i-(n-1)/2)*.42,hg=new THREE.Mesh(new THREE.BoxGeometry(.4,.06,.2),new THREE.MeshBasicMaterial({color:BAGC[i%6]}));CB.root.add(hg);CB.shots.push({g:hg,x:B.x,z:B.z,vx:Math.sin(a)*6,vz:Math.cos(a)*6,life:1.5})}
   if(B.stage>=2&&!B.second){B.second=true;B.st='aim';B.aimT=.6;B.t=0}else{B.second=false;B.st='dizzy';B.t=0;B.mmHit=false;cbTip('rdizzy','It crashed! Hit it!',3)}}}
 else if(B.st==='dizzy'){rz=Math.sin(t*9)*.12;B.stars.visible=true;B.stars.position.set(B.x,3.7,B.z);B.stars.rotation.y=t*4;if(B.t>3.6-B.stage*.3){B.stars.visible=false;B.st='aim';B.aimT=1.25-B.stage*.2;B.t=0}}
 else if(B.st==='pop'){B.face+=dt*16;if(B.t>.7){B.st='aim';B.aimT=1.1;B.t=0}}
 else if(B.st==='lose'){const k=Math.min(1,B.t/1.5);B.face+=dt*20*(1-k);rz=k*1.5;sy=1-k*.5;if(k>=1&&!B.gone){B.gone=true;B.mark.visible=false;_hv.set(B.x,1,B.z);for(let i=0;i<4;i++)splash(_hv,10,BAGC[i],1.6);g.visible=false;CB.onBoss&&CB.onBoss();return}}
 if(B.pulse>0){B.pulse-=dt;sy*=1+B.pulse}
 g.position.set(B.x,0,B.z);g.rotation.set(0,B.face,rz);g.scale.set(1,sy,1);
 if(!driving&&B.st!=='charge'&&B.st!=='lose'){const dx=P.x-B.x,dz=P.z-B.z,d=Math.hypot(dx,dz)||.01,m=B.rad+.3;if(d<m){P.x=B.x+dx/d*m;P.z=B.z+dz/d*m}}}
// ================= Mission: Baba's Card =================
MISSIONS.baba_spree={
 stage(n){S.got.spree_stage=n;save()},
 mine(){return MS.on&&MS.id==='baba_spree'},
 enter(){const M=MS;M.phase='';mqHud(false);mallStack(0);
  if(LOC!==MALL){mqCard('Off to Yas Mall…');const go=()=>{if(!this.mine()||LOC===MALL)return;if(dlg||SC.on){setTimeout(go,600);return}travel(MALL)};setTimeout(go,1100);return}
  ps.face=0;yaw=Math.PI;const st=S.got.spree_stage||0;mqCard("Baba's Card");
  setTimeout(()=>{if(!this.mine()||MS.phase)return;
   if(st===0)say('Moomoo',["Okay. Baba said ONE sensible thing.","He also said he's having a nap. How long is a nap? Eighty seconds?","Grab ten bags before he wakes up. I'll carry. Mind the trolleys, they bite."],()=>this.startSpree(),MM.root);
   else if(st===1)this.startBoss();else this.toTill()},800)},
 // 1 ---- the spree
 startSpree(){const M=MS;M.phase='spree';M.bags=0;M.need=10;M.time=M.tmax=80;M.bumpCD=0;cbStart();CB.tool=CB.hbag;mqHud('bar');$('mbn').textContent="Baba's nap";mallBags();mallHaz();mallStack(0);mqGoal(0,10,'Bags',true);
  CB.onHurt=()=>{M.time-=6;toast('Ow! −6 seconds')};
  CB.extraHit=(px,pz,face,reach)=>{let any=false;for(const h of ML.haz){const dx=h.x-px,dz=h.z-pz,d=Math.hypot(dx,dz)||.01;if(d<reach+.3&&(d<1||(dx*Math.sin(face)+dz*Math.cos(face))/d>.1)){h.stun=4.5;sfx('bonk');_hv.set(h.x,.8,h.z);splash(_hv,6,0xc9d3df,.8);any=true}}return any};
  toast(mobile?'Grab 10 bags! Hit whacks the trolleys':'Grab 10 bags! F whacks the trolleys')},
 // 2 ---- the Sale Rack
 startBoss(){const M=MS;this.stage(1);M.phase='bossWalk';for(const b of ML.bags)b.g.parent&&b.g.parent.remove(b.g);for(const h of ML.haz)h.g.parent&&h.g.parent.remove(h.g);ML.bags=[];ML.haz=[];
  cbStart();CB.tool=CB.hbag;mqHud('fight');mallStack(10);rackSpawn(0,101,10);mqGoal(0,95,'Flash sale',true);mqCard('Something is rattling in the atrium…');
  CB.onKO=()=>{M.phase='talk';say('Moomoo',["Breathe. I'm holding ten bags, I can't help much.","Stand in front of a pillar, step aside at the last second. Then hit it."],()=>{const B=CB.boss;if(B){B.hp=B.hp0-B.stage*3;B.x=B.ax;B.z=B.az+4;B.st='aim';B.t=0;B.aimT=1.6;B.second=false;B.stars.visible=false;for(const s of CB.shots)CB.root.remove(s.g);CB.shots=[]}her.position.x=0;her.position.z=87;cbLives();M.phase='boss'},MM.root)};
  CB.onBoss=()=>{M.phase='talk';mqNoGoal();say('The Sale Rack',["Ninety… percent… off…"],()=>say('Moomoo',["It dropped a bag. No. THE bag. Four thousand two hundred dirhams.","Baba did say one sensible thing. A bag is sensible. You put things in it."],()=>{chime('quest');this.stage(2);this.toTill()},MM.root))}},
 toTill(){const M=MS;M.phase='till';mqHud(false);cbStop();mallStack(11);mqGoal(0,107.4,'Pay here');mqCard('Take it all to the till')},
 tick(dt,t){const M=MS,P=her.position;
  if(M.phase==='spree'){M.time-=dt;let near=null,nd=1e9;
   for(const b of ML.bags.slice()){b.bag.rotation.y+=dt*1.6;b.bag.position.y=b.y-.2+Math.sin(t*2.4+b.z)*.06;const d=Math.hypot(P.x-b.x,P.z-b.z);if(d<nd){nd=d;near=b}
    if(d<(b.high?1.7:1.2)&&Math.abs(P.y+.9-b.y)<1.25){b.g.parent&&b.g.parent.remove(b.g);ML.bags=ML.bags.filter(x=>x!==b);M.bags++;sfx('grab');mallStack(M.bags);toast(b.high?'Got the high one!':`Bag ${M.bags}!`)}}
   for(const h of ML.haz){if(h.stun>0){h.stun-=dt;h.g.rotation.y+=dt*9;h.g.position.y=Math.abs(Math.sin(h.stun*6))*.15}else{const px=h.x;h.ph+=dt*h.spd;h.x=Math.sin(h.ph)*6.6;h.g.rotation.y=h.x>px?Math.PI/2:-Math.PI/2;h.g.position.y=0;h.cd-=dt;
     if(h.cd<=0&&Math.hypot(P.x-h.x,P.z-h.z)<1&&P.y<.6){if(cbHurt(h.x,h.z,7))h.cd=1.2}}h.g.position.x=h.x;h.g.position.z=h.z}
   M.bumpCD-=dt;if(M.bumpCD<=0)for(const g of PPL.peds){if(g.visible&&Math.hypot(g.position.x-P.x,g.position.z-P.z)<.8){M.time-=2;M.bumpCD=1.5;toast('Sorry! −2 seconds');break}}
   if(near&&markers[0]){markers[0].position.set(near.x,0,near.z);markers[0].userData.label=near.high?'Bag (jump!)':'Bag'}
   $('mhb').style.width=Math.max(0,M.time/M.tmax*100)+'%';mqCard(`Bags ${M.bags}/${M.need} · ${Math.max(0,Math.ceil(M.time))}s until Baba wakes up`);
   if(M.bags>=M.need){M.phase='talk';chime('step');mqHud(false);say('Moomoo',["Ten! I can't see anything. Am I holding ten bags?","Wait. Why is that announcement so loud. 'FLASH SALE, ATRIUM'?","Juju. The racks are MOVING."],()=>this.startBoss(),MM.root)}
   else if(M.time<=0){M.phase='talk';mqHud(false);cbStop();say('Baba',["*phone* Jasmin? Where is my card?","…never mind. Zzzz."],()=>say('Moomoo',["He went back to sleep. Again! From the top."],()=>this.startSpree(),MM.root),null)}}
  else if(M.phase==='bossWalk'){if(P.z>86.5){M.phase='talk';say('The Sale Rack',["FLASH SALE! EVERYTHING MUST GO!","INCLUDING YOU!"],()=>{mqHud('boss');$('mbn').textContent='Sale Rack';rackGo();M.phase='boss';toast('Dodge! Make it crash into something')},CB.boss&&CB.boss.g)}}
  else if(M.phase==='boss'){const B=CB.boss;if(B){if(markers[0])markers[0].position.set(B.x,0,B.z);$('mhb').style.width=Math.max(0,B.hp/B.hp0*100)+'%';mqCard(B.st==='dizzy'?'It crashed! Hit it!':'Dodge the charge so it crashes')}}
  else if(M.phase==='till'){if(Math.hypot(P.x,P.z-107.4)<2){M.phase='talk';mqNoGoal();const end=()=>{S.got.spree_stage=0;save();mallStack(0);
     say('Baba',["*phone* Jasmin. JASMIN. Four thousand nine hundred and ninety-nine dirhams?!","I said ONE sensible thing!"],()=>say('Moomoo',["We got you socks, Baba."],()=>mqWin(),MM.root),null)};
    try{sceneTill(end)}catch(e){dbgNote('till scene',e);if(SC.on)scEnd();end()}}}}};
{const _pt=poseTick;poseTick=function(dt,t){_pt(dt,t);mallStackTick(t)}}
// ================= Scene: the till, the total, and Baba's phone =================
function sceneTill(done){const props=[];let baba=null,cash=null;
 const fin=scnOnce(()=>{for(const o of props){try{o.parent&&o.parent.remove(o)}catch(e){}}ML.stackFree=0;try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('till done',e)}});
 const bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{hbInit();const F=scnFrame(0,108.1,0),hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},mm=scnMM();let flag={},bB=null;
  const add=(m,x,y,z)=>{m.position.set(x,y,z);scene.add(m);props.push(m);return m};
  // the register and its screen
  add(tMesh(new THREE.BoxGeometry(.5,.34,.4),0x33343c),-1.3,1.3,109.5);const sc=document.createElement('canvas');sc.width=256;sc.height=96;const sx=sc.getContext('2d'),st=new THREE.CanvasTexture(sc);st.colorSpace=THREE.SRGBColorSpace;
  const show=(txt,bg)=>{sx.fillStyle=bg||'#10231a';sx.fillRect(0,0,256,96);sx.fillStyle=bg?'#fff':'#6dffa8';sx.font='700 40px ui-monospace,monospace';sx.textAlign='center';sx.textBaseline='middle';sx.fillText(txt,128,50);st.needsUpdate=true};show('AED 0');
  const scr=add(new THREE.Mesh(new THREE.PlaneGeometry(.9,.34),new THREE.MeshBasicMaterial({map:st})),-1.3,1.75,109.3);scr.rotation.y=Math.PI;
  const pile=[];for(let i=0;i<10;i++){const b=bagMesh(BAGC[i%8]);pile.push(add(b,-.2+(i%5)*.42,1.13+((i/5)|0)*.36,109.5));b.rotation.y=(i%3-1)*.3}
  try{cash=pplMake(pplRandLook(Math.random,'gulf'),'cashier:'+((Math.random()*3)|0));if(cash){cash.position.set(.4,0,110.7);cash.rotation.y=Math.PI;cityGroup.add(cash)}}catch(e){}
  try{baba=personV16(npcById('baba'));if(baba){baba.userData.dom&&baba.userData.dom.remove();baba.userData.dom=null;baba.position.set(46,0,45.6);baba.rotation.y=Math.PI;cityGroup.add(baba);bB=bonesOf(baba)}}catch(e){}
  const place=()=>{hs.pin=[.7,108.1];hs.face=0;her.position.x=.7;her.position.z=108.1;ps.face=0;if(mm){MM.goal=null;MM.hold={x:-.9,z:108.2,face:0};MM.root.position.x=-.9;MM.root.position.z=108.2;MM.face=0}mallStack(0)};
  const camWide=(k,cut)=>scCam(4.6-.6*k,1.9,105.6,0,1.15,109.3,cut);
  const steps=[
   {dur:.45,enter(){scnFade(true)},exit(){place();scnFade(false);camWide(0,true)}},
   // 1 at the till
   {dur:3,enter(){scCap('Cashier','Did you find everything alright?',2.4)},tick(k,dt,sec){camWide(k);if(sec>1.7&&!flag.a){flag.a=1;scCap('Moomoo','She found EVERYTHING.',2)}}},
   // 2 the total climbs
   {dur:5.2,enter(){flag={};scCam(-.2,1.95,107.9,-1.25,1.7,109.4,true)},tick(k,dt,sec){const n=Math.min(10,Math.floor(k/.8*10));pile.forEach((b,i)=>b.visible=i>=n);const tot=Math.round(4999*scnEase(Math.min(1,k/.8)));show('AED '+tot.toLocaleString('en'));
     if(((sec*6)|0)!==(((sec-dt)*6)|0)&&k<.8)scnTone(1200+n*60,.06,.04,'square');if(k>=.84&&!flag.b){flag.b=1;scCap('Cashier',"That's 4,999. The limit on this card is… 5,000.",2.6)}}},
   // 3 tap
   {dur:2.8,enter(){flag={};camWide(1,true);scnPose(hs,{RA:[-.2,-.3,.9],RF:[.05,.1,1]})},tick(k){if(k>=.4&&!flag.t){flag.t=1;scnTone(1568,.15,.06,'square');scnTone(2093,.3,.06,'square',.15);show('APPROVED','#1f9d55');scCap('Juju','One dirham to spare. Sensible.',2)}},exit(){scnPose(hs,null)}},
   // 4 meanwhile, in Baba's garden
   {dur:6,enter(){flag={};scCam(46.9,1.55,42.6,46,1.35,45.6,true);scCap(null,'Meanwhile, at Baba\'s…',1.6);
     if(bB)ACT.extra.push((t,dt)=>{const u=flag.up?1:0,ph=flag.ph?1:0;if(u)poseApply(bB,Math.PI,POSES.cheer,1);else if(ph)poseApply(bB,Math.PI,{RA:[-.2,-.35,.9],RF:[.2,.75,.6],NK:[0,.8,.6]},1)})},
    tick(k,dt,sec){scCam(46.9-.5*k,1.55,42.6+.9*k,46,1.4,45.6);
     if(sec>=1.3&&!flag.d1){flag.d1=1;scnTone(1760,.12,.07,'sine');scnTone(2217,.25,.07,'sine',.12);flag.ph=1;scCap("Baba's phone",'Yas Mall · AED 4,999.00',2.2)}
     if(sec>=3.6&&!flag.up){flag.up=1;CB.shake=.5;sfx('thud');scCap('Baba','FOUR THOUSAND— JASMIIIIN!',2.2)}}},
   // 5 back at the mall
   {dur:2.8,enter(){flag={};ACT.extra.length=0;camWide(1,true);scCap('Moomoo','…did you hear something?',2.2);if(A.Nod){A.Nod.reset().play();anim.nodT=1.1}}}];
  scStart();ML.stackFree=1;if(ML.stack)ML.stack.visible=false;ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);
  scPlay(scnSteps('till scene',steps,bail),fin,()=>{});
 }catch(e){dbgNote('till scene',e);fin()}}
