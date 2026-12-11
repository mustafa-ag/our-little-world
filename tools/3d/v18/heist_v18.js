// ---------- v18 heist: "The Great Family Jewel Heist" (Edinburgh), a family comedy in which no crimes occur ----------
// stage 0 the completely normal idea (cutscene: the moustaches) · 1 Old Town at night: sneak past the neighbours' torches
// (tiptoe, hide by the bins) · 2 Fadwa's hallway: fairy-light tripwires, creaky boards, the robot hoover · 3 Grandma's
// safe: her song, stomped out on the play mat (cutscene: the safe opens, the cat wakes) · 4 boss: Mr Whiskers (bat wool
// at him, tickle him while he plays) · 5 the alarm clock: run back down the hall · 6 home to Mama (cutscene: the bangle,
// and the moustache goes in the drawer). The stage is kept in S.got.heist_stage; MISSIONS.jewel_heist.enter() resumes it.
const HST={IN:'fadwa_flat_in',CW:2,CL:24,RW:7,RL:38,AX:0,AZ:31,AR:5.2,st:[null,null],bg:null,duster:null,stache:0,stHand:0,stFree:0,bangle:0,bgFree:0,hide:0,
 nightSet:0,wasNight:false,wires:[],creaks:[],hoov:null,look:[],bins:[],course:null,tiles:[],safe:null,nap:null,zzz:null,yarn:[],drops:[],props:[],crouch:null};
const _hs={v:new THREE.Vector3(),u:new THREE.Vector3(),w:new THREE.Vector3(),f:new THREE.Vector3(),x:new THREE.Vector3(),m:new THREE.Matrix4(),z:new THREE.Vector3(0,0,1)};
{const _mi=mqInject;mqInject=function(){_mi();if(!GD||GD._hst)return;GD._hst=1;PLACES[HST.IN]={name:"Fadwa's flat · Edinburgh",region:'scot',interior:1};
  const OLD='q_family_jewel_heist',NEW='q_heist3d',at=GD.quests.findIndex(q=>q.id===OLD);
  GD.quests=GD.quests.filter(q=>q.id!==OLD);for(const q of GD.quests)if(q.requiresQuests)q.requiresQuests=[...new Set(q.requiresQuests.map(r=>r===OLD?NEW:r))];
  if(S.done.includes(OLD)&&!S.done.includes(NEW))S.done.push(NEW);if(S.active===OLD){S.active=null;S.step=0}
  (GD.memories.MEMORIES=GD.memories.MEMORIES||[]).push({id:'mem_heist',title:'The Great Family Jewel Heist',description:'Two moustaches, one very large cat, zero crimes.'});
  GD.quests.splice(at<0?GD.quests.length:at,0,{id:NEW,title:'The Great Family Jewel Heist',giver:'mama',intro:"Grandma's jewelry and my bangle are with Fadwa. Please do not get any ideas, habibti.",
   steps:[{type:'mission',target:'jewel_heist',hint:'Have a completely normal idea'}],
   complete:"Absolutely no crimes occurred. Mama's bangle is sparkling, Grandma's jewelry is safe, and that mustache is staying in the drawer.",
   rewardHearts:6,rewardCoins:30,rewardNpc:'fadwa',rewardRel:12,rewardMemory:'mem_heist'})}}
MQ_MENU.push({qid:'q_heist3d',title:'The Great Family Jewel Heist',place:'Edinburgh Old Town',loc:'edinburgh_oldtown',stageKey:'heist_stage',inside:HST.IN,exit:'edinburgh_oldtown'});
{const _bh=buildHome;buildHome=function(){if(LOC===HST.IN)return hstBuildFlat();_bh()}}
{const _tc=toggleCar;toggleCar=function(){if(LOC===HST.IN)return;_tc()}}
// ---- small props that live for the whole game once made: two moustaches, the bangle, the feather duster ----
function hstStacheMesh(){const g=new THREE.Group(),m=new THREE.MeshBasicMaterial({color:0x1c1410});
 for(const s of[-1,1]){const a=new THREE.Mesh(new THREE.SphereGeometry(.03,8,6),m);a.scale.set(1.5,.55,.6);a.position.set(s*.036,0,0);a.rotation.z=s*.28;g.add(a);
  const c=new THREE.Mesh(new THREE.SphereGeometry(.014,6,5),m);c.position.set(s*.086,.026,0);g.add(c)}return g}
function hstInit(){if(HST.st[0])return;for(let i=0;i<2;i++){const m=hstStacheMesh();m.visible=false;scene.add(m);HST.st[i]=m}
 HST.bg=new THREE.Mesh(new THREE.TorusGeometry(.05,.013,8,18),new THREE.MeshBasicMaterial({color:0xffd23f}));HST.bg.visible=false;scene.add(HST.bg);
 const d=new THREE.Group(),h=tMesh(new THREE.CylinderGeometry(.016,.02,.5,8),0x8a5a33);h.position.y=.25;d.add(h);
 for(const [x,y,z,r,c] of[[0,.62,0,.12,0xff8fc4],[.06,.54,.04,.09,0xffc2de],[-.06,.55,-.03,.09,0xff6fa5],[0,.72,0,.07,0xffc2de]]){const p=new THREE.Mesh(new THREE.SphereGeometry(r,10,8),toonMat(c));p.position.set(x,y,z);d.add(p)}
 d.visible=false;scene.add(d);HST.duster=d}
// Stuck to the Head bone's own axes (its +Z is the face, +Y the crown), read straight from its world matrix: her head turns to
// follow the camera and both of them get posed in cutscenes, so the body's facing angle is no use here. Offsets were tuned by eye:
// her rig has HeadTop_End (head joint at the neck), his Avaturn rig does not (head joint at lip height).
function hstStachePlace(g,B,face,vis){const h=B&&B.Head;g.visible=!!(vis&&h);if(!g.visible)return;const {v,u,w,f,x,m}=_hs;h.getWorldPosition(v);const e=h.matrixWorld.elements;
 u.set(e[4],e[5],e[6]).normalize();f.set(e[8],e[9],e[10]).normalize();let up=.012,fw=.112,sc=1.1;const top=B.HeadTop_End;
 if(top){top.getWorldPosition(w);const H=Math.max(.15,Math.min(.3,w.distanceTo(v)));up=H*.33;fw=H*.4;sc=H/.19*.6}
 g.position.copy(v).addScaledVector(u,up).addScaledVector(f,fw);x.crossVectors(u,f);m.makeBasis(x,u,f);g.quaternion.setFromRotationMatrix(m);g.scale.setScalar(sc)}
// every frame after the animation (from poseTick): stick the moustaches and the bangle on, keep the duster honest
function hstPose(t){if(!HST.st[0])return;const vis=her.visible&&!driving,mm=MM.ready&&MM.root.visible,{v,u}=_hs;
 if(HST.stHand&&mm&&MM.bones.RightHand){handPos(MM.bones,'Right',v);const c=Math.cos(MM.face),s=Math.sin(MM.face);
  HST.st.forEach((g,i)=>{const o=i?.1:-.1;g.visible=true;g.position.set(v.x+c*o,v.y+.07,v.z-s*o);g.rotation.set(0,MM.face,0);g.scale.setScalar(1.35)})}
 else{if(!(HST.stFree&1))hstStachePlace(HST.st[0],HB,ps.face,(HST.stache&1)&&vis);if(!(HST.stFree&2))hstStachePlace(HST.st[1],mm?MM.bones:null,MM.face,(HST.stache&2)&&mm)}
 if(!HST.bgFree){const hd=HB.LeftHand,fa=HB.LeftForeArm;HST.bg.visible=!!(HST.bangle&&vis&&hd&&fa);
  if(HST.bg.visible){hd.getWorldPosition(v);fa.getWorldPosition(u);u.sub(v).multiplyScalar(-1);if(u.lengthSq()>1e-6){u.normalize();HST.bg.quaternion.setFromUnitVectors(_hs.z,u)}HST.bg.position.copy(v).addScaledVector(u,-.03)}}
 if(HST.duster&&CB.tool!==HST.duster)HST.duster.visible=false}
{const _pt=poseTick;poseTick=function(dt,t){_pt(dt,t);try{hstPose(t)}catch(e){dbgNote('heist pose',e)}}}
// everything of ours goes when a mission stops (mqStop also runs before every enter(), so this must be cheap and safe to repeat)
function hstCleanup(){for(const o of HST.props){try{o.parent&&o.parent.remove(o)}catch(e){}}HST.props=[];
 HST.wires=[];HST.creaks=[];HST.hoov=null;HST.look=[];HST.bins=[];HST.yarn=[];HST.drops=[];HST.course=null;HST.hide=0;HST.stache=0;HST.stHand=0;HST.stFree=0;HST.bangle=0;HST.bgFree=0;
 for(const g of HST.st)if(g)g.visible=false;if(HST.bg)HST.bg.visible=false;if(HST.duster)HST.duster.visible=false;
 if(HST.crouch&&ACT.her===HST.crouch)ACT.her=null;
 if(HST.nightSet){HST.nightSet=0;if(night!==HST.wasNight)setNight(HST.wasNight)}}
{const _ms=mqStop;mqStop=function(k){try{hstCleanup()}catch(e){dbgNote('heist stop',e)}_ms(k)}}
function hstNight(){if(!HST.nightSet){HST.wasNight=night;HST.nightSet=1}if(!night)setNight(true)}
function hstTex(draw,w=256,h=256){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t}
// ---- Mr Whiskers: ~0.75 m long at scale 1, origin at his feet, faces +z ----
function hstCatMesh(){const g=new THREE.Group(),u=g.userData,O=0xf0983a,W=0xfff3e0,dark=new THREE.MeshBasicMaterial({color:0x1c1410}),yel=new THREE.MeshBasicMaterial({color:0xfff38a});u.eyes=[];u.lids=[];u.paws=[];
 const body=tMesh(new THREE.SphereGeometry(.3,14,10),O);body.scale.set(1,.85,1.45);body.position.set(0,.34,0);g.add(body);u.body=body;
 const chest=new THREE.Mesh(new THREE.SphereGeometry(.2,12,8),toonMat(W));chest.position.set(0,.3,.3);g.add(chest);
 const head=new THREE.Group();head.position.set(0,.62,.42);g.add(head);u.head=head;const hd=tMesh(new THREE.SphereGeometry(.23,14,10),O);hd.scale.set(1.1,.95,1);head.add(hd);
 for(const s of[-1,1]){const ear=new THREE.Mesh(new THREE.ConeGeometry(.09,.17,4),toonMat(O));ear.position.set(s*.14,.22,0);ear.rotation.z=-s*.2;head.add(ear);
  const e=new THREE.Mesh(new THREE.SphereGeometry(.055,10,8),yel);e.position.set(s*.1,.03,.19);head.add(e);const p=new THREE.Mesh(new THREE.SphereGeometry(.03,8,6),dark);p.scale.set(.5,1.25,1);p.position.set(s*.1,.03,.236);head.add(p);u.eyes.push(e,p);
  const lid=new THREE.Mesh(new THREE.BoxGeometry(.11,.02,.02),dark);lid.position.set(s*.1,.03,.215);lid.rotation.z=s*.15;head.add(lid);u.lids.push(lid);
  for(const k of[-1,1]){const wh=new THREE.Mesh(new THREE.BoxGeometry(.2,.008,.008),dark);wh.position.set(s*.2,-.05+k*.02,.17);wh.rotation.z=s*k*.18;head.add(wh)}
  for(const z of[.34,-.3]){const paw=new THREE.Mesh(new THREE.SphereGeometry(.085,8,6),toonMat(W));paw.position.set(s*.16,.07,z);g.add(paw);u.paws.push(paw)}}
 const nose=new THREE.Mesh(new THREE.SphereGeometry(.03,8,6),new THREE.MeshBasicMaterial({color:0xff8fa3}));nose.position.set(0,-.03,.23);head.add(nose);
 const tail=new THREE.Group();tail.position.set(0,.42,-.4);for(let i=0;i<5;i++){const s=new THREE.Mesh(new THREE.SphereGeometry(.075-.007*i,8,6),toonMat(i===4?W:O));s.position.set(0,.11*i,-.03*i*i*.3);tail.add(s)}g.add(tail);u.tail=tail;
 hstCatEyes(g,true);return g}
