// ---------- v18 flowers: the mission "Flowers for Mama" (Damac Lagoons) ----------
// Mama wants five flowers for her table, but her garden by the lagoon has been taken over.
// 0 cutscene: Mama at her gate, the watering can, Moomoo's hay fever · 1 the bee beds: shoo the bees off three flower
// beds with the watering can, then water each bud (same Hit button) so it blooms; Moomoo's sneezes stun the bees ·
// 2 the sprinklers: five haywire sprinklers with sweeping jets; jump or time them and bonk each valve shut (two of
// them free the jasmine and the lavender) · 3 boss: Abu Shawk, a giant thistle who takes the bouquet; whack his seed
// pods back at him to daze him, jump his vine, hit him while he sees stars; he ends up in the bouquet ·
// 4 the wind: carry the bouquet back to Mama; when a gust comes turn your back to it (face the arrow) or petals fly,
// and the sprinklers are back on · 5 cutscene: the bouquet, the hug, tea, and one last sneeze.
// Stage is kept in S.got.flowers_stage (0 bees · 1 sprinklers · 2 boss · 3 the carry).
const FL={on:false,n:0,petals:100,stars:0,soak:0,bq:null,bqMode:'hide',can:null,beds:[],flowers:[],sprs:[],pods:[],streaks:[],arrow:null,L:null,
 sneeze:0,snFx:null,snDone:true,snCd:8,tries:0,gust:null,M:{},BM:{},G:null,mamaHome:null,half:false};
const FLC={rose:0xe8334a,sun:0xffc531,boug:0xff4fa0,jas:0xfff6e8,lav:0xa77bff,thi:0x9b5de5,leaf:0x4c9a2a};
const FLN=[['Rose',FLC.rose],['Sunflower',FLC.sun],['Bougainvillea',FLC.boug],['Jasmine',FLC.jas],['Lavender',FLC.lav],['Thistle',FLC.thi]];
const FLW_HOLD={LA:[.2,-.75,.55],LF:[-.25,.45,.85]},FLW_SNA={SP:[0,1,-.28],NK:[0,1,-.55],RA:[-.25,.1,.85],RF:[.35,.85,.35]},FLW_SNB={SP:[0,1,.75],NK:[0,1,.7],RA:[-.3,-.3,.9],RF:[.1,-.1,1]};
const FLW_HUG={LA:[.4,-.05,.9],LF:[-.65,.1,.6],RA:[-.4,-.05,.9],RF:[.65,.1,.6]},FLW_GIVE={LA:[.16,-.25,.95],LF:[-.1,.05,1],RA:[-.16,-.25,.95],RF:[.1,.05,1]};
const _fv1=new THREE.Vector3(),_fv2=new THREE.Vector3(),_fv3=new THREE.Vector3();
const flwWrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
MQ_MENU.push({qid:'q_flowers3d',title:'Flowers for Mama',place:'Damac Lagoons',loc:'dubai_damac',stageKey:'flowers_stage'});
{const _mi=mqInject;mqInject=function(){_mi();if(!GD||GD._flw)return;GD._flw=1;
  GD.quests=GD.quests.filter(q=>q.id!=='q_flowers');for(const q of GD.quests)if(q.requiresQuests)q.requiresQuests=[...new Set(q.requiresQuests.map(r=>r==='q_flowers'?'q_flowers3d':r))];
  if(S.done.includes('q_flowers')&&!S.done.includes('q_flowers3d'))S.done.push('q_flowers3d');if(S.active==='q_flowers'){S.active=null;S.step=0}
  const at=GD.quests.findIndex(q=>q.id==='q_baba_spree3d');GD.quests.splice(at<0?GD.quests.length:at+1,0,{id:'q_flowers3d',title:'Flowers for Mama',giver:'mama',
   intro:"Would you pick me a few flowers from the garden, habibti? Be careful. The garden has been… lively.",
   steps:[{type:'mission',target:'mama_flowers',hint:"Mama's garden at Damac Lagoons"}],complete:"Oh they're beautiful! You always know how to make me smile.",
   rewardHearts:2,rewardCoins:15,rewardNpc:'mama',rewardRel:8,rewardMemory:'mem_mama_flowers',rewardItem:'bouquet'})}}
// ---- small mesh helpers: shared unit geometries, cached materials ----
function flwG(){if(FL.G)return FL.G;FL.G={sph:new THREE.SphereGeometry(1,12,9),cyl:new THREE.CylinderGeometry(1,1,1,10),cone:new THREE.ConeGeometry(1,1,8),box:new THREE.BoxGeometry(1,1,1),
  tor:new THREE.TorusGeometry(1,.16,6,16),disc:new THREE.CircleGeometry(1,20).rotateX(-Math.PI/2),ring:new THREE.TorusGeometry(1,.05,6,28).rotateX(Math.PI/2)};return FL.G}
function flwMat(c,basic,o){const k=c+(basic?'b':'t')+(o?'o'+o.opacity:'');const C=basic?FL.BM:FL.M;return C[k]||(C[k]=basic?new THREE.MeshBasicMaterial({color:c,...(o||{})}):toonMat(c,o))}
// fp(parent, geometry key, colour, scale x y z, position x y z, basic material?, material options)
function fp(par,k,c,sx,sy,sz,x,y,z,basic,o){const m=new THREE.Mesh(flwG()[k],flwMat(c,basic,o));m.scale.set(sx,sy,sz);m.position.set(x,y,z);m.userData.keepGeo=true;par.add(m);return m}
function flwEyes(g,x,y,z,r,brow){const out=[];for(const sx of[-1,1]){fp(g,'sph',0xffffff,r,r,r,sx*x,y,z,1);fp(g,'sph',0x1c1410,r*.5,r*.5,r*.5,sx*x,y-r*.1,z+r*.75,1);
  if(brow){const b=fp(g,'box',0x1c1410,r*2,r*.4,r*.4,sx*x*1.05,y+r*1.35,z+r*.5,1);b.rotation.z=sx*.5;out.push(b)}}return out}
function flwFree(x,z,cl=1){if(navOk(x,z)&&okSpot(x,z,cl))return[x,z];for(let r=1.5;r<=13.5;r+=1.5)for(let k=0;k<10;k++){const a=k/10*6.283+r,px=x+Math.cos(a)*r,pz=z+Math.sin(a)*r;if(navOk(px,pz)&&okSpot(px,pz,cl))return[px,pz]}return[x,z]}
// ---- flowers ----
// a flower head lying flat (petals in the xz plane); flwOpen folds it between a bud (k≈.2) and full bloom (1)
function flwHead(col,r,face){const g=new THREE.Group(),pet=[];fp(g,'sph',col===FLC.sun?0x7a4a1c:col===FLC.thi?0xc59bff:0xffc23f,r*.62,r*.5,r*.62,0,0,0);
 for(let i=0;i<6;i++){const p=fp(g,'sph',col,r*.95,r*.3,r*.52,0,0,0);p.rotation.y=-i/6*6.283;pet.push(p)}
 if(face){flwEyes(g,r*.26,r*.42,r*.3,r*.2,false);fp(g,'box',0x1c1410,r*.5,r*.08,r*.08,0,r*.3,r*.58,1)}
 g.userData.petals=pet;g.userData.r=r;flwOpen(g,1);return g}
function flwOpen(h,k){const r=h.userData.r;h.userData.petals.forEach((p,i)=>{const a=i/6*6.283;p.scale.set(r*.95*k,r*.3,r*.52*(.5+.5*k));p.position.set(Math.cos(a)*r*1.05*k,(1-k)*r*.9,Math.sin(a)*r*1.05*k)})}
function flwFlower(i,x,z){const g=new THREE.Group();fp(g,'cyl',FLC.leaf,.035,1.1,.035,0,.55,0);for(const s of[-1,1]){const l=fp(g,'sph',FLC.leaf,.2,.03,.09,s*.17,.45+.12*s,0);l.rotation.z=s*.5}
 const head=flwHead(FLN[i][1],.2);head.position.y=1.14;head.rotation.x=.55;g.add(head);flwOpen(head,.22);
 const ring=fp(g,'ring',0xffd36b,.75,.75,.75,0,.13,0,1);ring.visible=false;g.position.set(x,groundAt(x,z),z);mqAdd(g);
 const f={i,name:FLN[i][0],g,head,ring,x,z,state:'bud',t:0,from:null};FL.flowers.push(f);return f}
