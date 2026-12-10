// ---------- v18 scenes: the two Coffee Run cutscenes (making the lattes at the kiosk · the bench, the fountain and charades) ----------
// Tunables (metres). Brew: table in front of the kiosk, the two of them behind it. Bench: seats, hip drop when sitting.
const SCN={TABLE_H:.95,TABLE_Z:3.3,STAND_Z:-.5,JUJU_X:.5,MOO_X:-.6,HER_SIT:-.36,HIS_SIT:-.40,SEAT_X:.42,SEAT_Z:-.1,SEAT_Y:.485,ACT_FW:2.1,BENCH_BACK:1.6};
const scnEase=k=>{k=Math.max(0,Math.min(1,k));return k*k*(3-2*k)};
const scnLerp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
const scnMM=()=>!!(MM.ready&&MM.root&&MM.bones&&MM.bones.Hips);
function scnOnce(f){let d=false;return function(){if(d)return;d=true;return f.apply(this,arguments)}}
function scnShuffle(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=(Math.random()*(i+1))|0;[a[i],a[j]]=[a[j],a[i]]}return a}
// every step callback is guarded: an error shows a note, then the scene skips to its clean end
function scnSteps(name,steps,bail){const w=f=>f?function(a,b,c){try{return f(a,b,c)}catch(e){dbgNote(name,e);bail()}}:undefined;return steps.map(s=>({dur:s.dur,enter:w(s.enter),tick:w(s.tick),exit:w(s.exit)}))}
function scnTone(f,dur=.2,vol=.05,type='sine',delay=0){if(!SND.ctx||!SND.on)return;tone(f,SND.ctx.currentTime+delay,dur,vol,type)}
function scnFade(on){const f=$('fade');if(f)f.classList.toggle('on',!!on)}
// a local frame: origin + facing. pt(left, forward) → world [x,z]; scnCam takes camera and target in that frame (heights above its ground)
function scnFrame(x,z,face){const s=Math.sin(face),c=Math.cos(face);return{x,z,face,y:groundAt(x,z),pt:(l,fw)=>[x+c*l+s*fw,z-s*l+c*fw]}}
function scnCam(F,pl,py,pf,tl,ty,tf,cut){const p=F.pt(pl,pf),t=F.pt(tl,tf);scCam(p[0],F.y+py,p[1],t[0],F.y+ty,t[1],cut)}
// pose that reaches one arm toward a world point (elbow slightly bent)
const _scnV=new THREE.Vector3();
function scnAim(B,face,S,target,bend=.15){const sh=B[S+'Arm'];if(!sh)return{};sh.getWorldPosition(_scnV);const dx=target.x-_scnV.x,dy=target.y-_scnV.y,dz=target.z-_scnV.z,s=Math.sin(face),c=Math.cos(face),L=Math.hypot(dx,dy,dz)||1,
 lx=(dx*c-dz*s)/L,fy=dy/L,fz=(dx*s+dz*c)/L,k=S==='Left'?'L':'R',o=S==='Left'?1:-1;return{[k+'A']:[lx+o*bend,fy-bend,fz],[k+'F']:[lx-o*bend,fy+bend,fz]}}
// one actor's per-frame hook. State a: {pin:[x,z], face, sit:0..1, pose: object | fn(t,dt,B,face), pw, after(B,face,t,dt)}; pose may carry hy / hx (hips up / to their left)
function scnPose(a,p){a.pose=p;a.pw=0}
function scnActor(a,isHer){return(B,face,t,dt)=>{
 if(isHer){if(a.pin&&!SC.auto){her.position.x=a.pin[0];her.position.z=a.pin[1]}if(a.face!=null&&!SC.auto){ps.face=angLerp(ps.face,a.face,Math.min(1,dt*7));her.rotation.y=ps.face}face=ps.face}
 if(a.sit>0){poseHips(B,0,(isHer?SCN.HER_SIT:SCN.HIS_SIT)*a.sit,0);poseApply(B,face,POSES.sit,a.sit);poseApply(B,face,POSES.lap,a.sit)}
 const p=typeof a.pose==='function'?a.pose(t,dt,B,face):a.pose;a.pw=Math.min(1,(a.pw||0)+dt*5);
 if(p){if(p.hy||p.hx){const hx=(p.hx||0)*a.pw;poseHips(B,Math.cos(face)*hx,(p.hy||0)*a.pw,-Math.sin(face)*hx)}poseApply(B,face,p,a.pw)}
 if(a.after)a.after(B,face,t,dt)}}