function hstCatEyes(g,open){for(const e of g.userData.eyes)e.visible=open;for(const l of g.userData.lids)l.visible=!open}
// ---- Fadwa's flat: a hallway (x ±2, z 0..24) that opens into her room (x ±7, z 24..38). Built by code, like the mall ----
function hstBuildFlat(){clearCity();const {CW,CL,RW,RL}=HST,H=7;// tall walls: the camera can never rise over them
 CITY={spawn:[0,3],pois:[],buildings:[],roadLines:[],footLines:[],land:[]};water.visible=false;car.visible=false;
 lands=[{p:[[[-CW,0],[CW,0],[CW,CL],[RW,CL],[RW,RL],[-RW,RL],[-RW,CL],[-CW,CL]]],bb:[-RW,0,RW,RL]}];
 const add=(m,x,y,z)=>{m.position.set(x,y,z);cityGroup.add(m);return m},bx=(w,h,d,c,x,y,z,o)=>add(new THREE.Mesh(new THREE.BoxGeometry(w,h,d),toonMat(c,o)),x,y,z);
 const ft=hstTex((x,w,h)=>{x.fillStyle='#b98a5e';x.fillRect(0,0,w,h);for(let i=0;i<8;i++){x.fillStyle=i%2?'#a97c52':'#c4966c';x.fillRect(i*32,0,31,h);x.fillStyle='rgba(60,35,20,.4)';x.fillRect(i*32+31,0,1,h);x.fillRect(i*32,(i*67)%h,31,2)}});
 ft.wrapS=ft.wrapT=THREE.RepeatWrapping;ft.repeat.set(7,10);const floor=add(new THREE.Mesh(new THREE.PlaneGeometry(RW*2,RL).rotateX(-Math.PI/2),toonMat(0xffffff,{map:ft})),0,.005,RL/2);floor.receiveShadow=true;
 bx(120,1,140,0x241f2b,0,-.52,RL/2);
 // walls (the pictures are thin boxes; the collision solids reach far outside so the camera can never get behind a wall)
 const WC=0x5b6b82,WR=0x7a6485;for(const s of[-1,1]){bx(RW-CW,H,CL,WC,s*(CW+(RW-CW)/2),H/2,CL/2);bx(1,H,RL-CL,WR,s*(RW+.5),H/2,(CL+RL)/2)}
 bx(RW*2+2,H,1,WC,0,H/2,-.5);bx(RW*2+2,H,1,WR,0,H/2,RL+.5);
 mallSolid(-RW-15,-15,-CW,CL,H);mallSolid(CW,-15,RW+15,CL,H);mallSolid(-CW-1,-15,CW+1,0,H);mallSolid(-RW-15,CL,-RW,RL+15,H);mallSolid(RW,CL,RW+15,RL+15,H);mallSolid(-RW-15,RL,RW+15,RL+15,H);
 bx(1.1,2.2,.08,0x7a2f3a,0,1.1,.05);add(new THREE.Mesh(new THREE.SphereGeometry(.05,8,6),toonMat(0xffc23f)),.4,1.05,.12);bx(1,.02,.6,0x3aa76d,0,.02,.7);
 const fc=[0xff8fc4,0x7fd4ff,0xffd36b,0x8cf5b0,0xc79bff,0xff8a5c];for(let i=0;i<6;i++){const s=i%2?1:-1;bx(.05,.8,.62,0xfff3e0,s*(CW-.03),1.75,3.5+i*3.6);bx(.06,.6,.44,fc[i],s*(CW-.04),1.75,3.5+i*3.6)}
 bx(.3,.4,1.2,0x8a5a33,-CW+.17,.2,1.6);
 // her room: the bed (and Fadwa, fast asleep), a wardrobe, the window, the play mat, Grandma's safe with a cat on it
 bx(3.2,.45,2.2,0x8a5a33,-5.2,.225,36.6);bx(3,.24,2,0xfff3e0,-5.2,.56,36.6);bx(2.1,.2,2.04,0xc79bff,-4.7,.74,36.6);bx(.7,.16,1.1,0xffffff,-6.3,.74,36.6);bx(.2,1.2,2.2,0x6b4f3a,-6.85,.6,36.6);
 add(new THREE.Mesh(new THREE.SphereGeometry(.17,12,10),toonMat(0xe6b58c)),-6.2,.9,36.6);{const hair=add(new THREE.Mesh(new THREE.SphereGeometry(.19,12,10),toonMat(0x2a1c14)),-6.3,.92,36.6);hair.scale.set(1.2,1,1.5)}
 mallSolid(-6.9,35.4,-3.5,37.9,1);
 HST.zzz=new THREE.Sprite(new THREE.SpriteMaterial({map:hstTex((x,w,h)=>{x.fillStyle='#fff';x.font='700 120px Fredoka,system-ui,sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText('Zzz',w/2,h/2)}),transparent:true,depthWrite:false}));HST.zzz.scale.set(.9,.9,1);add(HST.zzz,-5.9,1.7,36.4);
 bx(2.4,2.7,.9,0x6b4f3a,-5.6,1.35,24.6);for(const s of[-1,1])add(new THREE.Mesh(new THREE.SphereGeometry(.05,8,6),toonMat(0xffc23f)),-5.6+s*.12,1.35,25.08);mallSolid(-6.85,24,-4.35,25.1,2.7);
 {const win=new THREE.Mesh(new THREE.PlaneGeometry(2.6,1.9),new THREE.MeshBasicMaterial({map:hstTex((x,w,h)=>{x.fillStyle='#1a2140';x.fillRect(0,0,w,h);x.fillStyle='#fff6c8';x.beginPath();x.arc(w*.68,h*.36,34,0,7);x.fill();x.fillStyle='#fff';for(let i=0;i<24;i++)x.fillRect((i*83)%w,(i*47)%h,2,2);x.strokeStyle='#fff3e0';x.lineWidth=10;x.strokeRect(5,5,w-10,h-10);x.beginPath();x.moveTo(w/2,0);x.lineTo(w/2,h);x.stroke()})}));win.rotation.y=Math.PI;add(win,-1,2.4,RL-.03)}
 bx(.3,1.6,2.2,0x8a5a33,6.82,.8,29);for(let i=0;i<3;i++)add(new THREE.Mesh(new THREE.CylinderGeometry(.1,.07,.3,10),toonMat(fc[i])),6.75,1.75,28.3+i*.7);
 {const cb=add(new THREE.Mesh(new THREE.CylinderGeometry(.5,.55,.16,16),toonMat(0xff8fc4)),5.6,.08,25.4);cb.receiveShadow=true}
 HST.tiles=[];const tc=[0xff6fa5,0x7fd4ff,0xffd36b,0x8cf5b0,0xc79bff,0xff8a5c];bx(6,.03,4.2,0xfff3e0,0,.02,30.5);
 for(let i=0;i<6;i++){const x=(i%3-1)*1.9,z=29.55+((i/3)|0)*1.9,m=new THREE.Mesh(new THREE.BoxGeometry(1.7,.05,1.7),new THREE.MeshToonMaterial({color:tc[i],gradientMap:TOON_G,emissive:tc[i],emissiveIntensity:0}));add(m,x,.045,z);HST.tiles.push({m,x,z,lit:0})}
 {const g=new THREE.Group(),body=tMesh(new THREE.BoxGeometry(1.2,1.2,.8),0x4a4f5c);body.position.set(0,.6,.05);g.add(body);
  const ins=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({color:0x15121c}));ins.rotation.y=Math.PI;ins.position.set(0,.6,-.353);g.add(ins);const piv=new THREE.Group();piv.position.set(-.55,.6,-.47);g.add(piv);
  const door=new THREE.Mesh(new THREE.BoxGeometry(1.1,1.08,.08),toonMat(0x6b7280));door.position.set(.55,0,0);piv.add(door);const dial=new THREE.Group();dial.position.set(.55,0,-.06);piv.add(dial);
  const dc=new THREE.Mesh(new THREE.CylinderGeometry(.17,.17,.05,16).rotateX(Math.PI/2),toonMat(0xd9dde6));dial.add(dc);const dm=new THREE.Mesh(new THREE.BoxGeometry(.03,.13,.06),new THREE.MeshBasicMaterial({color:0xe23b3b}));dm.position.y=.09;dial.add(dm);
  const gems=new THREE.Group();[[0,.45,0xffd23f],[-.28,.38,0xff6fa5],[.28,.4,0x7fd4ff],[.08,.78,0xffd23f],[-.22,.8,0x8cf5b0],[.3,.72,0xff8a5c]].forEach(([x,y,c])=>{const j=new THREE.Mesh(new THREE.OctahedronGeometry(.08,0),new THREE.MeshBasicMaterial({color:c}));j.position.set(x,y,-.39);j.scale.z=.4;gems.add(j)});g.add(gems);
  add(g,3.6,0,37.1);mallSolid(2.95,36.6,4.25,37.9,1.3);HST.safe={g,piv,dial,gems,open:0}}
 HST.nap=hstCatMesh();HST.nap.scale.set(.9,.62,.9);HST.nap.rotation.y=Math.PI;hstCatEyes(HST.nap,false);add(HST.nap,3.6,1.2,37.1);
 for(const [x,y,z,i] of[[0,2.8,12,7],[0,3.2,31,10]]){const l=new THREE.PointLight(0xffd9a8,i,20,1.6);l.position.set(x,y,z);cityGroup.add(l)}
 her.position.set(0,0,3);her.visible=true;driving=false;ps.face=0;yaw=Math.PI;pitch=.24;camDist=Math.min(Math.max(camDist,4),5.5)}
// ---- the hallway: fairy-light tripwires, creaky boards, the robot hoover ----
const HS_BULB=[0xff6fa5,0xffd36b,0x7fd4ff,0x8cf5b0,0xc79bff];
function hstWires(escape){for(const w of HST.wires)w.g.parent&&w.g.parent.remove(w.g);HST.wires=[];const W=HST.CW*2;
 const defs=escape?[[4.4,'low'],[12.6,'low'],[17,'low'],[21.4,'low']]:[[8,'low'],[10.6,'blink',2.8,0],[13.4,'low'],[14.3,'low'],[17,'gap'],[20,'blink',2.2,.9],[22.3,'low']];
 const bar=new THREE.CylinderGeometry(.018,.018,1,6).rotateZ(Math.PI/2),bulb=new THREE.SphereGeometry(.055,8,6);
 for(const [z,type,per,ph] of defs){const g=new THREE.Group(),mat=new THREE.MeshBasicMaterial({color:0xfff3c8,transparent:true}),bars=[],bulbs=[],ys=type==='low'?[.32]:[.42,1.0];
  for(const y of ys){const n=type==='gap'?2:1;for(let k=0;k<n;k++){const b=new THREE.Mesh(bar,mat);b.position.y=y;b.scale.x=W;g.add(b);bars.push(b)}
   for(let i=0;i<5;i++){const bm=new THREE.MeshBasicMaterial({color:HS_BULB[(i+((z*3)|0))%5],transparent:true}),b=new THREE.Mesh(bulb,bm);b.position.set(-W/2+.4+i*(W-.8)/4,y-.07,0);g.add(b);bulbs.push(b)}}
  g.position.set(0,0,z);mqAdd(g);HST.wires.push({g,z,type,mat,bars,bulbs,per:per||0,ph:ph||0,on:true,gx:0,cd:0,flash:0})}}
function hstWireTick(dt,t){for(const w of HST.wires){if(w.cd>0)w.cd-=dt;if(w.flash>0)w.flash-=dt;
  if(w.type==='blink'){const u=((t+w.ph)%w.per)/w.per;w.on=u<.56;const warn=u>.9||(u>.46&&u<.56);w.mat.opacity=w.on?1:.1;for(const b of w.bulbs){b.material.opacity=w.on?(warn&&Math.sin(t*30)>0?.4:1):.12}}
  else if(w.type==='gap'){w.gx=Math.sin(t*.9+w.z)*1.15;const L=HST.CW,a=w.gx-.7,b=w.gx+.7;w.bars.forEach((m,i)=>{const left=i%2===0,x0=left?-L:b,x1=left?a:L;m.scale.x=Math.max(.01,x1-x0);m.position.x=(x0+x1)/2});for(const b2 of w.bulbs)b2.visible=Math.abs(b2.position.x-w.gx)>.75}
  w.mat.color.setHex(w.flash>0?0xff4f5e:0xfff3c8)}}
// did she just cross a lit wire? Returns the wire she tripped, or null
function hstWireHit(z0,P){for(const w of HST.wires){if(w.cd>0||(z0<w.z)===(P.z<w.z))continue;
  const hit=w.type==='low'?P.y<.45:w.type==='blink'?w.on:Math.abs(P.x-w.gx)>.62;if(hit){w.cd=1;w.flash=.6;return w}}return null}
function hstCreaks(){HST.creaks=[];for(const [z0,z1] of[[4,6.4],[17.6,19]]){const m=new THREE.Mesh(new THREE.PlaneGeometry(HST.CW*2,z1-z0).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0x4a2f1c,transparent:true,opacity:.55,depthWrite:false}));m.position.set(0,.012,(z0+z1)/2);mqAdd(m);HST.creaks.push({z0,z1,cd:0})}}
function hstHooverMesh(){const g=new THREE.Group(),b=tMesh(new THREE.CylinderGeometry(.34,.36,.12,20),0x33343c);b.position.y=.08;g.add(b);const top=new THREE.Mesh(new THREE.CylinderGeometry(.16,.16,.03,16),toonMat(0x8cf5b0));top.position.y=.155;g.add(top);
 const eye=new THREE.Mesh(new THREE.SphereGeometry(.035,8,6),new THREE.MeshBasicMaterial({color:0x8cf5b0}));eye.position.set(0,.1,.34);g.add(eye);return g}
function hstHoover(z,amp,spd,cat){if(HST.hoov)HST.hoov.g.parent&&HST.hoov.g.parent.remove(HST.hoov.g);const g=hstHooverMesh();if(cat){const c=hstCatMesh();c.scale.setScalar(.75);c.position.y=.15;g.add(c)}mqAdd(g);HST.hoov={g,x:0,z,amp,spd,ph:Math.random()*6,cd:0};g.position.set(0,0,z)}
// returns true when it bumps into her
function hstHooverTick(dt,P){const h=HST.hoov;if(!h)return false;const px=h.x;h.ph+=dt*h.spd;h.x=Math.sin(h.ph)*h.amp;h.g.position.set(h.x,0,h.z);h.g.rotation.y=h.x>px?Math.PI/2:-Math.PI/2;h.cd-=dt;
 if(h.cd<=0&&Math.hypot(P.x-h.x,P.z-h.z)<.68&&P.y<.3){h.cd=1.1;sfx('bonk');const dz=P.z>=h.z?1:-1;if(walkable(P.x,P.z+dz*.8)&&!inBuilding(P.x,P.z+dz*.8,.45))P.z+=dz*.8;return true}return false}
// ---- Old Town: the course, the neighbours and their torches, the bins ----
function hstCourse(){const P=her.position,a=[P.x,P.z],g0=groundAt(P.x,P.z);
 const flat=p=>{for(let f=0;f<=1.001;f+=.1){const q=pathAt(p,f);if(Math.abs(groundAt(q[0],q[1])-g0)>2.2)return false}return true};
 const c=freeNear(P.x,P.z,34,62,0,1.2).sort((u,v)=>Math.abs(Math.hypot(u[0]-P.x,u[1]-P.z)-46)-Math.abs(Math.hypot(v[0]-P.x,v[1]-P.z)-46));
 for(let i=0;i<c.length&&i<6;i++){const path=navPath(a[0],a[1],c[i][0],c[i][1],28);if(!path)continue;const L=pathLen(path);if(L>38&&L<100&&flat(path))return{path,L}}
 let bd=0,bp=a;for(let k=0;k<16;k++){const an=k/16*6.283;let d=0;while(d<44&&navOk(P.x+Math.sin(an)*(d+2),P.z+Math.cos(an)*(d+2))&&Math.abs(groundAt(P.x+Math.sin(an)*(d+2),P.z+Math.cos(an)*(d+2))-g0)<2.2)d+=2;if(d>bd){bd=d;bp=[P.x+Math.sin(an)*d,P.z+Math.cos(an)*d]}}
 return{path:[a,bp],L:bd}}
const HS_LOOK=[['Mrs McTavish',"Is that… a MOUSTACHE? At this hour? I'm phoning Fadwa!"],['The ghost tour guide','And on your left, ladies and gentlemen: two VERY suspicious pirates!'],['The night bagpiper','*HOOOONK* Intruders! *honk* Moustached intruders!']];
function hstSneakBuild(){const C=HST.course,p=C.path;HST.look=[];HST.bins=[];if(C.L<16)return;
 const side=(f,off)=>{const q=pathAt(p,f),q2=pathAt(p,Math.min(1,f+.04)),dx=q2[0]-q[0],dz=q2[1]-q[1],l=Math.hypot(dx,dz)||1,nx=dz/l,nz=-dx/l;
  for(const s of[off,-off,off*.6,-off*.6]){const x=q[0]+nx*s,z=q[1]+nz*s;if(walkable(x,z)&&!inBuilding(x,z,.7))return{x,z,q,ok:true}}return{x:q[0],z:q[1],q,ok:false,dir:Math.atan2(-dx,-dz)}};
 const fs=C.L>44?[.28,.53,.78]:[.36,.72];fs.forEach((f,i)=>{const s=side(f,i%2?-3.4:3.4);let g=null;try{g=pplMake(pplRandLook(Math.random,'scot'),'heist:'+i)}catch(e){}
  if(!g){g=new THREE.Group();const b=tMesh(new THREE.CylinderGeometry(.24,.3,1.5,10),0x2f3e52);b.position.y=.75;g.add(b);const h=tMesh(new THREE.SphereGeometry(.2,12,10),0xe6b58c);h.position.y=1.7;g.add(h)}
  const R=6.5,half=.38,cone=new THREE.Mesh(new THREE.CircleGeometry(R,18,-Math.PI/2-half,half*2).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0xffe08a,transparent:true,opacity:.26,depthWrite:false,side:THREE.DoubleSide,fog:false}));cone.position.y=.12;g.add(cone);
  const lamp=new THREE.Mesh(new THREE.SphereGeometry(.09,8,6),new THREE.MeshBasicMaterial({color:0xfff3c8}));lamp.position.set(.28,1.05,.34);g.add(lamp);
  const y=groundAt(s.x,s.z);g.position.set(s.x,y,s.z);mqAdd(g);
  HST.look.push({g,cone,x:s.x,z:s.z,y,R,half,base:s.ok?Math.atan2(s.q[0]-s.x,s.q[1]-s.z):s.dir,amp:s.ok?.8:1.2,ph:i*2.1,spd:.8+i*.12,hot:0,name:HS_LOOK[i][0],line:HS_LOOK[i][1]})});
 (C.L>44?[.15,.41,.66,.9]:[.2,.54,.88]).forEach((f,i)=>{const s=side(f,i%2?2.6:-2.6);if(!s.ok)return;const g=new THREE.Group(),b=tMesh(new THREE.BoxGeometry(.62,1,.72),0x2f6b4a);b.position.y=.5;g.add(b);const lid=new THREE.Mesh(new THREE.BoxGeometry(.68,.08,.78),toonMat(0x24523a));lid.position.y=1.04;g.add(lid);
  const ring=new THREE.Mesh(new THREE.RingGeometry(1.15,1.3,28).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0x8cf5b0,transparent:true,opacity:.55,depthWrite:false,fog:false}));ring.position.y=.1;g.add(ring);
  g.position.set(s.x,groundAt(s.x,s.z),s.z);mqAdd(g);HST.bins.push({g,x:s.x,z:s.z})});
 {const e=p[p.length-1],g=new THREE.Group(),mat=new THREE.Mesh(new THREE.BoxGeometry(1.1,.04,.7),toonMat(0x3aa76d));mat.position.y=.03;g.add(mat);const post=tMesh(new THREE.CylinderGeometry(.05,.06,2.4,8),0x22242a);post.position.set(.9,1.2,0);g.add(post);
  const gl=new THREE.Mesh(new THREE.SphereGeometry(.16,10,8),new THREE.MeshBasicMaterial({color:0xffe08a}));gl.position.set(.9,2.5,0);g.add(gl);g.position.set(e[0],groundAt(e[0],e[1]),e[1]);mqAdd(g)}}