function flwFlowersTick(dt,t){for(const f of FL.flowers){
  if(f.state==='ready'){f.ring.visible=true;f.ring.scale.setScalar(.75+.08*Math.sin(t*6));f.head.position.y=1.14+.03*Math.sin(t*5)}
  else if(f.state==='bloom'){f.t+=dt;const k=Math.min(1,f.t/.7);flwOpen(f.head,.22+.78*scnEase(k));f.ring.visible=false;
   if(k>=1){f.state='fly';f.t=0;f.from=f.head.getWorldPosition(new THREE.Vector3());f.g.remove(f.head);mqAdd(f.head,false);f.head.position.copy(f.from)}}
  else if(f.state==='fly'){f.t+=dt;const k=Math.min(1,f.t/.65);flwBqPos(_fv3);f.head.position.lerpVectors(f.from,_fv3,scnEase(k));f.head.position.y+=Math.sin(k*Math.PI)*1.2;f.head.rotation.y+=dt*10;
   if(k>=1){f.state='done';f.head.visible=false;FL.n=Math.min(5,FL.n+1);flwBqShow();sfx('grab');toast(`${f.name}! ${FL.n}/5`)}}}}
// ---- the bouquet: six heads in a paper cone. It rides in Moomoo's left hand, in her arms, or on Abu Shawk's head ----
function flwBq(){if(FL.bq&&FL.bq.parent)return FL.bq;const g=new THREE.Group(),heads=[];g.rotation.order='YXZ';
 const w=fp(g,'cone',0xfff1e0,.13,.34,.13,0,.02,0);w.rotation.x=Math.PI;fp(g,'cyl',0xff4f93,.05,.035,.05,0,-.06,0);
 FLN.forEach((n,i)=>{const a=i/5*6.283,r=i===5?0:.11,h=flwHead(n[1],.085,i===5);h.position.set(Math.cos(a)*r,i===5?.36:.25+(i%2)*.03,Math.sin(a)*r);if(i<5)h.rotation.set(Math.sin(a)*.55,0,-Math.cos(a)*.55);g.add(h);heads.push(h)});
 g.userData.heads=heads;g.visible=false;mqAdd(g,false);FL.bq=g;flwBqShow();return g}
function flwBqShow(){const q=FL.bq;if(!q)return;const hs=q.userData.heads;let tot=0;hs.forEach((h,i)=>{h.visible=i<FL.n;if(h.visible)tot+=6});
 const keep=Math.ceil(tot*Math.max(0,FL.petals)/100);let c=0;for(let j=0;j<6;j++)hs.forEach((h,i)=>{if(i<FL.n){h.userData.petals[j].visible=c<keep;c++}})}
function flwBqPos(out){const q=FL.bq;if(q&&q.parent&&q.visible)return out.copy(q.position);out.copy(her.position);out.y+=1.2;return out}
// every frame after the animations (from poseTick): the carry poses, and the bouquet stuck to whoever has it
function flwPose(dt,t){const q=FL.bq;if(!FL.on||!q||!q.parent)return;const md=FL.bqMode;
 if(md==='her'){const ok=her.visible&&!driving&&HB.Hips&&HB.LeftHand&&HB.RightHand;q.visible=!!ok;if(!ok)return;poseApply(HB,ps.face,POSES.carry,1);handPos(HB,'Left',_fv1);handPos(HB,'Right',_fv2);
  q.position.copy(_fv1).add(_fv2).multiplyScalar(.5);q.position.y-=.1;q.rotation.set(.3,ps.face,0);q.scale.setScalar(1.5)}
 else if(md==='mm'){const ok=MM.ready&&MM.root.visible&&MM.bones.LeftHand&&MM.bones.Hips;q.visible=!!ok;if(!ok)return;if(!SC.on)poseApply(MM.bones,MM.face,FLW_HOLD,1);handPos(MM.bones,'Left',_fv1);
  q.position.copy(_fv1);q.position.y-=.08;q.rotation.set(.25,MM.face,0);q.scale.setScalar(1.5)}
 else if(md==='boss'){const B=CB.boss;if(!B){q.visible=false;return}q.visible=true;q.position.set(B.x,B.g.position.y+2.78*B.g.scale.y,B.z);q.rotation.set(0,B.face,Math.sin(t*3)*.08);q.scale.setScalar(1.1+1.1*B.g.scale.y)}
 else q.visible=md==='free'}
{const _pt=poseTick;poseTick=function(dt,t){_pt(dt,t);try{flwPose(dt,t)}catch(e){dbgNote('bouquet',e);FL.on=false}}}
// ---- the watering can (her tool) ----
function flwCan(){if(FL.can)return FL.can;const g=new THREE.Group();outlined(fp(g,'cyl',0x2ec4b6,.11,.2,.11,0,.14,0),.06);const sp=fp(g,'cyl',0x2ec4b6,.022,.28,.022,0,.34,.1);sp.rotation.x=.85;// held by its base, spout up and forward
 const rs=fp(g,'cone',0x239a90,.05,.07,.05,0,.44,.21);rs.rotation.x=.85+Math.PI;const h=fp(g,'tor',0x239a90,.085,.085,.085,0,.14,-.13);h.rotation.y=Math.PI/2;g.visible=false;scene.add(g);FL.can=g;return g}
function flwCbStop(){cbStop();if(FL.can)FL.can.visible=false;FL.pods=[]}
// ---- bees: the Bean Gang's code with wings on (beanSpawn(x,z,{bee:true,cloud:true}) : flies, stings, no drops) ----
function beeMesh(o){const g=new THREE.Group(),k=new THREE.Group();k.position.y=.8;g.add(k);const b=outlined(fp(k,'sph',0xffc531,.2,.18,.25,0,0,0),.06);b.castShadow=true;
 fp(k,'tor',0x1c1410,.175,.175,.09,0,0,.01,1);
 const w=[];for(const sx of[-1,1]){const m=fp(k,'sph',0xffffff,.15,.02,.08,sx*.16,.17,-.02,1,{transparent:true,opacity:.75});w.push(m)}g.userData.wings=w;
 flwEyes(k,.08,.05,.19,.06,true);return g}
{const _bm=beanMesh;beanMesh=function(o){return o&&o.bee?beeMesh(o):_bm(o)}}
// ---- where everything goes: along the beach, round the lagoon from Mama's gate ----
function flwLayout(){const L={},sp=CITY.spawn,mm=people.find(p=>p.userData.npc&&p.userData.npc.id==='mama')||null;FL.L=L;L.mama=mm;
 if(DMC&&DMC.c&&DMC.mama&&DMC.rad){const C=DMC.c,M=DMC.mama,R=DMC.R;L.rot=M.rot;L.gate=toWorld(M,0,12.4);
  const pt=(dir,s,off)=>{const a=M.a+dir*s/(R+off+2),r=DMC.rad(a)+off;return[C[0]+Math.cos(a)*r,C[1]+Math.sin(a)*r]},span=Math.max(48,Math.min(92,6.283*(R+7)*.42));
  let dir=1,best=-1;for(const d of[1,-1]){let n=0;for(let s=8;s<=span;s+=4){const p=pt(d,s,5);if(navOk(p[0],p[1])&&okSpot(p[0],p[1],1))n++}if(n>best){best=n;dir=d}}
  L.span=span;L.pt=(s,off)=>{const p=pt(dir,s*span,off);return flwFree(p[0],p[1])}}
 else{const m=mm?[mm.position.x,mm.position.z]:sp,dx=sp[0]-m[0],dz=sp[1]-m[1],l=Math.hypot(dx,dz)||1;L.rot=mm&&l>1?Math.atan2(dx,dz):0;L.gate=mm?flwFree(m[0]+Math.sin(L.rot)*3,m[1]+Math.cos(L.rot)*3):sp.slice();
  const fx=Math.cos(L.rot),fz=-Math.sin(L.rot);L.span=64;L.pt=(s,off)=>flwFree(L.gate[0]+fx*(8+s*64)+Math.sin(L.rot)*(off+2),L.gate[1]+fz*(8+s*64)+Math.cos(L.rot)*(off+2))}
 L.beds=[.16,.28,.4].map((s,i)=>L.pt(s,i%2?7:6.2));L.sprs=[0,1,2,3,4].map(i=>L.pt(.5+i*.085,i%2?7.2:2.8));L.arm=Math.max(3,Math.min(4.2,L.span*.085*.72));
 L.arena=L.pt(1,5.5);L.F=scnFrame(L.gate[0],L.gate[1],L.rot)}