// brewing props: an open cup with a liquid level, foam and a lid; a stream that hangs down from its origin
function scnCup(){const g=new THREE.Group(),W={side:THREE.DoubleSide};const body=new THREE.Mesh(new THREE.CylinderGeometry(.05,.038,.14,16,1,true),toonMat(0xffffff,W));body.castShadow=true;g.add(body);
 const base=new THREE.Mesh(new THREE.CircleGeometry(.038,16).rotateX(-Math.PI/2),toonMat(0xffffff,W));base.position.y=-.069;g.add(base);
 g.add(new THREE.Mesh(new THREE.CylinderGeometry(.052,.046,.06,16,1,true),toonMat(0xb07a4a,W)));
 const liq=new THREE.Mesh(new THREE.CircleGeometry(.047,16).rotateX(-Math.PI/2),toonMat(0x3a2114,W));liq.visible=false;g.add(liq);
 const lid=new THREE.Mesh(new THREE.CylinderGeometry(.054,.054,.018,16),toonMat(0x3a2a22));lid.position.y=.078;lid.visible=false;g.add(lid);
 const foam=new THREE.Mesh(new THREE.SphereGeometry(.05,12,8),toonMat(0xfff1d6));foam.position.y=.068;foam.visible=false;g.add(foam);
 g.userData={liq,lid,foam};g.scale.setScalar(1.25);return g}
function scnFill(c,level,col){const l=c.userData.liq;level=Math.max(0,Math.min(1,level));l.visible=level>0;l.position.y=-.06+.12*level;const r=(.038+.012*((l.position.y+.07)/.14))/.047;l.scale.set(r,1,r);if(col!=null)l.material.color.set(col)}
function scnFoam(c,u,col){const f=c.userData.foam;u=Math.max(0,Math.min(1,u));f.visible=u>0;f.scale.set(1+.35*u,.05+.9*u,1+.35*u);if(col!=null)f.material.color.set(col)}
function scnStream(color,r){const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r*.8,1,8).translate(0,-.5,0),toonMat(color));m.visible=false;return m}
// charades answer buttons
{const st=document.createElement('style');st.textContent=`
#chz{position:fixed;left:50%;bottom:calc(9vh + 104px);transform:translateX(-50%);z-index:9;display:none;flex-direction:column;align-items:center;gap:10px;width:min(560px,94vw)}#chz.on{display:flex}
#chz p{margin:0;font:700 16px Fredoka,system-ui,sans-serif;color:#ffd1e3;text-shadow:0 2px 8px #000,0 0 3px #000}
#chz div{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;width:100%}
#chz button{flex:1 1 30%;min-width:118px;min-height:52px;padding:8px 12px;border-radius:16px;border:2px solid rgba(255,255,255,.55);background:rgba(16,18,40,.74);color:#fff;font:700 17px Fredoka,system-ui,sans-serif;cursor:pointer}
#chz button:active{background:#ff4f93}#chz button:disabled{opacity:.35;text-decoration:line-through}`;document.head.append(st);
 const d=document.createElement('div');d.id='chz';d.append(document.createElement('p'),document.createElement('div'));document.body.append(d);d.addEventListener('pointerdown',e=>e.stopPropagation())}
function scnChoices(prompt,opts,cb){const d=$('chz');if(!d)return;const row=d.lastChild;row.innerHTML='';if(!opts){d.classList.remove('on');return}d.firstChild.textContent=prompt||'';
 opts.forEach((o,i)=>{const b=document.createElement('button');b.textContent=o;b.addEventListener('click',e=>{e.stopPropagation();try{cb(i,b)}catch(err){dbgNote('charades tap',err)}});row.append(b)});d.classList.add('on')}