// ---- the play mat (Grandma's song) ----
const HS_NOTE=[523,587,659,784,880,1047];
function hstTileAt(P){for(let i=0;i<HST.tiles.length;i++){const T=HST.tiles[i];if(Math.abs(P.x-T.x)<.86&&Math.abs(P.z-T.z)<.86)return i}return -1}
function hstTileLit(i,sec){const T=HST.tiles[i];if(!T)return;T.lit=sec;scnTone(HS_NOTE[i],.3,.07,'triangle')}
function hstTilesTick(dt){for(const T of HST.tiles){if(T.lit>0)T.lit-=dt;T.m.material.emissiveIntensity=T.lit>0?1.3:0;T.m.position.y=T.lit>0?.03:.045}}
// ---- the cat fight: wool, vases, and the cat himself ----
function hstYarnSpawn(){const B=CB.boss;if(!B)return;const cols=[0xff6fa5,0x7fd4ff,0x8cf5b0];let x=B.ax,z=B.az;
 for(let k=0;k<12;k++){const a=Math.random()*6.283,r=1.6+Math.random()*(B.AR-2.6);x=B.ax+Math.sin(a)*r;z=B.az+Math.cos(a)*r;if(Math.hypot(x-B.x,z-B.z)>2.6&&Math.hypot(x-her.position.x,z-her.position.z)>1.5&&!HST.yarn.some(y=>Math.hypot(y.x-x,y.z-z)<1.6))break}
 const g=new THREE.Group(),b=tMesh(new THREE.SphereGeometry(.2,12,10),cols[HST.yarn.length%3]);b.position.y=.2;g.add(b);const ring=new THREE.Mesh(new THREE.RingGeometry(.3,.38,20).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0xfff3c8,transparent:true,opacity:.7,depthWrite:false}));ring.position.y=.03;g.add(ring);
 g.position.set(x,0,z);CB.root.add(g);HST.yarn.push({g,b,x,z,vx:0,vz:0,col:cols[HST.yarn.length%3]})}