function flwSetup(stage){FL.on=true;if(!FL.L)flwLayout();FL.n=Math.max(FL.n,[0,3,5,6][stage]);flwBq();flwBqShow();if(stage<3&&FL.bqMode!=='boss')FL.bqMode='mm';
 if(!FL.beds.length)FL.L.beds.forEach(([x,z],i)=>{const g=new THREE.Group(),y=groundAt(x,z);g.position.set(x,y,z);const soil=fp(g,'disc',0x7a5234,1.7,1,1.7,0,.075,0);soil.receiveShadow=true;
   for(let k=0;k<3;k++){const a=k/3*6.283+i,c=FLN[(k+i+1)%5][1];fp(g,'cyl',FLC.leaf,.02,.34,.02,Math.cos(a)*1.15,.17,Math.sin(a)*1.15);fp(g,'sph',c,.11,.08,.11,Math.cos(a)*1.15,.38,Math.sin(a)*1.15)}
   mqAdd(g);const f=flwFlower(i,x,z);if(stage>0){f.state='done';f.head.visible=false}FL.beds.push({i,x,z,g,f,spawned:false,bees:[]})})}
function flwToArena(){const a=FL.L.arena,P=her.position;P.x=a[0];P.z=a[1];P.y=groundAt(a[0],a[1]);ps.vy=0;if(MM.ready)mmPlace()}
// ---- sprinklers: a valve with n jets sweeping round. Jets are low: jump them, or slip through and bonk the valve ----
function flwSprClear(){for(const s of FL.sprs)s.g.parent&&s.g.parent.remove(s.g);FL.sprs=[]}
function flwSprs(withFlowers){flwSprClear();const L=FL.L.arm;
 FL.L.sprs.forEach(([x,z],i)=>{const g=new THREE.Group(),arm=new THREE.Group(),n=i===2||i===4?3:2;g.position.set(x,groundAt(x,z),z);fp(g,'cyl',0x4a4f5c,.14,.3,.14,0,.15,0);fp(g,'sph',0xe23b3b,.11,.11,.11,0,.36,0);arm.position.y=.36;g.add(arm);
  for(let k=0;k<n;k++){const j=new THREE.Group();j.rotation.y=k*6.283/n;fp(j,'box',0x9fdcff,.13,.05,L-.5,0,.02,L/2+.25,1,{transparent:true,opacity:.55});fp(j,'sph',0xdff3ff,.1,.1,.1,0,.03,L,1);arm.add(j)}
  mqAdd(g);const s={i,x,z,g,arm,n,L,w:(i%2?-1:1)*(1.45+i*.2),ang:i*1.3,on:true,k:1,f:null};
  if(withFlowers&&(i===1||i===4)){const p=[x+Math.sin(FL.L.rot)*1.1,z+Math.cos(FL.L.rot)*1.1];s.f=flwFlower(i===1?3:4,p[0],p[1])}FL.sprs.push(s)})}
function flwSprOff(s){s.on=false;sfx('bonk');sfx('squirt');_fv1.set(s.x,groundAt(s.x,s.z)+.5,s.z);splash(_fv1,12,0x9fdcff,1.1);if(s.f&&s.f.state==='bud'){s.f.state='bloom';s.f.t=0}
 const n=FL.sprs.filter(x=>!x.on).length;toast(n<FL.sprs.length?`Valve ${n}/${FL.sprs.length} shut!`:'All shut. Peace at last.')}
function flwSprTick(dt,t,P){const hy=P.y-groundAt(P.x,P.z);for(const s of FL.sprs){s.k+=((s.on?1:0)-s.k)*Math.min(1,dt*5);s.arm.visible=s.k>.03;s.arm.scale.setScalar(Math.max(.01,s.k));if(!s.on)continue;s.ang+=s.w*dt;s.arm.rotation.y=s.ang;
  const dx=P.x-s.x,dz=P.z-s.z,d=Math.hypot(dx,dz);
  if(!driving&&d>.75&&d<s.L+.25&&hy<.55){const al=Math.atan2(dx,dz);for(let k=0;k<s.n;k++)if(Math.abs(flwWrap(al-s.ang-k*6.283/s.n))*d<.36){if(cbHurt(s.x,s.z,7)){_fv1.copy(P);_fv1.y+=.8;splash(_fv1,10,0x9fdcff,1);sfx('squirt')}break}}
  if(MM.ready&&!MM.air&&MM.root.visible&&!MM.hold){const mx=MM.root.position.x-s.x,mz=MM.root.position.z-s.z,dm=Math.hypot(mx,mz);
   if(dm>.6&&dm<s.L+.3){const al=Math.atan2(mx,mz),sg=s.w>0?1:-1;for(let k=0;k<s.n;k++){const df=flwWrap(al-s.ang-k*6.283/s.n)*sg;if(df>0&&df*dm<1.1){mmJump();break}}}}}}
// ---- Moomoo's hay fever: a wind-up, a snap, and whatever the sneeze does (fx) ----
function flwSneezePose(B,face){const u=1-Math.max(0,FL.sneeze)/1.15;if(u<.6)poseApply(B,face,FLW_SNA,Math.min(1,u/.25));else poseApply(B,face,FLW_SNB,Math.max(0,1-(u-.6)/.4))}
function flwSneeze(fx){if(!MM.ready||!MM.root.visible||FL.sneeze>0||SC.on||MM.hold)return false;FL.sneeze=1.15;FL.snDone=false;FL.snFx=fx;ACT.mm=flwSneezePose;return true}
function flwSneezeEnd(){FL.sneeze=0;FL.snDone=true;FL.snFx=null;if(ACT.mm===flwSneezePose)ACT.mm=null}
function flwSneezeBang(){scnTone(900,.08,.07,'sawtooth');scnTone(280,.28,.08,'sawtooth',.05);CB.shake=Math.max(CB.shake,.2);if(MM.ready){_fv1.copy(MM.root.position);_fv1.y+=1.55;splash(_fv1,8,0xffffff,.9)}}
function flwSneezeTick(dt){if(FL.sneeze<=0)return;FL.sneeze-=dt;if(!FL.snDone&&FL.sneeze<=1.15*.4){FL.snDone=true;flwSneezeBang();const f=FL.snFx;FL.snFx=null;f&&f()}if(FL.sneeze<=0)flwSneezeEnd()}
function flwSay(name,lines,after,who){flwSneezeEnd();say(name,lines,after,who)}
// ---- Abu Shawk, the giant thistle. He stays rooted: seed pods to whack back, a vine to jump, stars to hit him under ----
function weedMesh(){const g=new THREE.Group(),u=g.userData;outlined(fp(g,'cyl',0x4c9a2a,.62,1.7,.62,0,.85,0),.04).castShadow=true;outlined(fp(g,'sph',FLC.thi,.66,.6,.66,0,2.05,0),.04).castShadow=true;
 for(let i=0;i<6;i++){const a=i/6*6.283,s=fp(g,'cone',0xc59bff,.1,.5,.1,Math.cos(a)*.42,2.52,Math.sin(a)*.42);s.rotation.set(Math.sin(a)*.6,0,-Math.cos(a)*.6)}
 u.leaves=[];for(let i=0;i<6;i++){const a=i/6*6.283+.5,l=fp(g,'cone',0x3a7f22,.2,.9,.2,Math.cos(a)*.85,1.5,Math.sin(a)*.85);l.rotation.set(Math.sin(a)*1.9,0,-Math.cos(a)*1.9);u.leaves.push(l)}
 u.brows=flwEyes(g,.23,1.22,.56,.13,true);u.mouth=fp(g,'box',0x1c1410,.34,.06,.06,0,.86,.64,1);return g}