// what Moomoo acts out: looping poses in his own frame (x = his left, y = up, z = forward)
const CHARADES=[
 {name:'A chicken',fn:t=>{const s=Math.sin(t*10);return{LA:[.85,-.3+.3*s,0],LF:[-.8,.25,.3],RA:[-.85,-.3+.3*s,0],RF:[.8,.25,.3],NK:[0,1,.25+.3*Math.sin(t*5)],LT:[.25,-1,.15],RT:[-.25,-1,.15],hy:-.08+.04*Math.sin(t*10)}}},
 {name:'Swimming',fn:t=>{const a=t*4.5,s=Math.sin(a),c=Math.cos(a);return{SP:[0,1,.5],NK:[.3*s,1,.3],LA:[.25,s,c],LF:[.25,s,c],RA:[-.25,-s,-c],RF:[-.25,-s,-c]}}},
 {name:'Lifting weights',fn:t=>{const u=.5+.5*Math.sin(t*3);return{LA:[.8-.35*u,-.2+1.1*u,0],LF:[.1,1,0],RA:[-.8+.35*u,-.2+1.1*u,0],RF:[-.1,1,0],LT:[.3,-1,.2],RT:[-.3,-1,.2],LS:[.05,-1,-.15],RS:[-.05,-1,-.15],hy:-.14*(1-u)}}},
 {name:'Driving a car',fn:t=>{const s=Math.sin(t*2.2);return{SP:[.1*s,1,-.12],LA:[.22,-.3,.9],LF:[-.25,.15+.25*s,.9],RA:[-.22,-.3,.9],RF:[.25,.15-.25*s,.9],LT:[.15,-.45,.9],LS:[0,-1,.15],RT:[-.15,-.45,.9],RS:[0,-1,.15],hy:-.3}}},
 {name:'The Burj Khalifa',fn:t=>({SP:[0,1,0],NK:[0,1,-.2],LA:[.22,1,0],LF:[-.3,1,0],RA:[-.22,1,0],RF:[.3,1,0],hy:.04+.01*Math.sin(t*2)})},
 {name:'A ballerina',fn:(t,dt)=>{if(MM.hold)MM.hold.face+=dt*3.2;return{LA:[.55,.8,.15],LF:[-.55,.75,.1],RA:[-.55,.8,.15],RF:[.55,.75,.1],RT:[-.35,-.75,-.55],RS:[-.2,-.8,-.55],hy:.03}}},
 {name:'A zombie',fn:t=>{const s=Math.sin(t*1.6);return{SP:[.18*s,1,.28],NK:[.4,1,.15],LA:[.18,-.05,1],LF:[.1,-.15,1],RA:[-.18,.05,1],RF:[-.1,-.1,1],hx:.06*s}}},
 {name:'A T-rex',fn:t=>{const s=Math.sin(t*5);return{SP:[0,1,.55],NK:[0,1,-.35],LA:[.12,-.85,.4],LF:[0,.15,1],RA:[-.12,-.85,.4],RF:[0,.15,1],LT:[.2,-1,.25+.35*Math.max(0,s)],RT:[-.2,-1,.25+.35*Math.max(0,-s)],hy:-.12+.03*Math.abs(s)}}},
 {name:'Grinding coffee',fn:t=>{const a=t*8;return{LA:[.12,-.75,.55],LF:[-.2,0,1],RA:[-.15,-.7,.5],RF:[.15+.25*Math.cos(a),.2,.85+.25*Math.sin(a)]}}}];
const CHARADES_WRONG=["%? Juju. Look at my ARMS.","Not %. I'm a little offended.","%?! Watch closer, I'm giving you everything here."];