function hstYarnTick(dt){const B=CB.boss,M=MS;if(!B||B.gone)return;if(HST.yarn.length<3){M.yarnT=(M.yarnT||0)-dt;if(M.yarnT<=0){hstYarnSpawn();M.yarnT=2.2}}
 for(const y of HST.yarn.slice()){const sp=Math.hypot(y.vx,y.vz);if(sp<.05)continue;y.x+=y.vx*dt;y.z+=y.vz*dt;const k=Math.max(0,1-dt*1.1);y.vx*=k;y.vz*=k;y.b.rotation.x+=sp*dt*4;
  const dx=y.x-B.ax,dz=y.z-B.az,d=Math.hypot(dx,dz),m=B.AR+.4;if(d>m){const nx=dx/d,nz=dz/d,dot=y.vx*nx+y.vz*nz;if(dot>0){y.vx-=2*dot*nx;y.vz-=2*dot*nz;y.vx*=.6;y.vz*=.6}y.x=B.ax+nx*m;y.z=B.az+nz*m}
  y.g.position.set(y.x,0,y.z);if(sp<.7){y.vx=y.vz=0;continue}
  if(Math.hypot(y.x-B.x,y.z-B.z)<B.rad+.35&&B.y<.6){if(B.st==='stalk'||B.st==='crouch'||B.st==='land'||B.st==='tired'||B.st==='yowl'){
    B.st='dizzy';B.t=0;B.took=0;B.mmHit=false;B.mark.visible=false;sfx('pop');_hv.set(y.x,.5,y.z);splash(_hv,12,y.col,1.2);CB.root.remove(y.g);HST.yarn=HST.yarn.filter(q=>q!==y);M.yarnT=2.4;cbTip('wool','He loves it! Tickle him!',3)}
   else if(B.st!=='dizzy'){y.vx*=-.7;y.vz*=-.7;sfx('boing')}}}}
function hstVase(x,z){const mark=new THREE.Mesh(new THREE.CircleGeometry(.95,20).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0xff3b3b,transparent:true,opacity:.2,depthWrite:false})),v=new THREE.Mesh(new THREE.CylinderGeometry(.16,.1,.4,10),toonMat(HS_BULB[(Math.random()*5)|0]));
 mark.position.set(x,.06,z);v.position.set(x,6,z);CB.root.add(mark);CB.root.add(v);HST.drops.push({mark,v,x,z,t:0})}
function hstDropsTick(dt,P){for(const d of HST.drops.slice()){d.t+=dt;const k=Math.min(1,d.t/1.15);d.mark.material.opacity=.2+.45*k;d.mark.scale.setScalar(.5+.5*k);d.v.position.y=6*(1-k*k)+.2;d.v.rotation.z+=dt*5;
  if(k>=1){if(Math.hypot(P.x-d.x,P.z-d.z)<1.05&&P.y<1.2)cbHurt(d.x,d.z,6);sfx('thud');_hv.set(d.x,.3,d.z);splash(_hv,10,0xfff3e0,1.1);CB.root.remove(d.mark);CB.root.remove(d.v);HST.drops=HST.drops.filter(q=>q!==d)}}}
function hstCatSpawn(){cbInit();const g=hstCatMesh(),B={g,x:2.6,z:34.4,ax:HST.AX,az:HST.AZ,AR:HST.AR,y:0,vy:0,vx:0,vz:0,hp:9,hp0:9,stage:0,st:'idle',t:0,face:Math.PI,gone:false,S:.9,S1:2.1,rad:.9,tx:0,tz:0,took:0,mmHit:false,n:0,stalkT:1.6,cd:0,walk:0,za:0,fired:0,pulse:0,tickFn:hstCatTick,hitFn:hstCatHit,name:'Mr Whiskers'};
 CB.root.add(g);B.stars=new THREE.Group();for(let i=0;i<3;i++){const s=new THREE.Mesh(new THREE.OctahedronGeometry(.14,0),new THREE.MeshBasicMaterial({color:0xff6fa5}));s.position.set(Math.cos(i*2.094)*.8,0,Math.sin(i*2.094)*.8);B.stars.add(s)}B.stars.visible=false;CB.root.add(B.stars);
 B.mark=new THREE.Mesh(new THREE.RingGeometry(.8,1.1,36).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0xff3b3b,transparent:true,opacity:.75,depthWrite:false}));B.mark.visible=false;CB.root.add(B.mark);
 g.position.set(B.x,0,B.z);g.rotation.y=B.face;g.scale.setScalar(B.S);CB.boss=B;return B}
function hstCatGo(){const B=CB.boss;if(B){B.st='stalk';B.t=0;B.stalkT=1.8}}
function hstCatReset(){const B=CB.boss;if(!B)return;B.hp=B.hp0-B.stage*3;B.x=2.6;B.z=34.4;B.y=0;B.st='stalk';B.t=0;B.stalkT=2.2;B.n=0;B.stars.visible=false;B.mark.visible=false;
 for(const d of HST.drops){CB.root.remove(d.mark);CB.root.remove(d.v)}HST.drops=[];her.position.x=0;her.position.z=26.6;cbLives()}
function hstCatHit(who){const B=CB.boss;if(!B||B.gone||B.st==='lose'||B.st==='pop')return;
 if(B.st!=='dizzy'){if(who!=='mm'){sfx('boing');cbTip('cross',"He's too cross! Bat a ball of wool at him first.",4)}return}
 if(who==='mm'){if(B.mmHit)return;B.mmHit=true}else{if(B.took>=3)return;B.took++}
 B.hp--;sfx('pop');B.pulse=.22;_hv.set(B.x,B.rad+.4,B.z);splash(_hv,10,0xff8fc4,1.2);
 if(B.hp<=0){B.st='lose';B.t=0;B.S1=.9;B.stars.visible=false;chime('heart')}
 else if(B.hp===6||B.hp===3){B.stage++;B.st='pop';B.t=0;B.S1+=.3;B.stars.visible=false;sfx('ouch');toast(B.stage===1?'He fluffed up!':'Maximum floof!');const P=her.position,d=Math.hypot(P.x-B.x,P.z-B.z)||1;CB.kb={x:(P.x-B.x)/d*8,z:(P.z-B.z)/d*8,t:.22}}}