function podMesh(){const g=new THREE.Group();fp(g,'sph',0x7a8f2a,.2,.2,.2,0,0,0);for(let i=0;i<3;i++){const a=i/3*6.283,s=fp(g,'cone',0x4c5a16,.07,.22,.07,Math.cos(a)*.2,0,Math.sin(a)*.2);s.rotation.set(Math.sin(a)*1.57,0,-Math.cos(a)*1.57)}return g}
function weedSpawn(x,z,R){cbInit();const g=weedMesh(),B={g,x,z,ax:x,az:z,AR:R,rad:1,y:0,hp:9,hp0:9,stage:0,st:'idle',t:0,face:0,gone:false,mmHit:false,S:1,shot:0,n:2,vol:0,dzVol:0,va:0,vdir:1,vrun:0,VL:6,pulse:0,tickFn:weedTick,hitFn:weedHit,name:'Abu Shawk'};
 CB.root.add(g);B.stars=new THREE.Group();for(let i=0;i<3;i++){const s=new THREE.Mesh(new THREE.OctahedronGeometry(.16,0),flwMat(0xffd23f,1));s.position.set(Math.cos(i*2.094)*.9,0,Math.sin(i*2.094)*.9);B.stars.add(s)}B.stars.visible=false;CB.root.add(B.stars);
 B.vine=new THREE.Group();fp(B.vine,'box',0x3a7f22,.24,.16,B.VL-.8,0,.26,B.VL/2+.4);for(const u of[.35,.6,.85,1])fp(B.vine,'cone',0x2c6418,.1,.3,.1,0,.42,B.VL*u);B.vine.visible=false;CB.root.add(B.vine);
 B.mark=fp(CB.root,'ring',0xff3b3b,B.VL,1,B.VL,x,groundAt(x,z)+.11,z,1,{transparent:true,opacity:.6});B.mark.visible=false;
 B.face=Math.atan2(her.position.x-x,her.position.z-z);g.position.set(x,groundAt(x,z),z);g.rotation.y=B.face;B.vine.position.copy(g.position);CB.boss=B;return B}
function weedClear(B){for(const p of FL.pods)CB.root&&CB.root.remove(p.g);FL.pods=[];if(B){B.vine.visible=false;B.mark.visible=false;B.stars.visible=false}}
function weedReset(){const B=CB.boss;if(!B)return;B.hp=B.hp0-B.stage*3;B.st='rest';B.t=0;B.dzVol=B.vol-3;weedClear(B);const P=her.position,a=Math.atan2(P.x-B.x,P.z-B.z),x=B.x+Math.sin(a)*(B.AR+1.5),z=B.z+Math.cos(a)*(B.AR+1.5);if(navOk(x,z)){P.x=x;P.z=z}cbLives()}
function weedDizzy(B){B.st='dizzy';B.t=0;B.mmHit=false;B.dzVol=B.vol;B.vine.visible=false;B.mark.visible=false;B.g.rotation.x=0;sfx('bonk');CB.shake=.25;cbTip('wdizzy',"He's seeing stars! Hit him!",3)}
function weedHit(who){const B=CB.boss;if(!B||B.gone||B.st==='lose'||B.st==='pop')return;
 if(B.st!=='dizzy'){if(who!=='mm'){sfx('boing');const P=her.position,d=Math.hypot(P.x-B.x,P.z-B.z)||1;CB.kb={x:(P.x-B.x)/d*5,z:(P.z-B.z)/d*5,t:.15};cbTip('thorn','All thorns! Whack a seed pod back at him first.',4)}return}
 if(who==='mm'){if(B.mmHit)return;B.mmHit=true}
 B.hp--;sfx('bonk');CB.shake=.22;B.pulse=.25;_hv.set(B.x,groundAt(B.x,B.z)+1.6,B.z);splash(_hv,12,FLC.thi,1.5);
 if(B.hp<=0){B.st='lose';B.t=0;B.stars.visible=false;sfx('pop');weedClear(B)}
 else if(B.hp===6||B.hp===3){B.stage++;B.st='pop';B.t=0;B.stars.visible=false;sfx('pop');toast(B.stage===1?'His leaves are falling off!':'Nearly a houseplant!');let k=0;for(const l of B.g.userData.leaves)if(l.visible&&k<3){l.visible=false;k++}}}
function weedTick(B,dt,t,P){B.t+=dt;const g=B.g,gy=groundAt(B.x,B.z),toP=Math.atan2(P.x-B.x,P.z-B.z),hy=P.y-groundAt(P.x,P.z),dP=Math.hypot(P.x-B.x,P.z-B.z);let rx=0,rz=0;
 if(B.st==='idle'){B.face=angLerp(B.face,toP,dt*2);rz=Math.sin(t*1.6)*.04}
 else if(B.st==='rest'){B.face=angLerp(B.face,toP,dt*3);rz=Math.sin(t*2)*.05;if(B.t>1.3-B.stage*.2){B.t=0;if(B.stage>=1){B.st='whipUp';B.va=toP+Math.PI;B.vdir=Math.random()<.5?1:-1;B.vrun=0;cbTip('vine','Jump the vine!',6)}else{B.st='spit';B.shot=0;B.n=2}}}
 else if(B.st==='spit'){B.face=angLerp(B.face,toP,dt*5);rx=-.28*Math.min(1,B.t/.6)+(B.shot&&B.t-(.6+(B.shot-1)*.55)<.18?.4:0);
  if(B.shot<B.n&&B.t>.6+B.shot*.55){const a=B.face+(Math.random()-.5)*.16,v=5+B.stage*.5,pg=podMesh();CB.root.add(pg);FL.pods.push({g:pg,x:B.x+Math.sin(a)*1.1,z:B.z+Math.cos(a)*1.1,vx:Math.sin(a)*v,vz:Math.cos(a)*v,life:3.2,back:false});B.shot++;sfx('squirt');cbTip('pods','Whack the seed pods back at him!',7)}
  if(B.shot>=B.n&&B.t>.6+B.n*.55+.9){B.vol++;B.t=0;B.st='rest'}}
 else if(B.st==='whipUp'){B.vine.visible=true;B.mark.visible=true;B.mark.material.opacity=.3+.3*Math.abs(Math.sin(t*10));B.vine.rotation.set(-.5*(1-Math.min(1,B.t/.7)),B.va,0);if(B.t>.7){B.st='whip';B.t=0}}
 else if(B.st==='whip'){const w=(2.6+B.stage*.4)*B.vdir;B.va+=w*dt;B.vrun+=Math.abs(w)*dt;B.vine.rotation.set(0,B.va,0);B.face+=w*dt*.25;
  if(!driving&&dP>B.rad&&dP<B.VL+.2&&hy<.5&&Math.abs(flwWrap(toP-B.va))*dP<.45)cbHurt(B.x,B.z,8);
  if(MM.ready&&!MM.air&&MM.root.visible){const mx=MM.root.position.x-B.x,mz=MM.root.position.z-B.z,dm=Math.hypot(mx,mz),df=flwWrap(Math.atan2(mx,mz)-B.va)*B.vdir;if(dm<B.VL+.3&&df>0&&df*dm<1.3)mmJump()}
  if(B.vrun>6.283*1.2){B.vine.visible=false;B.mark.visible=false;B.st='spit';B.t=0;B.shot=0;B.n=2+B.stage}}
 else if(B.st==='dizzy'){rz=Math.sin(t*9)*.13;B.stars.visible=true;B.stars.position.set(B.x,gy+2.95*B.S,B.z);B.stars.rotation.y=t*4;if(B.t>3.6-B.stage*.3){B.stars.visible=false;B.st='rest';B.t=.4}}
 else if(B.st==='pop'){B.face+=dt*15;if(B.t>.8){B.st='rest';B.t=0}}
 else if(B.st==='lose'){const k=Math.min(1,B.t/1.6);B.face+=dt*18*(1-k*.8);B.S=1+(.3-1)*k*k;
  if(k>=1&&!B.gone){B.gone=true;B.face=toP;for(const b of g.userData.brows)b.visible=false;g.userData.mouth.scale.x=.5;g.position.set(B.x,gy,B.z);g.rotation.set(0,B.face,0);g.scale.setScalar(B.S);_hv.set(B.x,gy+.6,B.z);splash(_hv,16,FLC.thi,1.4);CB.onBoss&&CB.onBoss();return}}
 if(B.pulse>0)B.pulse-=dt;g.position.set(B.x,gy,B.z);g.rotation.set(rx,B.face,rz);g.scale.setScalar(B.S*(1+Math.max(0,B.pulse)));B.vine.position.set(B.x,gy,B.z);
 // seed pods: they hurt on the way out; whacked back they knock him silly
 for(const p of FL.pods.slice()){p.x+=p.vx*dt;p.z+=p.vz*dt;p.life-=dt;const py=groundAt(p.x,p.z);p.g.position.set(p.x,py+.75+Math.sin(p.life*9)*.08,p.z);p.g.rotation.y+=dt*(p.back?18:6);p.g.rotation.x+=dt*4;let dead=p.life<=0||!walkable(p.x,p.z);
  if(p.back){if(Math.hypot(p.x-B.x,p.z-B.z)<B.rad+.5){dead=true;if(B.st!=='dizzy'&&B.st!=='pop'&&B.st!=='lose')weedDizzy(B)}}
  else if(!driving&&Math.hypot(P.x-p.x,P.z-p.z)<.6&&hy<1.2){cbHurt(p.x-p.vx,p.z-p.vz,6);dead=true}
  if(dead){splash(p.g.position,5,0x7a8f2a,.7);CB.root.remove(p.g);FL.pods=FL.pods.filter(x=>x!==p)}}
 // three volleys without a hit back: Moomoo's hay fever does it for her
 if(B.vol-B.dzVol>=3&&B.st==='spit'&&FL.pods.some(p=>!p.back)&&flwSneeze(()=>{toast('ACHOO! …did that help?');for(const p of FL.pods)if(!p.back)podBack(p,B)}))B.dzVol=B.vol;
 if(!driving&&B.st!=='lose'&&dP<B.rad+.45){const d=dP||.01,m=B.rad+.45;P.x=B.x+(P.x-B.x)/d*m;P.z=B.z+(P.z-B.z)/d*m}}