// ================= Scene 1: making two Spanish lattes at the kiosk =================
function sceneBrew(done){
 const props=[];
 const fin=scnOnce(()=>{for(const o of props){try{o.parent&&o.parent.remove(o)}catch(e){}}try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('brew done',e)}});
 const bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{
  if(!DTC||!DTC.kiosk){fin();return}
  hbInit();const K=DTC.kiosk,o=toWorld(K,0,SCN.TABLE_Z),F=scnFrame(o[0],o[1],K.rot),TH=SCN.TABLE_H,y0=TH+.03,v=new THREE.Vector3();
  const hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0};let ph=0,flag={};
  // props live in one group whose axes match the kiosk's: x = along the counter, z = out toward the promenade
  const G=new THREE.Group();G.position.set(F.x,F.y,F.z);G.rotation.y=K.rot;G.visible=false;scene.add(G);props.push(G);
  const add=(m,x,y,z,par)=>{m.position.set(x,y,z);(par||G).add(m);return m},pm=(geo,c,o2)=>{const m=new THREE.Mesh(geo,toonMat(c,o2));m.castShadow=true;return m};
  add(tMesh(new THREE.BoxGeometry(1.9,.06,.6),0xc98f5a),0,TH,0);add(pm(new THREE.BoxGeometry(1.86,.4,.02),0xff7fae),0,TH-.23,.3);
  for(const [x,z] of[[-.88,-.24],[.88,-.24],[-.88,.24],[.88,.24]])add(pm(new THREE.CylinderGeometry(.03,.03,TH,8),0x8a5a3a),x,TH/2,z);
  const gr=add(new THREE.Group(),SCN.JUJU_X,y0,-.02);add(tMesh(new THREE.BoxGeometry(.16,.18,.16),0x7a4a2a),0,.09,0,gr);add(tMesh(new THREE.CylinderGeometry(.09,.05,.1,14),0xd9b36b),0,.23,0,gr);
  const crank=add(new THREE.Group(),0,.29,0,gr);add(pm(new THREE.BoxGeometry(.14,.015,.02),0x444444),.07,0,0,crank);const knob=add(pm(new THREE.SphereGeometry(.024,10,8),0xff4f93),.14,.03,0,crank);
  const beans=[];for(let i=0;i<6;i++){const bn=add(pm(new THREE.SphereGeometry(.018,8,6),0x3a2114),0,.3,0,gr);bn.scale.set(1,.7,.8);beans.push(bn)}
  const mc=add(new THREE.Group(),.05,y0,-.12);add(tMesh(new THREE.BoxGeometry(.46,.5,.06),0xcfd6dd),0,.25,-.06,mc);add(tMesh(new THREE.BoxGeometry(.46,.15,.24),0xe85d75),0,.43,.04,mc);add(pm(new THREE.BoxGeometry(.46,.02,.24),0x33343c),0,.01,.04,mc);
  for(const x of[-.1,.1])add(pm(new THREE.CylinderGeometry(.012,.012,.04,8),0x33343c),x,.335,.08,mc);
  const CUPH=.0875,HOME=[[-.05,-.04],[.15,-.04]],SPOT=[[-.38,.12],[-.2,.12]],cups=HOME.map(p=>add(scnCup(),p[0],y0+CUPH,p[1]));
  const esp=HOME.map(p=>add(scnStream(0x3a2114,.007),p[0],y0+.315,p[1]));
  const tin=add(new THREE.Group(),SPOT[0][0],y0+.4,SPOT[0][1]);add(tMesh(new THREE.CylinderGeometry(.04,.04,.09,14),0xf3e3c3),0,0,0,tin);add(pm(new THREE.CylinderGeometry(.0415,.0415,.035,14),0xd8343c),0,0,0,tin);tin.visible=false;
  const cream=add(scnStream(0xfff1c9,.014),0,0,0),milk=add(scnStream(0xffffff,.012),0,0,0);
  let carton=null;try{carton=milkCarton('low')}catch(e){}
  if(!carton){carton=new THREE.Group();const bx=tMesh(new THREE.BoxGeometry(.24,.5,.24),0x4d9bff);bx.position.y=.25;carton.add(bx)}add(carton,-1.25,y0,.12);carton.visible=false;
  const puffs=[];for(let i=0;i<6;i++)puffs.push(add(new THREE.Mesh(new THREE.SphereGeometry(.03,8,6),new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0,depthWrite:false})),0,0,0));
  G.updateMatrixWorld(true);
  const liqY=c=>c.position.y+c.userData.liq.position.y*1.25;
  const place=()=>{const hp=F.pt(SCN.JUJU_X,SCN.STAND_Z),mp=F.pt(SCN.MOO_X,SCN.STAND_Z);hs.pin=hp;hs.face=K.rot;her.position.x=hp[0];her.position.z=hp[1];ps.face=K.rot;her.rotation.y=K.rot;
   if(scnMM()){MM.goal=null;MM.hold={x:mp[0],z:mp[1],face:K.rot};MM.root.position.x=mp[0];MM.root.position.z=mp[1];MM.face=K.rot}G.visible=true;G.updateMatrixWorld(true)};
  const steps=[
   // 0 fade out, put everyone behind the table, fade in
   {dur:.45,enter(){scnFade(true)},exit(){place();scnFade(false);scnCam(F,1.5,1.85,5.2,0,1.2,-.4,true)}},
   // 1 wide: the cooking show
   {dur:2.4,enter(){scCap(null,'Two Spanish lattes, coming right up.',2.2);if(A.Nod){A.Nod.reset().play();anim.nodT=1.1}if(scnMM())mmNod(.9)},tick(k){scnCam(F,1.5-.7*k,1.85-.15*k,5.2-1.2*k,0,1.2,-.4)}},
   // 2 close-up: Juju cranks the hand grinder, beans rattle
   {dur:3.2,enter(){scnCam(F,1.25,TH+.5,.95,SCN.JUJU_X,TH+.2,-.05,true);scCap('Juju','Fresh beans. Hard-won beans.',2.6);
     scnPose(hs,(t,dt,B,face)=>{knob.getWorldPosition(v);const p=scnAim(B,face,'Right',v,.1);gr.getWorldPosition(v);v.y+=.2;return Object.assign(p,scnAim(B,face,'Left',v,.2))})},
    tick(k,dt,sec){crank.rotation.y=-sec*9;beans.forEach((bn,i)=>bn.position.set(.04*Math.sin(sec*23+i*2),.3+.035*Math.abs(Math.sin(sec*17+i)),.04*Math.cos(sec*19+i*3)));
     if(((sec*9)|0)!==(((sec-dt)*9)|0))scnTone(170+Math.random()*130,.05,.03,'square');scnCam(F,1.25-.15*k,TH+.5,.95,SCN.JUJU_X,TH+.2,-.05)},
    exit(){scnPose(hs,null)}},
   // 3 close-up: espresso streams into the two cups
   {dur:2.8,enter(){scnCam(F,.32,TH+.3,1.0,.05,TH+.2,-.05,true);scCap(null,'Two shots of espresso.',2.2);scnTone(95,2.2,.02,'sawtooth');scnTone(2400,.5,.012,'square')},
    tick(k){cups.forEach((c,i)=>{scnFill(c,.45*scnEase((k-.15)/.7),0x3a2114);const s=esp[i];s.visible=k>.12&&k<.86;s.scale.y=Math.max(.02,s.position.y-liqY(c))});scnCam(F,.32-.1*k,TH+.3,1.0-.1*k,.05,TH+.2,-.05)},
    exit(){for(const s of esp)s.visible=false}},
   // 4 Moomoo pours condensed milk, far too much; Juju is not impressed
   {dur:4.6,enter(){flag={};tin.visible=true;scnCam(F,-.95,TH+.55,1.1,-.3,TH+.25,.1,true);scCap('Moomoo','Condensed milk. Trust me.',1.8);
     if(scnMM()){scnPose(ms,(t,dt,B,face)=>{v.set(flag.sx==null?SPOT[0][0]:flag.sx,y0+.4,SPOT[0][1]);G.localToWorld(v);return scnAim(B,face,'Left',v,.08)});
      ms.after=B=>{handPos(B,'Left',v);G.worldToLocal(v);tin.position.copy(v)}}},
    tick(k,dt,sec){const u=scnEase(k/.14);cups.forEach((c,i)=>{c.position.x=HOME[i][0]+(SPOT[i][0]-HOME[i][0])*u;c.position.z=HOME[i][1]+(SPOT[i][1]-HOME[i][1])*u;c.position.y=y0+CUPH+.08*Math.sin(Math.PI*u)});
     flag.sx=SPOT[0][0]+(SPOT[1][0]-SPOT[0][0])*scnEase((k-.48)/.08);if(!scnMM())tin.position.set(flag.sx,y0+.4,SPOT[0][1]);
     const pour=(k>.16&&k<.46)||(k>.58&&k<.93);tin.rotation.z+=((pour?-1.9:-.3)-tin.rotation.z)*Math.min(1,dt*8);
     cream.visible=pour;cream.position.set(tin.position.x+.03,tin.position.y-.02,tin.position.z);cream.scale.y=Math.max(.02,cream.position.y-(y0+.17));
     const la=.45+.55*scnEase((k-.16)/.2),lb=.45+.55*scnEase((k-.58)/.2);scnFill(cups[0],la,la>.6?0xc89a6a:0x6b4226);scnFill(cups[1],lb,lb>.6?0xc89a6a:0x6b4226);
     scnFoam(cups[0],(k-.3)/.16,0xfff1c9);scnFoam(cups[1],(k-.74)/.19,0xfff1c9);
     if(pour&&((sec*5)|0)!==(((sec-dt)*5)|0))scnTone(240+Math.random()*60,.12,.03,'sine');
     if(k>=.4&&!flag.wide){flag.wide=1;scnCam(F,.1,1.5,3.0,-.05,1.2,-.4,true);scnPose(hs,t=>Object.assign({NK:[.28*Math.sin(t*9),1,.1]},POSES.hipsHands));scCap('Juju','Moomoo. MOOMOO. That is enough.',2)}
     if(k>=.74&&!flag.reply){flag.reply=1;scCap('Moomoo',"It's a Spanish latte. That IS the recipe.",2.2)}
     if(flag.wide)scnCam(F,.1,1.5,3.0,-.05,1.2,-.4);else scnCam(F,-.95,TH+.55,1.1,-.3,TH+.25,.1)},
    exit(){tin.visible=false;cream.visible=false;ms.after=null;scnPose(ms,null);scnPose(hs,null)}},
   // 5 the little low-fat carton hops up onto the table and pours itself in
   {dur:3.6,enter(){flag={};carton.visible=true;scnCam(F,-.1,TH+.4,1.25,-.5,TH+.28,.1,true);scCap('Low Fat','Allow me.',2);sfx('grab')},
    tick(k,dt,sec){let e=0;
     if(k<.25){const u=k/.25;carton.position.x=-1.25+.42*u;carton.position.y=y0-.45*(1-u)+.4*Math.sin(Math.PI*u)}
     else if(k<.4){carton.position.x=-.83;carton.position.y=y0+.08*Math.abs(Math.sin((k-.25)/.15*Math.PI*2))}
     else{e=k<.55?scnEase((k-.4)/.15):k>.85?1-scnEase((k-.85)/.15):1;carton.position.x=-.83;carton.position.y=y0+.3*e}
     carton.rotation.z=-1.4*e;const pour=k>.55&&k<.85,H=.5;milk.visible=pour;milk.position.set(carton.position.x+H*Math.sin(1.4*e),carton.position.y+H*Math.cos(1.4*e),.12);milk.scale.y=Math.max(.02,milk.position.y-(y0+.17));
     if(pour){const u=(k-.55)/.3;for(const c of cups){scnFill(c,1,0xd9b48a);scnFoam(c,.6+.4*u,0xffffff)}if(((sec*6)|0)!==(((sec-dt)*6)|0))scnTone(300+Math.random()*80,.1,.03,'sine')}
     scnCam(F,-.1,TH+.4,1.25-.1*k,-.5,TH+.28,.1)},
    exit(){milk.visible=false;carton.rotation.z=0;carton.position.y=y0}},
   // 6 lids on, steam, cups up: cheers
   {dur:3.2,enter(){flag={};ph=0;for(const c of cups){c.userData.lid.visible=true;c.userData.foam.visible=false}scnTone(900,.06,.05,'square');scnTone(1000,.06,.05,'square',.12);
     scnCam(F,0,1.5,3.1,-.05,1.3,-.4,true);const cl=()=>.12*Math.max(0,1-Math.abs(ph-.5)/.08),up=()=>scnEase(ph/.4);
     scnPose(hs,()=>({RA:[-.35-.25*cl(),-.5+.5*up(),.6],RF:[-.3-.3*cl(),.2+.6*up(),.5]}));hs.after=B=>{handPos(B,'Right',v);G.worldToLocal(v);cups[1].position.copy(v);cups[1].position.y-=.02};
     if(scnMM()){scnPose(ms,()=>({LA:[.35+.25*cl(),-.5+.5*up(),.6],LF:[.3+.3*cl(),.2+.6*up(),.5]}));ms.after=B=>{handPos(B,'Left',v);G.worldToLocal(v);cups[0].position.copy(v);cups[0].position.y-=.02}}},
    tick(k,dt,sec){ph=k;if(k>=.5&&!flag.clink){flag.clink=1;scnTone(1568,.5,.06,'triangle');scnTone(2093,.6,.05,'triangle',.03);scCap(null,'Cheers.',1.6)}
     puffs.forEach((p,i)=>{const c=cups[i%2],f=(sec*.6+i*.33)%1;p.position.set(c.position.x+.02*Math.sin(sec*2+i),c.position.y+.12+f*.22,c.position.z);p.scale.setScalar(1+f*1.5);p.material.opacity=.35*(1-f)});
     scnCam(F,0,1.5-.05*k,3.1-.5*k,-.05,1.3,-.4)}}];
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);
  scPlay(scnSteps('brew scene',steps,bail),fin,()=>{});
 }catch(e){dbgNote('brew scene',e);fin()}}