function hstCatTick(B,dt,t,P){B.t+=dt;B.cd-=dt;const toP=Math.atan2(P.x-B.x,P.z-B.z),g=B.g,u=g.userData;let sy=1,rz=0,rx=0,hx=0;B.S+=(B.S1-B.S)*Math.min(1,dt*3);B.rad=.42*B.S;
 const clampA=(x,z)=>{const dx=x-B.ax,dz=z-B.az,d=Math.hypot(dx,dz),m=B.AR-.9;return d>m?[B.ax+dx/d*m,B.az+dz/d*m]:[x,z]},dP=Math.hypot(P.x-B.x,P.z-B.z);
 const next=()=>{B.st='stalk';B.t=0;B.stalkT=1.5+Math.random()*1.1-B.stage*.2};
 if(B.st==='idle'){B.face=angLerp(B.face,toP,dt*3)}
 else if(B.st==='stalk'){B.face=angLerp(B.face,toP,dt*5);if(dP>B.rad+1){const v=1.9+B.stage*.4;[B.x,B.z]=clampA(B.x+Math.sin(B.face)*v*dt,B.z+Math.cos(B.face)*v*dt);B.walk+=dt*9}
  if(dP<B.rad+.75&&B.cd<=0&&P.y<1){if(cbHurt(B.x,B.z,7))B.cd=1.3}
  if(B.t>B.stalkT){B.st='crouch';B.t=0;[B.tx,B.tz]=clampA(P.x,P.z)}}
 else if(B.st==='crouch'){sy=1-.24*Math.min(1,B.t/.5);rz=Math.sin(t*34)*.05;B.face=angLerp(B.face,toP,dt*6);if(B.t<.55)[B.tx,B.tz]=clampA(P.x,P.z);
  B.mark.visible=true;B.mark.position.set(B.tx,.07,B.tz);B.mark.scale.setScalar(B.rad*(1.2+Math.sin(t*14)*.08));
  if(B.t>=.95-B.stage*.1){const T=.62;B.vx=(B.tx-B.x)/T;B.vz=(B.tz-B.z)/T;B.vy=22*T/2;B.y=.01;B.st='pounce';B.t=0;sfx('swing');cbTip('pounce','He pounces where the ring is. Move!',9)}}
 else if(B.st==='pounce'){B.vy-=22*dt;B.y+=B.vy*dt;B.x+=B.vx*dt;B.z+=B.vz*dt;rx=-.5+B.t*1.6;
  if(B.y<=0&&B.vy<0){B.y=0;B.mark.visible=false;CB.shake=.25;sfx('thud');if(dP<B.rad+.6&&P.y<1)cbHurt(B.x,B.z,8);B.n++;B.st='land';B.t=0}}
 else if(B.st==='land'){sy=.82+.18*Math.min(1,B.t/.4);if(B.t>1){if(B.stage>=2&&B.n%3===0){B.st='zoomWind';B.t=0;toast('Zoomies! Get to the middle!')}else if(B.stage>=1&&B.n%2===0){B.st='yowl';B.t=0;B.fired=0}else next()}}
 else if(B.st==='yowl'){B.face=angLerp(B.face,toP,dt*4);hx=-.5;const n=3+B.stage*2;if(B.fired<n&&B.t>.5+B.fired*.4){B.fired++;const a=Math.random()*6.283,r=B.fired===1?0:Math.random()*2.4,[vx,vz]=clampA(P.x+Math.sin(a)*r,P.z+Math.cos(a)*r);hstVase(vx,vz);if(B.fired===1){scnTone(700,.5,.06,'sawtooth');cbTip('vase','He is knocking things off the shelf!',9)}}
  if(B.t>.5+n*.4+.7){B.n++;next()}}
 else if(B.st==='zoomWind'){sy=.8;rz=Math.sin(t*40)*.06;B.face=angLerp(B.face,toP,dt*4);if(B.t>.8){B.st='zoom';B.t=0;B.za=Math.atan2(B.x-B.ax,B.z-B.az)}}
 else if(B.st==='zoom'){const R=B.AR-1.1;B.za+=9/R*dt;const tx=B.ax+Math.sin(B.za)*R,tz=B.az+Math.cos(B.za)*R;B.x+=(tx-B.x)*Math.min(1,dt*7);B.z+=(tz-B.z)*Math.min(1,dt*7);B.face=B.za+Math.PI/2;B.walk+=dt*24;
  if(dP<B.rad+.5&&P.y<1.3&&B.cd<=0){if(cbHurt(B.x,B.z,9))B.cd=.8}if(B.t>2.8){B.n++;B.st='tired';B.t=0}}
 else if(B.st==='tired'){sy=.9+Math.sin(t*9)*.04;if(B.t>1.8)next()}
 else if(B.st==='dizzy'){rz=Math.sin(t*7)*.55;sy=.8;hx=.3;B.walk+=dt*14;B.stars.visible=true;B.stars.position.set(B.x,B.rad*2+.5,B.z);B.stars.rotation.y=t*4;if(B.t>3.8-B.stage*.3){B.stars.visible=false;next()}}
 else if(B.st==='pop'){B.face+=dt*15;sy=1.15;if(B.t>.8){if(B.stage===1){B.st='yowl';B.t=0;B.fired=0}else{B.st='zoomWind';B.t=0;toast('Zoomies! Get to the middle!')}}}// each new mood opens with its new trick
 else if(B.st==='lose'){rz=Math.min(1,B.t/1.2)*.3;sy=1-.25*Math.min(1,B.t/1.2);hstCatEyes(g,B.t<.9);if(B.t>1.8&&!B.gone){B.gone=true;B.mark.visible=false;_hv.set(B.x,.6,B.z);splash(_hv,14,0xff8fc4,1.3);CB.onBoss&&CB.onBoss();return}}
 if(B.pulse>0){B.pulse-=dt;sy*=1+B.pulse}
 const hop=B.st==='stalk'||B.st==='zoom'?Math.abs(Math.sin(B.walk))*.06*B.S:0;g.position.set(B.x,B.y+hop,B.z);g.rotation.set(rx,B.face,rz);g.scale.set(B.S,B.S*sy,B.S);u.head.rotation.x=hx;u.tail.rotation.x=Math.sin(t*(B.st==='crouch'?16:4))*.35;
 u.paws.forEach((p,i)=>{p.position.y=.07+(B.st==='dizzy'?.25+Math.sin(t*12+i*1.6)*.12:0)});
 if(!driving&&B.y<.3&&B.st!=='lose'&&B.st!=='zoom'){const dx=P.x-B.x,dz=P.z-B.z,d=Math.hypot(dx,dz)||.01,m=B.rad+.4;if(d<m&&P.y<B.rad*1.4){P.x=B.x+dx/d*m;P.z=B.z+dz/d*m}}}