function podBack(p,B){const dx=B.x-p.x,dz=B.z-p.z,d=Math.hypot(dx,dz)||1;p.back=true;p.vx=dx/d*11;p.vz=dz/d*11;p.life=2}
// ---- the wind (the carry home) ----
function flwWindInit(){for(const s of FL.streaks)s.parent&&s.parent.remove(s);FL.streaks=[];if(FL.arrow&&FL.arrow.parent)FL.arrow.parent.remove(FL.arrow);
 const sm=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0,depthWrite:false});for(let i=0;i<9;i++){const m=new THREE.Mesh(flwG().box,sm);m.scale.set(.03,.03,1.3+Math.random());m.userData.keepGeo=true;m.visible=false;mqAdd(m,false);FL.streaks.push(m)}
 const a=new THREE.Group(),am=new THREE.MeshBasicMaterial({color:0xff4f5e,transparent:true,opacity:.85,depthWrite:false});const sh=new THREE.Mesh(flwG().box,am);sh.scale.set(.28,.03,1);sh.position.set(0,0,-.1);a.add(sh);
 const hd=new THREE.Mesh(flwG().cone,am);hd.scale.set(.5,.7,.04);hd.rotation.x=Math.PI/2;hd.position.set(0,0,.72);a.add(hd);sh.userData.keepGeo=hd.userData.keepGeo=true;a.visible=false;mqAdd(a,false);FL.arrow=a;a.userData.mat=am;
 FL.gust={st:'calm',t:3.2,a:0,k:0,pt:0,sm,seed:true}}
function flwWindTick(dt,t,P){const W=FL.gust,g=FL.L.gate;if(!W)return;W.t-=dt;
 if(W.st==='calm'){if(W.t<=0){const base=Math.atan2(P.x-g[0],P.z-g[1]);W.a=base+(Math.random()*2-1)*.9;W.st='warn';W.t=1.3;W.seed=true;toast('Gust coming! Turn ur back to it');scnTone(120,2.6,.035,'sawtooth');scnTone(180,2.2,.02,'sawtooth',.4)}}
 else if(W.st==='warn'){if(W.t<=0){W.st='blow';W.t=2.2+Math.random()*.7}}
 else if(W.t<=0){W.st='calm';W.t=2.8+Math.random()*2.4}
 const tk=W.st==='blow'?1:W.st==='warn'?.35:0;W.k+=(tk-W.k)*Math.min(1,dt*4);const wx=Math.sin(W.a),wz=Math.cos(W.a),safe=Math.cos(ps.face-W.a)>.35;
 if(W.st==='blow'&&!safe){FL.petals-=(FL.tries?13:18)*dt;W.pt-=dt;if(W.pt<=0){W.pt=.16;flwBqPos(_fv1);splash(_fv1,2,FLN[(Math.random()*5)|0][1],.8);flwBqShow()}}
 W.sm.opacity=.75*W.k;for(const s of FL.streaks){s.visible=W.k>.04;if(!s.visible)continue;if(W.seed){s.position.set(P.x+(Math.random()*2-1)*8,groundAt(P.x,P.z)+.4+Math.random()*2.2,P.z+(Math.random()*2-1)*8)}
  s.position.x+=wx*(8+14*W.k)*dt;s.position.z+=wz*(8+14*W.k)*dt;s.rotation.y=W.a;const rel=(s.position.x-P.x)*wx+(s.position.z-P.z)*wz;
  if(rel>8){const lat=(Math.random()*2-1)*7;s.position.set(P.x-wx*8+wz*lat,groundAt(P.x,P.z)+.4+Math.random()*2.2,P.z-wz*8-wx*lat)}}W.seed=false;
 const A=FL.arrow;A.visible=W.st!=='calm';if(A.visible){A.position.set(P.x+wx*1.5,groundAt(P.x,P.z)+.12,P.z+wz*1.5);A.rotation.y=W.a;A.userData.mat.color.set(safe?0x5fd39a:W.st==='warn'?0xffc23f:0xff4f5e);A.scale.setScalar(1+.12*Math.sin(t*10))}
 return safe}