// ================= Scene 2: the bench by the lake, the fountain, and a game of charades =================
function sceneBench(stars,done){
 let benchCup=null,gave=false,F=null;
 const fin=scnOnce(()=>{try{scnChoices()}catch(e){}
  try{if(benchCup){if(scnMM()&&!MS.cupsMm)MS.cupsMm=benchCup;else scene.remove(benchCup);benchCup=null}
   if(!gave&&scnMM()&&!MS.cupsMm&&MS.cups&&MS.cups.length>1)MS.cupsMm=MS.cups.pop();
   if(scnMM()){MM.carry=MS.cupsMm?1:0;MM.goal=null}MS.herCarry=MS.cups&&MS.cups.length?1:0;
   if(F){const p=F.pt(SCN.SEAT_X,.7);her.position.x=p[0];her.position.z=p[1];ps.face=F.face}}catch(e){dbgNote('bench end',e)}
  try{scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('bench done',e)}});
 const bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{
  const b=MS.bench;if(!b){fin();return}
  hbInit();stars=Math.max(1,Math.min(3,stars|0||1));const f=b.face,PI=Math.PI;
  F=scnFrame(b.x-Math.sin(f)*SCN.BENCH_BACK,b.z-Math.cos(f)*SCN.BENCH_BACK,f);// origin = middle of the bench, facing the water
  const hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},mm=scnMM();let flag={},h0=null,m0=null;
  const seatH=F.pt(SCN.SEAT_X,SCN.SEAT_Z),seatM=F.pt(-SCN.SEAT_X,SCN.SEAT_Z),frontH=F.pt(SCN.SEAT_X,.6),frontM=F.pt(-SCN.SEAT_X,.6),spot=F.pt(0,SCN.ACT_FW);
  const hisPos=()=>[MM.root.position.x,MM.root.position.z],sitK=k=>scnEase((k-.3)/.7);
  const line={3:'Still steaming and full to the lid. Who ARE you?',2:"Warm, and mostly in the cup. I'm proud of you.",1:"It's… coffee-adjacent. Still my favourite delivery."}[stars];
  const camLake=cut=>scnCam(F,2.5,1.6,2.5,0,.85,.15,cut),camBack=(k,cut)=>scnCam(F,.95,1.7,-2.3+.4*k,0,1.5,14,cut),camActor=cut=>scnCam(F,-.35,1.6,-1.9,-.05,1.15,SCN.ACT_FW,cut);
  // one round of charades: he loops the act until she taps the right answer
  const round=(item,idx)=>{let win=-1,tries=0;return{
   enter(){win=-1;scnPose(ms,item.fn);const opts=scnShuffle([item,...scnShuffle(CHARADES.filter(c=>c!==item)).slice(0,2)]);scCap(null,idx?'And this one?':'What is Moomoo doing?',999);
    scnChoices(`Charades · ${idx+1} of 3`,opts.map(o=>o.name),(i,btn)=>{if(win>=0)return;
     if(opts[i]===item){win=SC.st;scnChoices();scnPose(ms,POSES.cheer);mmJump();chime('step');scCap('Moomoo',`YES! ${item.name}!`,1.6)}
     else{btn.disabled=true;sfx('lose');scCap('Moomoo',CHARADES_WRONG[tries++%CHARADES_WRONG.length].replace('%',opts[i].name),2.6)}})},
   tick(k,dt,sec){if(win>=0&&sec-win>1.5)scNext()},
   exit(){scnChoices();scnPose(ms,null);if(MM.hold)MM.hold.face=f+PI}}};
  const steps=[
   // 0 they walk up to the bench (camera on the lake side, looking back at it)
   {enter(){scnCam(F,1.6,1.7,5.0,0,.95,.2,true);scCap('Moomoo','Our bench. You made it.',2.2);if(mm)MM.goal={x:frontM[0],z:frontM[1],speed:2.6,stop:.15};scWalk(frontH[0],frontH[1],()=>scNext(),false)},
    tick(){scnCam(F,1.6,1.7,5.0,0,.95,.2)}},
   // 1 turn round and sit down side by side
   {dur:1.4,enter(){h0=[her.position.x,her.position.z];hs.face=f;if(mm){MM.goal=null;m0=hisPos();MM.hold={x:m0[0],z:m0[1],face:MM.face}}},
    tick(k){const e=scnEase(k/.6);hs.pin=scnLerp(h0,seatH,e);hs.sit=sitK(k);if(mm){const p=scnLerp(m0,seatM,e);MM.hold={x:p[0],z:p[1],face:angLerp(MM.face,f,.18)};ms.sit=sitK(k)}scnCam(F,1.6+.9*k,1.7-.1*k,5.0-2.5*k,0,.95-.1*k,.2-.05*k)},
    exit(){hs.pin=seatH;hs.sit=1;if(mm){MM.hold={x:seatM[0],z:seatM[1],face:f};ms.sit=1}}},
   // 2 she hands him his coffee; he rates the delivery
   {dur:4.2,enter(){flag={};camLake(true);scnPose(hs,{RA:[-.7,-.45,.45],RF:[-.9,.05,.35]});if(mm)scnPose(ms,{RA:[.25,-.7,.6],RF:[.85,.15,.45]})},
    tick(k){camLake();if(k>=.28&&!flag.give){flag.give=1;if(mm&&MS.cups.length>1&&!MS.cupsMm){MS.cupsMm=MS.cups.pop();MM.carry=0;gave=true;sfx('grab')}}
     if(k>=.4&&!flag.rate){flag.rate=1;scnPose(hs,null);scnPose(ms,null);chime('quest');scCap('Moomoo','★'.repeat(stars)+'☆'.repeat(3-stars)+'  '+line,3.4)}}},
   // 3 the Dubai Fountain starts (seen from behind the bench, over their shoulders)
   {dur:4.4,enter(){flag={};try{if(DTF&&!DTF.show){if(!night){DTF.dimmed=1;setNight(true)}startShow(false,0)}}catch(e){dbgNote('fountain',e)}camBack(0,true);scCap('Moomoo','Front row seats.',1.8)},
    tick(k){camBack(k);if(mm&&k>=.5&&!flag.ask){flag.ask=1;scCap('Moomoo',"While it warms up… charades? I'll go first.",2.4)}}}];
  if(mm){const picks=scnShuffle(CHARADES).slice(0,3);
   steps.push(
   // 4 he puts his cup on the bench, gets up and takes the stage in front of it
   {dur:2.2,enter(){flag={};camActor(true);if(MS.cupsMm){benchCup=MS.cupsMm;MS.cupsMm=null;const p=F.pt(-SCN.SEAT_X-.34,-.02);benchCup.position.set(p[0],F.y+SCN.SEAT_Y+.12,p[1]);benchCup.rotation.set(0,f,0);benchCup.visible=true}},
    tick(k){ms.sit=1-scnEase(k/.3);if(k>=.3&&!flag.go){flag.go=1;ms.sit=0;MM.hold=null;MM.goal={x:spot[0],z:spot[1],speed:2.4,stop:.15}}},
    exit(){ms.sit=0;MM.goal=null;MM.hold={x:spot[0],z:spot[1],face:f+PI}}},
   // 5–7 three rounds
   ...picks.map(round),
   // 8 "your turn": she gets up
   {dur:1.6,enter(){scnCam(F,-.75,1.7,SCN.ACT_FW+1,SCN.SEAT_X*.8,1.15,.5,true);scCap('Moomoo','Okay, okay. Your turn.',1.6);hs.face=f},
    tick(k){hs.sit=1-scnEase(k/.5);hs.pin=scnLerp(seatH,frontH,scnEase((k-.3)/.6))},exit(){hs.sit=0;hs.pin=frontH}},
   // 9 she does a very stiff T-pose; he guesses wrong twice, then recognises himself
   {dur:8.4,enter(){flag={};scnPose(hs,POSES.tpose);scnPose(ms,{RA:[-.15,-.85,.35],RF:[.35,.85,.35],LA:[.3,-.8,.3],LF:[-.85,.1,.4]})},
    tick(k,dt,sec){if(sec>=.9&&!flag.a){flag.a=1;scCap('Moomoo','…A scarecrow?',1.6)}if(sec>=2.7&&!flag.b){flag.b=1;scCap('Moomoo','An airplane?',1.6)}
     if(sec>=4.5&&!flag.c){flag.c=1;scnPose(ms,POSES.tpose);sfx('go');scCap('Moomoo',"Wait. That's ME, an hour ago, when I first loaded into this game.",3.6)}
     if(sec>=6.6&&!flag.d){flag.d=1;if(A.Nod){A.Nod.reset().play();anim.nodT=1.2}chime('heart')}},
    exit(){scnPose(hs,null);scnPose(ms,null)}},
   // 10 both sit back down; he picks his cup up again
   {dur:2.6,enter(){flag={};scnCam(F,2.6,1.6,2.6,0,.9,.15,true);hs.face=f;MM.hold=null;MM.goal={x:frontM[0],z:frontM[1],speed:3,stop:.15}},
    tick(k){hs.pin=scnLerp(frontH,seatH,scnEase(k/.4));hs.sit=scnEase((k-.2)/.5);
     if(k>=.55){if(!flag.s){flag.s=1;MM.goal=null;m0=hisPos()}const e=scnEase((k-.55)/.25),p=scnLerp(m0,seatM,e);MM.hold={x:p[0],z:p[1],face:angLerp(MM.face,f,.2)};ms.sit=scnEase((k-.65)/.35)}
     scnCam(F,2.6-.1*k,1.6,2.6-.1*k,0,.9-.05*k,.15)},
    exit(){hs.pin=seatH;hs.sit=1;MM.goal=null;MM.hold={x:seatM[0],z:seatM[1],face:f};ms.sit=1;if(benchCup&&!MS.cupsMm){MS.cupsMm=benchCup;benchCup=null}}})}
  // last: a quiet beat, leaning in, watching the fountain
  steps.push({dur:5,enter(){flag={};scnCam(F,0,1.75,-2.4,0,1.6,16,true);scnPose(hs,{SP:[-.16,1,0]});if(mm)scnPose(ms,{SP:[.16,1,0]})},
   tick(k,dt,sec){scnCam(F,0,1.75+.35*k,-2.4-.3*k,0,1.6+.4*k,16);if(sec>=2.4&&!flag.h){flag.h=1;chime('heart')}}});
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);
  scPlay(scnSteps('bench scene',steps,bail),fin,()=>{});
 }catch(e){dbgNote('bench scene',e);fin()}}