// ================= Mission =================
MISSIONS.jewel_heist={
 stage(n){S.got.heist_stage=n;save()},
 mine(){return MS.on&&MS.id==='jewel_heist'},
 enter(){const M=MS;M.phase='';mqHud(false);hstInit();const st=S.got.heist_stage||0,need=st===0?null:st===1?'edinburgh_oldtown':st<=5?HST.IN:'dubai_damac';
  HST.stache=st>=1?3:0;HST.bangle=st>=4?1:0;
  if(need&&LOC!==need){mqCard(st===1?'Sailing to Edinburgh, in disguise…':st<=5?"Back into Fadwa's flat…":'Sailing home to Mama…');const go=()=>{if(!this.mine()||LOC===need)return;if(dlg||SC.on){setTimeout(go,600);return}travel(need)};setTimeout(go,1100);return}
  if(st>=1&&st<=5)hstNight();mqCard('The Great Family Jewel Heist');let w=0;
  const go=()=>{if(!this.mine()||MS.phase)return;if((cine||dlg||(st===0&&!MM.ready))&&w<8){w+=.4;setTimeout(go,400);return}cine=null;if(dlg)closeDlg();
   try{if(st===0)this.startIdea();else if(st===1)this.startSneak();else if(st===2)this.startLights();else if(st===3)this.startSafe();else if(st===4)this.startBoss();else if(st===5)this.startEscape();else this.startHome()}
   catch(e){dbgNote('heist start',e)}};setTimeout(go,900)},
 // 0 ---- a completely normal idea
 startIdea(){const M=MS;M.phase='talk';const idea=()=>{if(!this.mine())return;const done=()=>{if(!this.mine())return;HST.stache=3;this.stage(1);toast('They sailed to Edinburgh. In disguise.');if(LOC!=='edinburgh_oldtown'){M.phase='talk';travel('edinburgh_oldtown')}else this.startSneak()};
    try{sceneHeistIdea(done)}catch(e){dbgNote('idea scene',e);if(SC.on)scEnd();done()}};
  const moo=()=>say('Moomoo',['…Juju. I know that face. U have an idea.','Is it a completely normal idea?'],idea,MM.root);
  if(LOC==='dubai_damac')moo();else say('Mama',["*phone* Jasmin. Grandma's jewelry and my bangle are with Fadwa, in Edinburgh.",'Please do not get any ideas, habibti.'],moo)},
 // 1 ---- Old Town at night
 startSneak(){const M=MS;M.phase='talk';hstNight();HST.stache=3;if(driving)toggleCar();M.susp=0;M.by=null;M.pushCD=0;
  try{HST.course=hstCourse();hstSneakBuild()}catch(e){dbgNote('heist course',e);const P=her.position;HST.course={path:[[P.x,P.z],[P.x,P.z]],L:0};HST.look=[];HST.bins=[]}
  const C=HST.course,e=C.path[C.path.length-1];M.start=[C.path[0][0],C.path[0][1]];M.door=e;mqGoal(e[0],e[1],"Fadwa's door");mqHud('bar');$('mbn').textContent='Suspicion';$('mhb').style.width='0%';
  HST.crouch=(B,face)=>{const k=HST.hide;if(k>.02){poseHips(B,0,-.27*k,0);poseApply(B,face,{SP:[0,1,.45],LT:[.14,-.45,.9],LS:[.02,-1,-.35],RT:[-.14,-.45,.9],RS:[-.02,-1,-.35]},k)}};
  say('Moomoo',["Old Town. Fadwa's flat is just down there.",'Her neighbours never sleep, and Hazel and Rhiannon tell her EVERYTHING. Nobody can see us.',mobile?'Stay out of the torchlight. Push the stick gently to tiptoe, and duck by a bin until the light swings away.':'Stay out of the torchlight. Hold Shift to tiptoe, and duck by a bin until the light swings away.'],()=>{if(!this.mine())return;ACT.her=HST.crouch;M.phase='sneak'},MM.root)},
 sneakReset(){const M=MS;if(!this.mine())return;if(driving)toggleCar();const P=her.position;P.x=M.start[0];P.z=M.start[1];P.y=groundAt(P.x,P.z);ps.vy=0;M.susp=0;M.by=null;for(const L of HST.look)L.hot=0;if(MM.ready)mmPlace();ACT.her=HST.crouch;M.phase='sneak'},
 sneakTick(dt,t){const M=MS,P=her.position,run=driving||ps.speed>2.7;let seen=0,hid=false;
  for(const b of HST.bins)if(!run&&Math.hypot(P.x-b.x,P.z-b.z)<1.4){hid=true;break}
  HST.hide+=((hid?1:0)-HST.hide)*Math.min(1,dt*8);if(ACT.her!==HST.crouch&&!ACT.her)ACT.her=HST.crouch;
  for(const L of HST.look){L.ph+=dt*L.spd;const h=L.base+Math.sin(L.ph)*L.amp;L.g.rotation.y=h;const dx=P.x-L.x,dz=P.z-L.z,d=Math.hypot(dx,dz)||.01;let inC=false;
   L.cone.rotation.x=-Math.atan2(groundAt(L.x+Math.sin(h)*L.R*.8,L.z+Math.cos(h)*L.R*.8)-L.y,L.R*.8);// the pool of light lies along the slope
   if(d<L.R&&!hid){let da=Math.atan2(dx,dz)-h;da=Math.atan2(Math.sin(da),Math.cos(da));if(Math.abs(da)<L.half||d<1.2)inC=true}
   if(inC){seen+=(run?3.2:.55)*(1.1-d/L.R*.5);M.by=L}else if(!hid&&run&&d<6){seen+=.45;if(!M.by)M.by=L}
   L.hot=Math.max(0,Math.min(1,L.hot+(inC?dt*4:-dt*2)));L.cone.material.color.setHex(L.hot>.5?0xff4f5e:L.hot>0?0xffa23f:0xffe08a);L.cone.material.opacity=.24+.22*L.hot+.03*Math.sin(t*5);
   if(d<.7&&!driving){P.x=L.x+dx/d*.7;P.z=L.z+dz/d*.7}}
  M.susp=Math.max(0,Math.min(1,M.susp+(seen>0?seen*dt:-dt*.3)));$('mhb').style.width=M.susp*100+'%';
  mqCard(hid?'Hidden. Wait for the torch to swing away':seen>0?"They can see you! Get out of the light!":"Sneak to Fadwa's door · tiptoe past the torches, hide by the bins");
  if(M.susp>=1){M.phase='talk';HST.hide=0;const L=M.by||HST.look[0];sfx('lose');M.caught=(M.caught||0)+1;
   const moo=()=>say('Moomoo',M.caught%2?['Abort! Abort! Back to the corner.','Act natural. …More natural than that.']:['They saw the moustache. It IS a very good moustache.','Again. Slower this time.'],()=>this.sneakReset(),MM.root);
   if(L)say(L.name,[L.line],moo,L.g);else moo();return}
  if(Math.hypot(P.x-M.door[0],P.z-M.door[1])<2.3&&!driving){M.phase='talk';HST.hide=0;mqNoGoal();mqHud(false);chime('step');
   say('Moomoo',["That's her door. Moustache check… perfect.",'She leaves her fairy lights on all night. Do NOT touch the fairy lights.'],()=>{if(!this.mine())return;this.stage(2);travel(HST.IN)},MM.root)}},
 // 2 ---- the hallway
 startLights(){const M=MS;M.phase='talk';hstNight();HST.stache=3;M.noise=0;const P=her.position;P.set(0,0,3);ps.face=0;yaw=Math.PI;M.pz=P.z;if(MM.ready)mmPlace();
  hstWires(false);hstCreaks();hstHoover(11.8,1.5,1.5,false);mqGoal(0,24.8,'The safe',true);mqHud('bar');$('mbn').textContent='Noise';$('mhb').style.width='0%';
  say('Moomoo',["Shhh. She's asleep through there.",'Low lights: jump. Blinking lights: wait till they go dark. The moving ones have a gap.',mobile?'And the dark creaky boards: push the stick gently. Tippy toes.':'And the dark creaky boards: hold Shift. Tippy toes.'],()=>{if(this.mine())M.phase='lights'},MM.root)},
 loud(n,msg){const M=MS;M.noise=Math.min(1,M.noise+n);if(msg)cbTip('n'+msg,msg,2.5);scnTone(1320,.12,.05,'square');scnTone(990,.18,.05,'square',.1)},
 lightsTick(dt,t){const M=MS,P=her.position;M.noise=Math.max(0,M.noise-dt*.045);hstWireTick(dt,t);const w=hstWireHit(M.pz,P);M.pz=P.z;
  if(w)this.loud(.26,w.type==='low'?'Ding! Jump the low ones':w.type==='blink'?'Ding! Wait for it to go dark':'Ding! Go through the gap');
  for(const c of HST.creaks){c.cd-=dt;if(c.cd<=0&&P.z>c.z0&&P.z<c.z1&&ps.ground&&ps.speed>2.7){c.cd=.55;this.loud(.18,'Creeeak! Tiptoe on the dark boards');scnTone(150,.3,.06,'sawtooth')}}
  if(hstHooverTick(dt,P))this.loud(.2,'The hoover! Jump over it');
  $('mhb').style.width=M.noise*100+'%';mqCard(`Tiptoe down the hall · ${Math.max(0,Math.round(24.6-P.z))} m to the safe`);
  if(M.noise>=1){M.phase='talk';say('Fadwa',['Mmmf… Whiskers? Is that u?','…zzz.'],()=>say('Moomoo',['She went back to sleep. From the door again.','Tippy toes, Juju. TIPPY toes.'],()=>{if(!this.mine())return;P.set(0,0,3);ps.face=0;yaw=Math.PI;M.pz=3;M.noise=0;if(MM.ready)mmPlace();M.phase='lights'},MM.root));return}
  if(P.z>24.7){M.phase='talk';chime('step');mqNoGoal();say('Moomoo',["There. Grandma's safe. With a cat on it. Of course.","Don't wake Mr Whiskers. Don't wake Fadwa.","Grandma's lock is her song. Watch the mat light up, then JUMP on the squares in the same order."],()=>{if(!this.mine())return;this.stage(3);this.startSafe()},MM.root)}},
 // 3 ---- Grandma's safe
 startSafe(){const M=MS;hstNight();HST.stache=3;const P=her.position;if(P.z<24.6){P.set(0,0,26);ps.face=0;yaw=Math.PI;if(MM.ready)mmPlace()}M.noise=0;M.round=0;M.wasG=true;
  hstHoover(30.5,4.2,.5,false);mqHud('bar');$('mbn').textContent='Noise';mqGoal(0,30.5,'The play mat',true);this.safeRound();M.phase='safe'},
 safeRound(){const M=MS,n=3+M.round;M.seq=[];let last=-1;for(let i=0;i<n;i++){let k;do{k=(Math.random()*6)|0}while(k===last);M.seq.push(k);last=k}M.sub='show';M.st=-1;M.k=0;M.shown=-1},
 safeTick(dt,t){const M=MS,P=her.position,n=M.seq.length;M.noise=Math.max(0,M.noise-dt*.03);hstTilesTick(dt);hstWireTick(dt,t);if(HST.zzz)HST.zzz.position.y=1.7+Math.sin(t*1.6)*.12;
  if(hstHooverTick(dt,P))this.loud(.12,'The hoover! Jump over it');
  const land=ps.ground&&!M.wasG;M.wasG=ps.ground;M.st+=dt;
  if(M.sub==='show'){const i=Math.floor(M.st/.72);if(M.st>=0&&i!==M.shown&&i<n){M.shown=i;hstTileLit(M.seq[i],.5)}if(M.st>=n*.72+.2){M.sub='input';M.k=0;cbTip('turn',mobile?'Your turn! Jump on the squares':'Your turn! Jump (Space) on the squares',2.5)}}
  else if(M.sub==='input'&&land){const i=hstTileAt(P);if(i>=0){if(i===M.seq[M.k]){hstTileLit(i,.35);M.k++;if(M.k>=n){M.round++;M.sub='wait';M.st=0;sfx('grab');scnTone(196,.25,.08,'square',.15);toast(M.round>=3?'CLUNK. It is open!':`Click! Lock ${M.round} of 3`)}}
    else{HST.tiles[i].lit=.2;scnTone(110,.4,.08,'sawtooth');this.loud(.3);toast('Wrong square. Watch it again');M.sub='show';M.st=-1.1;M.shown=-1}}}
  else if(M.sub==='wait'){if(HST.safe)HST.safe.dial.rotation.z+=dt*5;if(M.st>1.3){if(M.round>=3){this.openSafe();return}this.safeRound()}}
  $('mhb').style.width=M.noise*100+'%';
  mqCard(M.sub==='show'?`Grandma's song · lock ${M.round+1} of 3 · watch the mat…`:M.sub==='input'?`Jump on the squares in order · ${M.k}/${n} · lock ${M.round+1} of 3`:"Grandma's safe");
  if(M.noise>=1&&M.sub!=='wait'){M.phase='talk';say('Fadwa',['…five more minutes, Mama…'],()=>say('Moomoo',['Too loud! The lock reset itself.','From the first song. Softly.'],()=>{if(!this.mine())return;M.noise=0;M.round=0;this.safeRound();M.phase='safe'},MM.root))}},
 openSafe(){const M=MS;M.phase='talk';mqHud(false);mqNoGoal();const done=()=>{if(!this.mine())return;if(HST.safe){HST.safe.piv.rotation.y=1.9;HST.safe.open=1}HST.bangle=1;this.stage(4);this.startBoss()};
  try{sceneHeistSafe(done)}catch(e){dbgNote('safe scene',e);if(SC.on)scEnd();done()}},
 // 4 ---- Mr Whiskers
 startBoss(){const M=MS;M.phase='talk';hstNight();HST.stache=3;HST.bangle=1;if(HST.hoov){HST.hoov.g.parent&&HST.hoov.g.parent.remove(HST.hoov.g);HST.hoov=null}if(HST.nap)HST.nap.visible=false;if(HST.safe){HST.safe.piv.rotation.y=1.9;HST.safe.open=1}
  const P=her.position;if(P.z<25||Math.hypot(P.x-2.6,P.z-34.4)<3.2){P.set(0,0,27);ps.face=0;yaw=Math.PI;if(MM.ready)mmPlace()}
  cbStart();CB.tool=HST.duster;mqHud('fight');HST.yarn=[];HST.drops=[];M.yarnT=0;const B=hstCatSpawn();_hv.set(B.x,.6,B.z);splash(_hv,12,0xf0983a,1.2);mqGoal(B.x,B.z,'Mr Whiskers',true);
  CB.extraHit=(px,pz,face,reach,who)=>{if(who==='mm')return false;let any=false;const B2=CB.boss,fx=Math.sin(face),fz=Math.cos(face);
   for(const y of HST.yarn){const dx=y.x-px,dz=y.z-pz,d=Math.hypot(dx,dz)||.01;if(d<reach+.25&&(d<1||(dx*fx+dz*fz)/d>0)){let ax=fx,az=fz;if(B2&&!B2.gone){const cx=B2.x-y.x,cz=B2.z-y.z,cl=Math.hypot(cx,cz)||1;if((cx*fx+cz*fz)/cl>-.25){ax=cx/cl;az=cz/cl}}y.vx=ax*11;y.vz=az*11;sfx('bonk');any=true}}return any};
  CB.onKO=()=>{M.phase='talk';say('Moomoo',["Time out. He's just a cat. A very large, very cross cat.",'Wool first. Tickles second. Never the other way round.'],()=>{if(!this.mine())return;hstCatReset();M.phase='boss'},MM.root)};
  CB.onBoss=()=>{M.phase='talk';mqNoGoal();mqHud(false);say('Mr Whiskers',['Prrrrrrrrrr.'],()=>say('Moomoo',['He only wanted the wool. And attention. Mostly attention.','Bangle, jewellery, two moustaches. Let’s g—'],()=>say("Fadwa's alarm clock",['BRRRRING! BRRRRING! BRRRRING!'],()=>say('Moomoo',['RUN! Jump EVERYTHING!'],()=>{if(!this.mine())return;this.stage(5);this.startEscape()},MM.root)),MM.root),CB.boss&&CB.boss.g)};
  say('Mr Whiskers',['MRRRROWW.','(He does not like moustaches.)'],()=>say('Moomoo',["He's getting BIGGER. Why is he getting bigger?!",mobile?'Take the feather duster. Hit a ball of wool at him, then tickle him while he plays with it.':'Take the feather duster (F). Hit a ball of wool at him, then tickle him while he plays with it.'],()=>{if(!this.mine())return;mqHud('boss');$('mbn').textContent='Mr Whiskers';hstCatGo();M.phase='boss'},MM.root),B.g)},
 bossTick(dt,t){const M=MS,P=her.position,B=CB.boss;hstTilesTick(dt);if(HST.zzz)HST.zzz.position.y=1.7+Math.sin(t*1.6)*.12;if(!B)return;hstYarnTick(dt);hstDropsTick(dt,P);
  if(markers[0])markers[0].position.set(B.x,0,B.z);$('mhb').style.width=Math.max(0,B.hp/B.hp0*100)+'%';
  mqCard(B.st==='dizzy'?"He's playing! Tickle him!":B.st==='zoom'||B.st==='zoomWind'?'Zoomies! Stand in the middle':'Bat a ball of wool at Mr Whiskers')},
 // 5 ---- the alarm clock
 startEscape(){const M=MS;hstNight();HST.stache=3;HST.bangle=1;cbStop();if(HST.duster)HST.duster.visible=false;if(HST.nap)HST.nap.visible=false;if(HST.safe)HST.safe.piv.rotation.y=1.9;
  const P=her.position;P.set(0,0,25.2);ps.face=Math.PI;yaw=0;M.pz=P.z;if(MM.ready)mmPlace();hstWires(true);hstHoover(8.8,1.5,2.2,true);M.time=M.tmax=15;
  mqHud('bar');$('mbn').textContent='Fadwa waking up';mqGoal(0,1.7,'Front door',true);toast(mobile?'Run! Jump every light!':'Run! Jump (Space) every light!');M.phase='escape'},
 escapeTick(dt,t){const M=MS,P=her.position;hstWireTick(dt,t);M.time-=dt;const w=hstWireHit(M.pz,P);M.pz=P.z;
  if(w){M.time-=2;ps.speed=0;sfx('boing');toast('Tripped! −2 s')}if(hstHooverTick(dt,P)){M.time-=2;toast('Mr Whiskers is driving the hoover! −2 s')}
  $('mhb').style.width=Math.max(0,(1-M.time/M.tmax)*100)+'%';mqCard(`Out the front door! · ${Math.max(0,Math.ceil(M.time))} s`);
  if(P.z<2.3){M.phase='talk';mqNoGoal();mqHud(false);chime('quest');say('Moomoo',["We're out! Nobody saw. Nobody knows.","…I left the rolling pin in there. It's Fadwa's now."],()=>{if(!this.mine())return;toast('They sailed home. Still in disguise.');this.stage(6);travel('dubai_damac')},MM.root);return}
  if(M.time<=0){M.phase='talk';say('Fadwa',['…Jasmin? Is that a moustache?','…no. Weird dream. Zzz.'],()=>say('Moomoo',['We get one more go. FASTER!'],()=>{if(this.mine())this.startEscape()},MM.root))}},
 // 6 ---- home to Mama
 startHome(){const M=MS;HST.stache=3;HST.bangle=1;M.mama=people.find(p=>p.userData.npc&&p.userData.npc.id==='mama')||null;
  if(!M.mama){M.phase='talk';say('Moomoo',['Absolutely no crimes occurred.'],()=>this.win(),MM.root);return}
  mqGoal(M.mama.position.x,M.mama.position.z,'Mama');mqCard("Bring Mama her bangle");M.phase='talk';say('Moomoo',["Home. Mama's waiting.",'Remember: absolutely no crimes occurred.'],()=>{if(this.mine())M.phase='home'},MM.root)},
 homeTick(){const M=MS,P=her.position,m=M.mama;if(!m||!m.parent){this.win();return}
  if(Math.hypot(P.x-m.position.x,P.z-m.position.z)<3.4&&!driving){M.phase='talk';mqNoGoal();try{sceneHeistMama(m,()=>this.win())}catch(e){dbgNote('mama scene',e);if(SC.on)scEnd();this.win()}}},
 win(){if(!this.mine())return;S.got.heist_stage=0;save();mqWin()},
 tick(dt,t){const p=MS.phase;if(p==='sneak')this.sneakTick(dt,t);else if(p==='lights')this.lightsTick(dt,t);else if(p==='safe')this.safeTick(dt,t);else if(p==='boss')this.bossTick(dt,t);else if(p==='escape')this.escapeTick(dt,t);else if(p==='home')this.homeTick()}};