// ---- leaving, in any way: nothing of this mission may stay behind ----
function flwStop(){if(FL.can)FL.can.visible=false;flwSneezeEnd();if(FL.mamaHome){const h=FL.mamaHome;try{h.m.position.copy(h.p);h.m.rotation.y=h.r}catch(e){}FL.mamaHome=null}
 FL.on=false;FL.n=0;FL.petals=100;FL.soak=0;FL.tries=0;FL.bq=null;FL.bqMode='hide';FL.beds=[];FL.flowers=[];FL.sprs=[];FL.pods=[];FL.streaks=[];FL.arrow=null;FL.gust=null;FL.L=null;FL.half=false}
{const _ms=mqStop;mqStop=function(k){try{flwStop()}catch(e){}_ms(k)}}
// ================= Mission: Flowers for Mama =================
MISSIONS.mama_flowers={
 stage(n){S.got.flowers_stage=n;save()},
 mine(){return MS.on&&MS.id==='mama_flowers'},
 enter(){const M=MS;M.phase='';mqHud(false);
  if(LOC!=='dubai_damac'){mqCard('Off to Damac Lagoons…');const go=()=>{if(!this.mine()||LOC==='dubai_damac')return;if(dlg||SC.on){setTimeout(go,600);return}travel('dubai_damac')};setTimeout(go,1100);return}
  const st=S.got.flowers_stage||0;mqCard('Flowers for Mama');let waited=0;
  const go=()=>{if(!this.mine()||MS.phase)return;if((cine||dlg||(st===0&&!MM.ready))&&waited<8){waited+=.4;setTimeout(go,400);return}
   try{flwLayout()}catch(e){dbgNote('flowers layout',e)}if(!FL.L){mqCard('Find Mama at Damac Lagoons');return}
   if(st===0)this.intro();else if(st===1)this.startSpr();else if(st===2)this.startBoss();else{flwToArena();this.startWind()}};setTimeout(go,800)},
 // 0 ---- Mama at her gate
 intro(){const M=MS;M.phase='talk';cine=null;const next=()=>{if(this.mine())this.startBees()};try{sceneFlwAsk(next)}catch(e){dbgNote('flowers intro',e);if(SC.on)scEnd();next()}},
 // 1 ---- the bee beds
 startBees(){const M=MS;M.phase='bees';flwSetup(0);cbStart();CB.tool=flwCan();mqHud('fight');FL.snCd=7;CB.onKO=()=>toast('Stung! Shake it off.');CB.onDrop=()=>{};
  CB.extraHit=(px,pz,face,reach,who)=>{let any=false;for(const b of FL.beds){const f=b.f;if(Math.hypot(b.x-px,b.z-pz)>reach+.7)continue;
    if(f.state==='ready'){f.state='bloom';f.t=0;any=true;sfx('squirt');_fv1.set(b.x,groundAt(b.x,b.z)+1,b.z);splash(_fv1,10,0x7fd4ff,1)}
    else if(f.state==='bud'&&who!=='mm')cbTip('guard',"The bees won't let u near it. Shoo them first!",4)}return any};
  const b=FL.beds[0];mqGoal(b.x,b.z,'Flower bed');toast(mobile?'Shoo the bees with Hit, then water the bud':'Shoo the bees (F), then water the bud')},
 // 2 ---- the sprinklers
 startSpr(){const M=MS;this.stage(1);M.phase='spr';flwSetup(1);flwCbStop();cbStart();CB.tool=flwCan();mqHud(false);flwSprs(true);CB.onKO=null;CB.onDrop=()=>{};
  CB.onHurt=()=>toast(['Soaked!','Splash!','Right in the face.','Jump it, Juju!'][(FL.soak++)%4]);
  CB.extraHit=(px,pz,face,reach,who)=>{if(who==='mm')return false;let any=false;for(const s of FL.sprs)if(s.on&&Math.hypot(s.x-px,s.z-pz)<1.75){flwSprOff(s);any=true}return any};
  const s=FL.sprs[0];mqGoal(s.x,s.z,'Valve');toast(mobile?'Jump the water. Bonk each valve shut with Hit':'Jump the water. Bonk each valve shut (F)')},
 // 3 ---- Abu Shawk
 startBoss(){const M=MS;this.stage(2);M.phase='bossWalk';flwSetup(2);flwSprClear();flwCbStop();cbStart();CB.tool=flwCan();mqHud('fight');const a=FL.L.arena;weedSpawn(a[0],a[1],5.5);mqGoal(a[0],a[1],'Something spiky',true);mqCard('Something big is rustling by the water…');CB.onDrop=()=>{};
  CB.extraHit=(px,pz,face,reach)=>{const B=CB.boss;let any=false;if(!B||B.gone)return false;for(const p of FL.pods){if(p.back)continue;const dx=p.x-px,dz=p.z-pz,d=Math.hypot(dx,dz)||.01;if(d<reach+.6&&(d<1.3||(dx*Math.sin(face)+dz*Math.cos(face))/d>-.1)){podBack(p,B);sfx('bonk');CB.shake=Math.max(CB.shake,.14);any=true}}return any};
  CB.onKO=()=>{M.phase='talk';flwSay('Moomoo',["Time out. He's all thorns.","When he spits a seed pod, hit it straight back at him. Then run in while he's seeing stars.","And when the vine comes round: jump."],()=>{weedReset();M.phase='boss'},MM.root)};
  CB.onBoss=()=>{M.phase='talk';mqNoGoal();mqHud(false);const who=CB.boss&&CB.boss.g;
   flwSay('Abu Shawk',["Ow. Ow. Okay! OKAY.","I just wanted to be in a bouquet. Once. Nobody ever picks the weed."],()=>flwSay('Juju',["…Every bouquet needs a little thistle."],()=>flwSay('Moomoo',["He's coming with us? He's coming with us.","Six flowers. Straight to Mama, before the wind picks up.","When a gust comes, turn ur back to it and shield the petals."],
    ()=>{if(!this.mine())return;chime('quest');flwCbStop();FL.n=6;FL.petals=100;FL.bqMode='her';flwBqShow();this.startWind()},MM.root),null),who)}},
 // 4 ---- the wind
 startWind(){const M=MS;this.stage(3);M.phase='wind';flwSetup(3);flwCbStop();cbStart({armed:false});mqHud(false);FL.n=6;FL.petals=100;FL.half=false;FL.bqMode='her';flwBqShow();if(FL.tries)flwSprClear();else flwSprs(false);flwWindInit();CB.onKO=null;CB.onDrop=()=>{};// a second go is gentler: no sprinklers, softer gusts
  CB.onHurt=()=>{FL.petals-=8;flwBqShow();toast('Splash! Petals everywhere.')};const g=FL.L.gate,P=her.position;M.d0=Math.max(10,Math.hypot(P.x-g[0],P.z-g[1]));mqGoal(g[0],g[1],'Mama');toast('Carry the bouquet to Mama')},
 finish(){const M=MS;M.phase='talk';flwCbStop();flwSprClear();for(const s of FL.streaks)s.visible=false;if(FL.arrow)FL.arrow.visible=false;FL.gust=null;mqNoGoal();const st=FL.petals>=85?3:FL.petals>=60?2:1;FL.stars=st;if(st>(S.got.flowers_stars||0))S.got.flowers_stars=st;S.got.flowers_stage=0;save();
  const end=()=>{if(this.mine())mqWin()};try{sceneFlwGive(st,end)}catch(e){dbgNote('flowers gift',e);if(SC.on)scEnd();end()}},
 tick(dt,t){const M=MS,P=her.position;if(!FL.on||!FL.L)return;flwSneezeTick(dt);flwFlowersTick(dt,t);
  for(const b of CB.beans){const w=b.g.userData.wings;if(w){const s=Math.sin(t*40+b.ph*3);w[0].rotation.z=.45+s*.5;w[1].rotation.z=-.45-s*.5}}
  if(M.phase==='bees'){let near=null,nd=1e9;
   for(const b of FL.beds){const f=b.f,d=Math.hypot(P.x-b.x,P.z-b.z);if(f.state!=='done'&&d<nd){nd=d;near=b}
    if(!b.spawned&&f.state==='bud'&&d<11){b.spawned=true;const n=b.i===2?4:3;for(let k=0;k<n;k++){const a=k/n*6.283+b.i,p=flwFree(b.x+Math.cos(a)*2.4,b.z+Math.sin(a)*2.4,.5);b.bees.push(beanSpawn(p[0],p[1],{bee:true,cloud:true,big:b.i===2&&k===0,agro:9}))}
     if(b.i===0)toast('Bees! Whack them with the watering can')}
    if(b.spawned&&f.state==='bud'&&b.bees.every(x=>x.dead)){f.state='ready';chime('step');toast(mobile?'Now water the bud! Tap Hit':'Now water the bud! Press F')}}
   if(near&&markers[0])markers[0].position.set(near.x,0,near.z);
   // his hay fever: every so often a sneeze stuns the bees around him
   FL.snCd-=dt;if(FL.snCd<=0&&MM.ready){const R=MM.root.position;if(CB.beans.some(b=>b.st==='live'&&Math.hypot(b.x-R.x,b.z-R.z)<7)){if(flwSneeze(()=>{toast('ACHOO!');const R2=MM.root.position;
       for(const b of CB.beans){const dx=b.x-R2.x,dz=b.z-R2.z,d=Math.hypot(dx,dz)||1;if(b.st==='live'&&d<7.5){b.stun=2.8;const nx=b.x+dx/d*1.8,nz=b.z+dz/d*1.8;if(navOk(nx,nz)){b.x=nx;b.z=nz}}}}))FL.snCd=10+Math.random()*4}else FL.snCd=1}
   mqCard(`Shoo the bees, then water the bud · flowers ${FL.n}/5`);
   if(FL.beds.every(b=>b.f.state==='done')){M.phase='talk';chime('step');for(const b of CB.beans.slice())beanDie(b,true);
    flwSay('Moomoo',["Three! Rose, sunflower, bougainvillea. Mama's going to cry.","The jasmine and the lavender are just over there. In the… oh. In the sprinklers.","They've gone haywire. Bonk the valves shut. I'm not allergic to water. Technically."],()=>{if(this.mine())this.startSpr()},MM.root)}}
  else if(M.phase==='spr'){flwSprTick(dt,t,P);let near=null,nd=1e9,off=0;for(const s of FL.sprs){if(!s.on){off++;continue}const d=Math.hypot(P.x-s.x,P.z-s.z);if(d<nd){nd=d;near=s}}
   if(near&&markers[0])markers[0].position.set(near.x,0,near.z);mqCard(`Jump the water, bonk the valves shut · ${off}/${FL.sprs.length}`);
   if(!near&&!FL.flowers.some(f=>f.state==='bloom'||f.state==='fly')){M.phase='talk';FL.n=5;flwBqShow();chime('step');
    flwSay('Moomoo',["Five! That's the bouquet. Let's g—","…Juju. Why is the ground moving."],()=>{if(this.mine())this.startBoss()},MM.root)}}
  else if(M.phase==='bossWalk'){const B=CB.boss;if(B&&Math.hypot(P.x-B.x,P.z-B.z)<B.AR+4.5&&!driving){M.phase='talk';
    flwSay('Abu Shawk',["WHO is picking flowers in MY garden?","Roses. Jasmine. Always the pretty ones. Nobody EVER picks the weed.","So I'll take that bouquet. It looks better on me."],()=>{if(!this.mine())return;FL.bqMode='boss';sfx('lose');mqHud('boss');$('mbn').textContent='Abu Shawk';const B2=CB.boss;if(B2){B2.st='rest';B2.t=.3}M.phase='boss';toast('Whack his seed pods back at him!')},B.g)}}
  else if(M.phase==='boss'){const B=CB.boss;if(B){if(markers[0])markers[0].position.set(B.x,0,B.z);$('mhb').style.width=Math.max(0,B.hp/B.hp0*100)+'%';
    mqCard(B.st==='dizzy'?"He's seeing stars! Hit him!":B.st==='whip'||B.st==='whipUp'?'Jump the vine!':'Whack his seed pods back at him')}}
  else if(M.phase==='wind'){if(driving){toggleCar();toast("Bouquets don't do seatbelts. On foot!")}flwSprTick(dt,t,P);const safe=flwWindTick(dt,t,P),g=FL.L.gate,d=Math.hypot(P.x-g[0],P.z-g[1]),W=FL.gust;
   if(!FL.half&&d<M.d0*.55&&W&&W.st==='calm'&&flwSneeze(()=>{FL.petals-=4;flwBqShow();flwBqPos(_fv1);splash(_fv1,6,FLC.boug,.9);toast('ACHOO! …sorry. SORRY.')}))FL.half=true;
   mqCard(`Bring the bouquet to Mama · petals ${Math.max(0,Math.round(FL.petals))}% · ${Math.round(d)} m`+(W&&W.st==='blow'?(safe?' · sheltered':' · TURN ROUND!'):''));
   if(FL.petals<25){M.phase='talk';FL.tries++;flwCbStop();flwSay('Moomoo',["That's… a bunch of stems, Juju.","Good thing Abu Shawk grows them back fast. One more time, from the water. I'll sit on the sprinkler tap."],()=>{if(!this.mine())return;scnFade(true);setTimeout(()=>{scnFade(false);if(!this.mine())return;flwToArena();this.startWind()},420)},MM.root);return}
   if(d<2.3&&!driving)this.finish()}}};
// test hook (for ?dbg): ends whatever is running the way a player would have. Call it again for the next thing.
function flwCheat(){const M=MS;if(!M.on||M.id!=='mama_flowers')return'not running';if(SC.on){scSkip();return'skipped the scene'}if(dlg){dlgNext();return'dialogue'}
 if(M.phase==='bees'){for(const b of CB.beans.slice())beanDie(b,true);for(const b of FL.beds)if(b.f.state==='bud'||b.f.state==='ready'){b.spawned=true;b.f.state='bloom';b.f.t=0}}
 else if(M.phase==='spr'){for(const s of FL.sprs)if(s.on)flwSprOff(s)}
 else if(M.phase==='bossWalk'){const B=CB.boss;if(B){her.position.x=B.x+B.AR+2;her.position.z=B.z}}
 else if(M.phase==='boss'){const B=CB.boss;if(B&&!B.gone&&B.st!=='lose'){B.hp=1;weedDizzy(B);weedHit('her')}}
 else if(M.phase==='wind'){const g=FL.L.gate;her.position.x=g[0]+1;her.position.z=g[1]+1}
 return M.phase||'waiting'}
// ================= Scenes =================
// Mama is the game's own Mama (from `people`), borrowed for the scene and put back after. ma = {pose, pw}
function flwMamaActor(mama,mB,ma){return(t,dt)=>{if(!mama||!mB||!mB.Hips)return;const p=typeof ma.pose==='function'?ma.pose(t,dt):ma.pose;ma.pw=Math.min(1,(ma.pw||0)+dt*5);if(p)poseApply(mB,mama.rotation.y,p,ma.pw)}}
function flwScene(name,build,done){const props=[];let mama=null;
 const fin=scnOnce(()=>{for(const o of props){try{o.parent&&o.parent.remove(o)}catch(e){}}if(FL.can)FL.can.visible=false;if(FL.mamaHome){const h=FL.mamaHome;try{h.m.position.copy(h.p);h.m.rotation.y=h.r}catch(e){}FL.mamaHome=null}
  try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote(name+' done',e)}});
 const bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{hbInit();flwSneezeEnd();if(!FL.L)flwLayout();const F=FL.L.F,hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},ma={pose:null,pw:0},mm=scnMM();mama=people.find(p=>p.userData.npc&&p.userData.npc.id==='mama'&&p.parent)||null;
  const mB=mama?bonesOf(mama):null,add=o=>{scene.add(o);props.push(o);MS.objs.push(o);return o};
  const place=(hp,mp,ap)=>{hs.pin=hp;hs.face=F.face+Math.PI;her.position.x=hp[0];her.position.z=hp[1];ps.face=her.rotation.y=F.face+Math.PI;
   if(mm){MM.goal=null;MM.hold={x:mp[0],z:mp[1],face:F.face+Math.PI};MM.root.position.x=mp[0];MM.root.position.z=mp[1];MM.face=F.face+Math.PI}
   if(mama){if(!FL.mamaHome)FL.mamaHome={m:mama,p:mama.position.clone(),r:mama.rotation.y};mama.position.set(ap[0],F.y,ap[1]);mama.rotation.y=F.face}};
  const steps=build({F,hs,ms,ma,mm,mama,mB,add,place});
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);ACT.extra.push(flwMamaActor(mama,mB,ma));scPlay(scnSteps(name,steps,bail),fin,()=>{});
 }catch(e){dbgNote(name,e);fin()}}
// ---- scene 1: "look at my garden" ----
function sceneFlwAsk(done){flwScene('flowers intro',({F,hs,ms,ma,mm,mama,mB,add,place})=>{let flag={};const v=new THREE.Vector3(),can=flwCan(),bee=add(beeMesh({})),bv=new THREE.Vector3();bee.visible=false;
  const hp=F.pt(.45,.4),mp=F.pt(-.8,.6),ap=F.pt(0,-1.3),wide=(k,cut)=>scnCam(F,3.2-.5*k,1.65,2.4-.3*k,0,1.2,-.45,cut);
  return[
   {dur:.45,enter(){scnFade(true)},exit(){place(hp,mp,ap);scnFade(false);wide(0,true)}},
   // 1 Mama, hands on hips
   {dur:3,enter(){scnPose(ma,POSES.hipsHands);scCap('Mama','Habibti! Jasmin! Come, come. Look at my garden.',2.8)},tick(k){wide(k)}},
   // 2 she points at the lagoon: bees, sprinklers
   {dur:3.4,enter(){scnPose(ma,{RA:[-.55,.12,.8],RF:[-.5,.18,.85]});scnCam(F,-3.4,1.7,-.7,.7,1.1,5,true);scCap('Mama','Bees. Everywhere. And my sprinklers have gone mad.',3);bee.visible=true},
    tick(k,dt,sec){scnCam(F,-3.4+.4*k,1.7,-.7,.7,1.1,5);if(mm){const a=sec*3.4;bee.position.set(MM.root.position.x+Math.cos(a)*.6,F.y+.95+.1*Math.sin(sec*7),MM.root.position.z+Math.sin(a)*.6);bee.rotation.y=-a}
     const w=bee.userData.wings,s=Math.sin(sec*40);w[0].rotation.z=.45+s*.5;w[1].rotation.z=-.45-s*.5}},
   // 3 the hay fever
   {dur:4.2,enter(){flag={};scnPose(ma,null);scnCam(F,-1.8,1.6,-.95,-.8,1.5,.6,true);scCap('Moomoo','A… a…',1.3);
     scnPose(ms,(t,dt)=>{const s=SC.st;return s<1.4?poseMix({},FLW_SNA,Math.min(1,s/.5)):s<2.2?poseMix(FLW_SNB,{},Math.min(1,(s-1.4)/.8)):null})},
    tick(k,dt,sec){if(mm&&sec<1.4){const a=sec*3.4+2;bee.position.set(MM.root.position.x+Math.cos(a)*.6,F.y+1.5,MM.root.position.z+Math.sin(a)*.6)}
     if(sec>=1.4&&!flag.a){flag.a=1;flwSneezeBang();scCap('Moomoo','ACHOO!',1);bv.set(Math.sin(F.face)*9,3,Math.cos(F.face)*9)}
     if(flag.a){bee.position.addScaledVector(bv,dt);bee.rotation.x+=dt*14}
     if(sec>=2.6&&!flag.b){flag.b=1;scCap('Moomoo',"…hay fever. I'm fine. I'm FINE.",1.6)}},
    exit(){bee.visible=false;scnPose(ms,null)}},
   // 4 the watering can changes hands
   {dur:3.8,enter(){flag={};wide(1,true);scnPose(ma,{RA:[-.2,-.25,.95],RF:[.05,.1,1]});scCap('Mama','Five flowers for my table, that is all I ask. Take my watering can.',3.4);can.visible=true},
    tick(k){wide(1);const give=k>=.5;if(give&&!flag.g){flag.g=1;sfx('grab');scnPose(hs,{RA:[-.2,-.3,.9],RF:[.05,.15,1]})}
     if(give&&HB.RightHand)handPos(HB,'Right',v);else if(mB&&mB.RightHand)handPos(mB,'Right',v);else v.set(hp[0],F.y+1,hp[1]);can.position.copy(v);can.rotation.set(0,F.face+(give?Math.PI:0),0);can.visible=true},
    exit(){can.visible=false;scnPose(hs,null);scnPose(ma,null)}},
   // 5 famous last words
   {dur:4.8,enter(){flag={};scnCam(F,1.9,1.5,2.2,.2,1.3,-.5,true);scCap('Juju','Five flowers. How hard can it be?',2.2);if(A.Nod){A.Nod.reset().play();anim.nodT=1.1}},
    tick(k,dt,sec){if(sec>=2.4&&!flag.a){flag.a=1;scnPose(ma,POSES.hipsHands);scCap('Mama','And if you see something big and spiky… that one is not mine.',2.4)}}}]},done)}