// ================= Scene 1: a completely normal idea (works anywhere) =================
function sceneHeistIdea(done){const hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},mm=scnMM();let flag={};
 const fin=scnOnce(()=>{HST.stHand=0;HST.stache=3;try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('idea done',e)}}),bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{hbInit();hstInit();const P=her.position;let fc=ps.face;for(let k=0;k<8;k++){const f=ps.face+k*Math.PI/4;if(!inBuilding(P.x+Math.sin(f)*3.8,P.z+Math.cos(f)*3.8,.6)&&!inBuilding(P.x+Math.sin(f)*2,P.z+Math.cos(f)*2,.4)){fc=f;break}}
  const F=scnFrame(P.x,P.z,fc),place=()=>{const h=F.pt(.45,0),m=F.pt(-.5,0);hs.pin=h;hs.face=fc;P.x=h[0];P.z=h[1];ps.face=fc;if(mm){MM.goal=null;MM.hold={x:m[0],z:m[1],face:fc};MM.root.position.x=m[0];MM.root.position.z=m[1];MM.face=fc}};
  const cam=(k,cut)=>scnCam(F,.2-.4*k,1.5,3.5-.5*k,0,1.15,0,cut);
  const steps=[
   {dur:.45,enter(){scnFade(true)},exit(){place();scnFade(false);cam(0,true)}},
   {dur:3.2,enter(){scnPose(hs,POSES.hipsHands);scCap('Juju',"It's a completely normal idea.",2.6)},tick(k){cam(k*.3)}},
   {dur:5.4,enter(){flag={};scnPose(hs,{RA:[-.3,.2,.85],RF:[-.1,.6,.7]});scCap('Juju',"We sneak into Fadwa's flat and borrow it all back. Tonight.",2.8)},tick(k,dt,sec){cam(.3+k*.3);if(sec>3&&!flag.a){flag.a=1;scnPose(hs,POSES.hipsHands);scCap('Moomoo',"That's a heist, Juju.",2)}}},
   {dur:3.6,enter(){HST.stHand=1;if(mm)scnPose(ms,{RA:[-.25,.25,.9],RF:[-.05,.85,.5]});scCap('Moomoo','Good thing I packed disguises.',2.8)},tick(k){cam(.6+k*.2)}},
   {dur:5.2,enter(){flag={};HST.stHand=0;HST.stache=3;chime('step');_hv.set(P.x,1.5,P.z);splash(_hv,8,0x1c1410,.8);if(mm)scnPose(ms,POSES.cheer);scnPose(hs,null);scCap('Juju','Nobody will ever know it is us.',2.4)},
    tick(k,dt,sec){cam(.8+k*.2);if(sec>2.6&&!flag.a){flag.a=1;scnPose(hs,POSES.cheer);scCap('Moomoo','We look like two pirates. To Edinburgh!',2.4)}}},
   {dur:.5,enter(){scnFade(true)},exit(){scnFade(false)}}];
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);scPlay(scnSteps('idea scene',steps,bail),fin,()=>{});
 }catch(e){dbgNote('idea scene',e);fin()}}