// ---- scene 2: the bouquet, the hug, tea, and one last sneeze ----
function sceneFlwGive(stars,done){flwScene('flowers gift',({F,hs,ms,ma,mm,mama,mB,add,place})=>{let flag={};const v=new THREE.Vector3(),v2=new THREE.Vector3(),q=flwBq(),PI=Math.PI;FL.on=true;FL.n=6;flwBqShow();
  const hp=F.pt(.3,.45),hug=F.pt(.12,-.72),mp=F.pt(-.95,.8),ap=F.pt(0,-1.3),tb=F.pt(-1.9,-.55),tea=F.pt(-1.75,.55),ty=F.y;
  // a little garden table: teapot, three glasses, a vase
  const T=add(new THREE.Group());T.position.set(tb[0],ty,tb[1]);fp(T,'cyl',0xfff1e0,.55,.05,.55,0,.74,0);fp(T,'cyl',0x8a5a3a,.05,.72,.05,0,.36,0);fp(T,'cyl',0x8a5a3a,.3,.04,.3,0,.02,0);
  fp(T,'sph',0xe85d75,.13,.11,.13,.22,.86,-.12);fp(T,'cone',0xe85d75,.03,.16,.03,.36,.88,-.12).rotation.z=-1.1;for(let i=0;i<3;i++)fp(T,'cyl',0xffd9a0,.035,.08,.035,-.05+i*.13,.81,.26-(i%2)*.1,0,{transparent:true,opacity:.85});
  fp(T,'cyl',0x7fd4ff,.07,.2,.07,-.24,.87,-.14,0,{transparent:true,opacity:.8});const vase=new THREE.Vector3(tb[0]-.24*Math.cos(0),ty+1.0,tb[1]-.14);T.visible=false;
  const line={3:'Habibti! Every petal! Even the bees let you?',2:'A little windswept. Like their gardener. I love them.',1:'They have… character. Like that weed in the middle. I love them.'}[stars]||'I love them.';
  const hands=(B,out)=>{handPos(B,'Left',out);handPos(B,'Right',v2);return out.add(v2).multiplyScalar(.5)},wide=(k,cut)=>scnCam(F,3-.5*k,1.6,2.3-.3*k,0,1.2,-.45,cut);
  return[
   {dur:.45,enter(){scnFade(true)},exit(){place(hp,mp,ap);T.visible=true;FL.bqMode='her';scnFade(false);wide(0,true)}},
   // 1 she made it
   {dur:3,enter(){scCap('Juju','For u, Mama. Picked, watered and fought for.',2.8)},tick(k){wide(k)}},
   // 2 the bouquet changes hands
   {dur:4,enter(){flag={};FL.bqMode='free';scnPose(hs,FLW_GIVE);scnPose(ma,FLW_GIVE);scnCam(F,1.7,1.45,.3,0,1.2,-.45,true)},
    tick(k){const u=scnEase((k-.12)/.33);if(HB.LeftHand&&HB.RightHand)hands(HB,v);else v.set(hp[0],F.y+1.1,hp[1]);if(mB&&mB.LeftHand&&mB.RightHand){hands(mB,_fv3);v.lerp(_fv3,u)}
     q.visible=true;q.position.copy(v);q.position.y-=.08;q.rotation.set(.3,F.face+PI*(1-u),0);q.scale.setScalar(1.5);
     if(k>=.45&&!flag.a){flag.a=1;sfx('grab');scnPose(hs,null);scnPose(ma,POSES.carry);chime('quest');scCap('Mama',line,3)}}},
   // 3 into the vase, and a hug
   {dur:3.6,enter(){flag={};q.position.copy(vase);q.rotation.set(0,F.face,0);q.scale.setScalar(1.7);sfx('grab');wide(1,true);scnPose(hs,FLW_HUG);scnPose(ma,FLW_HUG);scCap('Mama','Come here. Yalla, come here.',2.6)},
    tick(k,dt,sec){hs.pin=scnLerp(hp,hug,scnEase(k/.35));scnCam(F,2.5-.5*k,1.55,1.2,0,1.25,-.8);if(sec>=1.2&&!flag.h){flag.h=1;chime('heart')}},
    exit(){scnPose(hs,null);scnPose(ma,null);hs.pin=hp}},
   // 4 tea, and the sneeze nobody wanted
   {dur:6.2,enter(){flag={};if(mm){MM.hold={x:tea[0],z:tea[1],face:F.face+PI};MM.root.position.x=tea[0];MM.root.position.z=tea[1];MM.face=F.face+PI}scnCam(F,.9,1.5,1.9,-1.6,1.05,-.4,true);scCap('Mama','Tea. Sit. Both of you.',1.5)},
    tick(k,dt,sec){scnCam(F,.9-.3*k,1.5,1.9-.2*k,-1.6,1.05,-.4);
     if(sec>=1.6&&!flag.a){flag.a=1;scCap('Moomoo','A… a…',1);scnPose(ms,()=>FLW_SNA)}
     if(sec>=2.5&&!flag.b){flag.b=1;scCap('Mama',"Don't you dare.",1)}
     if(sec>=3.5&&!flag.c){flag.c=1;scnPose(ms,()=>FLW_SNB);flwSneezeBang();scCap('Moomoo','ACHOO!',1);for(let i=0;i<5;i++)splash(vase,5,FLN[i][1],1.1);FL.petals=55;flwBqShow();q.visible=true}
     if(sec>=4.3&&!flag.d){flag.d=1;scnPose(ms,null)}
     if(sec>=4.6&&!flag.e){flag.e=1;scCap('Mama','…Bless you, habibi. The petals were getting old anyway.',1.6)}},
    exit(){scnPose(ms,null)}},
   // 5 the weed gets the last word
   {dur:3,enter(){flag={};scnCam(F,-1.1,1.35,.5,-2.1,1.05,-.65,true);scCap('Abu Shawk','Best. Bouquet. Ever.',2.4)},tick(k,dt,sec){q.rotation.z=Math.sin(sec*8)*.08*(1-k);if(sec>=.4&&!flag.a){flag.a=1;chime('heart')}},
    exit(){FL.bqMode='hide';q.visible=false}}]},done)}