// ================= Scene 2: the safe opens, and somebody wakes up =================
function sceneHeistSafe(done){const hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},mm=scnMM(),SF=HST.safe;let flag={};
 const fin=scnOnce(()=>{if(SF){SF.piv.rotation.y=1.9;SF.open=1}HST.bangle=1;if(HST.nap)hstCatEyes(HST.nap,true);try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('safe done',e)}}),bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{hbInit();const P=her.position,place=()=>{hs.pin=[3.6,35.4];hs.face=0;P.x=3.6;P.z=35.4;ps.face=0;if(mm){MM.goal=null;MM.hold={x:2.4,z:35.6,face:.3};MM.root.position.x=2.4;MM.root.position.z=35.6;MM.face=.3}};
  const steps=[
   {dur:.45,enter(){scnFade(true)},exit(){place();scnFade(false);scCam(6.4,1.8,33.2,3.5,1,36.7,true)}},
   {dur:2.6,enter(){scCap(null,"Grandma's safe",2)},tick(k,dt){scCam(6.4-.5*k,1.8,33.2+.4*k,3.5,1,36.7);if(SF){SF.dial.rotation.z+=dt*(k<.4?9:0);SF.piv.rotation.y=1.9*scnEase(Math.max(0,(k-.4)/.6))}if(k>.4&&!flag.o){flag.o=1;sfx('thud');_hv.set(3.6,.7,36.5);splash(_hv,14,0xffd23f,1.3)}}},
   {dur:4.6,enter(){flag={};scnPose(hs,{RA:[-.1,-.2,1],RF:[0,0,1]})},tick(k,dt,sec){scCam(5.9,1.8,33.6,3.5,1.1,36.5);if(SF)for(const j of SF.gems.children)j.rotation.z+=dt*3;
     if(sec>1&&!flag.b){flag.b=1;HST.bangle=1;chime('heart');scnPose(hs,{LA:[.3,.9,.2],LF:[.1,1,.1]});scCap('Juju',"Mama's bangle!",1.8)}
     if(sec>2.6&&!flag.c){flag.c=1;if(mm)scnPose(ms,POSES.cheer);scCap('Moomoo',"And Grandma's jewellery. We are SO good at this.",2)}}},
   {dur:4.6,enter(){flag={};scnPose(hs,null);if(mm)scnPose(ms,null);scCam(4.7,2,35.3,3.6,1.5,37,true);scCap()},tick(k,dt,sec){scCam(4.7-.3*k,2,35.3+.4*k,3.6,1.5,37);
     if(sec>.9&&!flag.a){flag.a=1;if(HST.nap)hstCatEyes(HST.nap,true);scnTone(880,.35,.06,'triangle');scnTone(660,.4,.06,'triangle',.2);scCap('Mr Whiskers','…mrrp?',1.6)}
     if(sec>2.5&&!flag.b){flag.b=1;scCap('Moomoo','Juju. The cat is LOOKING at my moustache.',2)}}},
   {dur:.45,enter(){scnFade(true)},exit(){scnFade(false)}}];
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);scPlay(scnSteps('safe scene',steps,bail),fin,()=>{});
 }catch(e){dbgNote('safe scene',e);fin()}}
// ================= Scene 3: Mama, the bangle, and the drawer =================
function sceneHeistMama(mama,done){const hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},mm=scnMM(),st={pose:null,to:null};let flag={},mB=null,drawer=null,tray=null;
 const fin=scnOnce(()=>{HST.stache=0;HST.stFree=0;HST.bangle=0;HST.bgFree=0;if(HST.bg)HST.bg.visible=false;for(const g of HST.st)if(g)g.visible=false;for(const o of HST.props){try{o.parent&&o.parent.remove(o)}catch(e){}}HST.props=[];
  try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('mama done',e)}}),bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{hbInit();const P=her.position,M0=mama.position,d0=Math.hypot(P.x-M0.x,P.z-M0.z)||1,dx=(P.x-M0.x)/d0,dz=(P.z-M0.z)/d0,px=dz,pz=-dx,fM=Math.atan2(dx,dz),fH=fM+Math.PI,gy=groundAt(M0.x,M0.z);
  let sg=1;const at=(fw,sd)=>[M0.x+dx*fw+px*sd*sg,M0.z+dz*fw+pz*sd*sg];{const a=at(.7,-2.9),b=at(.7,2.9);if(inBuilding(a[0],a[1],.4)&&!inBuilding(b[0],b[1],.4))sg=-1}try{mB=bonesOf(mama)}catch(e){mB=null}
  const place=()=>{const h=at(1.05,0),m=at(1.5,1);hs.pin=h;hs.face=fH;P.x=h[0];P.z=h[1];ps.face=fH;if(mm){MM.goal=null;const f=Math.atan2(M0.x-m[0],M0.z-m[1]);MM.hold={x:m[0],z:m[1],face:f};MM.root.position.x=m[0];MM.root.position.z=m[1];MM.face=f}
   const dp=at(1.9,1.75);drawer=new THREE.Group();const body=tMesh(new THREE.BoxGeometry(.6,.8,.45),0x8a5a33);body.position.y=.4;drawer.add(body);tray=new THREE.Mesh(new THREE.BoxGeometry(.5,.16,.42),toonMat(0xb9824f));tray.position.set(0,.62,.3);drawer.add(tray);
   const kn=new THREE.Mesh(new THREE.SphereGeometry(.03,8,6),toonMat(0xffc23f));kn.position.set(0,0,.22);tray.add(kn);drawer.position.set(dp[0],gy,dp[1]);drawer.rotation.y=Math.atan2(M0.x-dp[0],M0.z-dp[1]);scene.add(drawer);HST.props.push(drawer)};
  const cam=(k,cut)=>{const c=at(.7-.2*k,-2.9+.3*k),t2=at(.6,.3);scCam(c[0],gy+1.55,c[1],t2[0],gy+1.2,t2[1],cut)};
  ACT.extra.push(()=>{if(!mB||!mB.Hips)return;mama.rotation.y=fM;if(st.pose)poseApply(mB,fM,st.pose,1)});
  const hand=(B,S,out)=>{const h=B&&B[S+'Hand'];if(!h)return false;h.getWorldPosition(out);return true};
  const onMama=dt=>{if(HST.bg&&mB&&hand(mB,'Left',_hs.v)){HST.bg.visible=true;HST.bg.position.copy(_hs.v);HST.bg.rotation.y+=dt*3}};
  const steps=[
   {dur:.45,enter(){scnFade(true)},exit(){place();scnFade(false);cam(0,true)}},
   {dur:5.2,enter(){flag={};st.pose=POSES.hipsHands;scCap('Mama','Jasmin. Why do you both have moustaches?',2.6)},tick(k,dt,sec){cam(k*.3);if(sec>2.8&&!flag.a){flag.a=1;scCap('Moomoo','What moustaches.',2)}}},
   {dur:4.4,enter(){flag={};HST.bgFree=1;st.pose={LA:[.25,-.3,.9],LF:[.1,.05,1]};scnPose(hs,{RA:[-.2,-.25,.95],RF:[-.05,.1,1]});scCap('Juju',"Your bangle, Mama. And Grandma's jewellery. All safe.",3.4)},
    tick(k){cam(.3+k*.3);const a=_hs.v,b=_hs.u;if(HST.bg&&hand(HB,'Right',a)){HST.bg.visible=true;if(mB&&hand(mB,'Left',b))a.lerp(b,scnEase(Math.max(0,(k-.35)/.55)));HST.bg.position.copy(a);HST.bg.rotation.set(Math.PI/2,0,0)}}},
   {dur:5.4,enter(){flag={};chime('heart');scnPose(hs,null);st.pose={LA:[.3,.5,.7],LF:[-.2,.9,.3],RA:[-.4,-.2,.6],RF:[.5,.6,.4]};_hv.set(M0.x+dx*.4,gy+1.3,M0.z+dz*.4);splash(_hv,14,0xffd23f,1.2);scCap('Mama','Habibti! It is sparkling! …How did you—',2.6)},
    tick(k,dt,sec){cam(.6+k*.2);onMama(dt);if(sec>2.8&&!flag.a){flag.a=1;scnPose(hs,POSES.hipsHands);scCap('Juju','Absolutely no crimes occurred.',2.4)}}},
   {dur:5.2,enter(){flag={};st.pose=null;const up={RA:[-.2,.3,.7],RF:[.35,.85,.35]};scnPose(hs,up);if(mm)scnPose(ms,up);scCap('Moomoo','And the moustaches stay in the drawer.',3.2)},
    tick(k,dt,sec){cam(.8+k*.2);onMama(dt);if(!drawer||!tray)return;
     if(sec>1.1&&!flag.a){flag.a=1;HST.stFree=3;flag.from=HST.st.map(g=>g.position.clone());scnPose(hs,null);if(mm)scnPose(ms,{RA:[-.5,-.3,.7],RF:[-.3,-.5,.8]})}
     if(flag.from&&!flag.c){tray.getWorldPosition(_hs.w);_hs.w.y+=.12;HST.st.forEach((g,i)=>{const u=scnEase(Math.max(0,Math.min(1,(sec-1.1-i*.25)/1.2)));g.position.lerpVectors(flag.from[i],_hs.w,u);g.position.y+=Math.sin(u*Math.PI)*.35})}
     if(sec>2.8){tray.position.z=.3-.3*scnEase(Math.min(1,(sec-2.8)/.6));if(sec>3.4&&!flag.c){flag.c=1;for(const g of HST.st)g.visible=false;HST.stache=0;sfx('thud');if(mm)scnPose(ms,POSES.cheer)}}}},
   {dur:.5,enter(){scnFade(true)},exit(){scnFade(false)}}];
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);scPlay(scnSteps('mama scene',steps,bail),fin,()=>{});
 }catch(e){dbgNote('mama scene',e);fin()}}
