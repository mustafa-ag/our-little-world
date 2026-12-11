// ---------- v18 missions: played with your own two feet (no "walk into a beam and a toast says done") ----------
// A quest step {type:'mission',target:id} hands control to MISSIONS[id] until it calls mqWin().
const MS={on:false,id:null,phase:'',objs:[],hud:null,cups:[],cupsMm:null,linger:0,card:'',herCarry:0};
const MISSIONS={};
// later mission files add themselves to Menu → Missions here: {qid,title,place:'Shown name',loc:'location id it starts in',stageKey:'x_stage',inside:'interior location id, if it has one',exit:'where Leave takes her from that interior'}
const MQ_MENU=[];
function mqInject(){if(!GD||GD._v18)return;GD._v18=1;
 GD.quests=GD.quests.filter(q=>q.id!=='q_date'&&q.id!=='q_coffee_run');
 GD.quests.unshift({id:'q_coffee_run3d',title:'Coffee Run',giver:'moomoo',
  intro:"I need a Spanish latte. A real one, from the kiosk by Dubai Mall. Take us to Downtown?",
  steps:[{type:'mission',target:'coffee_run',hint:'Coffee run in Downtown Dubai'}],
  complete:"Best coffee I've ever had. And it's not even about the coffee.",
  rewardHearts:3,rewardCoins:20,rewardNpc:'moomoo',rewardMemory:'mem_oasis_coffee'})}
{const _ok=stepOk;stepOk=function(st){return st.type==='mission'?!!MISSIONS[st.target]:_ok(st)}}
{const _sq=spawnQuestThings;spawnQuestThings=function(){_sq();const st=curStep();
  if(st&&st.type==='mission'&&MISSIONS[st.target]){mqStop(true);MS.linger=0;herCarry(0);if(MS.cupsMm){scene.remove(MS.cupsMm);MS.cupsMm=null}MM.carry=0;MS.on=true;MS.id=st.target;MISSIONS[st.target].enter()}
  else if(MS.on){mqStop();if(!(MS.linger>0))herCarry(0)}}}
{const _rq=refreshQuestCard;refreshQuestCard=function(){_rq();if(MS.on&&MS.card)$('qtext').textContent=MS.card}}
function mqCard(t){document.body.classList.toggle('ms',MS.on);if(MS.card===t)return;MS.card=t;$('qtext').textContent=t}
function mqStop(keepHud){for(const o of MS.objs){o.parent&&o.parent.remove(o);o.userData.dom&&o.userData.dom.remove()}MS.objs=[];markers=markers.filter(m=>m.parent);
 MS.on=false;MS.phase='';MS.card='';document.body.classList.remove('ms');MM.goal=null;MM.carry2=0;cbStop();if(SC.on)scEnd();if(!keepHud)mqHud(false)}
function mqWin(){mqStop();advance()}
function mqGoal(x,z,label,hidden){for(const m of markers)m.parent&&m.parent.remove(m);const g=beamAt(x,z,{type:'mission',label});g.visible=!hidden;markers=[g];MS.objs.push(g);return g}
function mqNoGoal(){for(const m of markers)m.parent&&m.parent.remove(m);markers=[]}
function mqAdd(o,toCity=true){(toCity?cityGroup:scene).add(o);MS.objs.push(o);return o}
// HUD: her hearts, the boss bar, and (while carrying coffee) heat / coffee / slosh
function mqHud(mode){if(!MS.hud){const d=document.createElement('div');d.id='mhud';d.className='hud card';
  d.innerHTML='<div class="mr" id="mrl"><span class="ml">You</span><b id="mlives"></b></div><div class="mr" id="mrb"><span class="ml" id="mbn">Full Fat</span><div class="mb"><i id="mhb"></i></div></div><div class="mr mdl"><span class="ml">Heat</span><div class="mb"><i id="mh1"></i></div></div><div class="mr mdl"><span class="ml">Coffee</span><div class="mb"><i id="mh2"></i></div></div><div class="mr mdl"><span class="ml">Slosh</span><div class="mb"><i id="mh3"></i></div></div>';
  document.body.append(d);MS.hud=d}
 MS.hud.style.display=mode?'block':'none';if(!mode)return;
 $('mrl').style.display=mode==='deliver'||mode==='bar'?'none':'flex';$('mrb').style.display=mode==='boss'||mode==='bar'?'flex':'none';for(const e of MS.hud.querySelectorAll('.mdl'))e.style.display=mode==='deliver'?'flex':'none';cbLives()}
function mqHudSet(h,c,s){$('mh1').style.width=Math.max(0,h)+'%';$('mh2').style.width=Math.max(0,c)+'%';$('mh3').style.width=Math.min(100,s*100)+'%';
 $('mh3').style.background=s>.75?'#ff4f5e':s>.45?'#ffc23f':'#5fd39a';$('mh1').style.background=h<25?'#7fb2ff':'linear-gradient(90deg,#ff8a3d,#ff4f5e)'}
// ---- props ----
function cupMesh(){const g=new THREE.Group();
 const body=tMesh(new THREE.CylinderGeometry(.05,.038,.14,16),0xffffff);g.add(body);
 const sl=new THREE.Mesh(new THREE.CylinderGeometry(.052,.046,.06,16,1,true),toonMat(0xb07a4a,{side:THREE.DoubleSide}));g.add(sl);
 const lid=new THREE.Mesh(new THREE.CylinderGeometry(.054,.054,.018,16),toonMat(0x3a2a22));lid.position.y=.078;g.add(lid);
 const st=new THREE.Mesh(new THREE.SphereGeometry(.03,8,6,0,6.283,0,1.4),new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.35,depthWrite:false}));st.position.y=.12;st.scale.set(1,2.2,1);g.add(st);g.userData.steam=st;
 g.scale.setScalar(1.25);return g}
function labelTex(text,bg){const c=document.createElement('canvas');c.width=256;c.height=128;const x=c.getContext('2d');x.fillStyle=bg;x.fillRect(0,0,256,128);x.fillStyle='#fff';x.font='700 50px Fredoka,system-ui,sans-serif';x.textAlign='center';x.textBaseline='middle';
 const w=text.split(' ');if(w.length>1){x.fillText(w.slice(0,-1).join(' '),128,38);x.fillText(w[w.length-1],128,92)}else x.fillText(text,128,64);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t}
// a milk carton with a face. kind: 'full' (angry, red) → 'semi' → 'light' → 'low' (happy, blue). ~0.56 m tall, origin at its feet, faces +z
const MILK_SKIN={full:['FULL FAT','#e23b3b',1],semi:['HALF FAT','#f08a24',1],light:['A BIT FAT','#3aa76d',1],low:['LOW FAT','#3d8bfd',0]};
function milkCarton(kind='low'){const g=new THREE.Group(),k=new THREE.Group(),u=g.userData;k.scale.setScalar(.7);g.add(k);u.k=k;
 const body=tMesh(new THREE.BoxGeometry(.34,.4,.34),0xfafcff);body.position.y=.26;k.add(body);
 const rg=new THREE.CylinderGeometry(.2,.2,.34,3);rg.rotateZ(Math.PI/2);rg.rotateX(-Math.PI/2);const roof=tMesh(rg,0xfafcff);roof.position.y=.56;k.add(roof);
 const fin=tMesh(new THREE.BoxGeometry(.34,.07,.035),0xfafcff);fin.position.y=.785;k.add(fin);
 u.band=new THREE.Mesh(new THREE.BoxGeometry(.352,.17,.352),toonMat(0xffffff));u.band.position.y=.17;k.add(u.band);
 const dark=new THREE.MeshBasicMaterial({color:0x1c1410}),white=new THREE.MeshBasicMaterial({color:0xffffff});u.brows=[];u.arms=[];
 for(const sx of[-1,1]){const e=new THREE.Mesh(new THREE.SphereGeometry(.046,12,10),white);e.position.set(sx*.075,.375,.165);k.add(e);const p=new THREE.Mesh(new THREE.SphereGeometry(.023,10,8),dark);p.position.set(sx*.075,.372,.203);k.add(p);
  const b=new THREE.Mesh(new THREE.BoxGeometry(.1,.022,.02),dark);b.position.set(sx*.078,.44,.19);b.rotation.z=sx*.5;k.add(b);u.brows.push(b);
  const arm=tMesh(new THREE.CylinderGeometry(.026,.026,.2,8),0xfafcff);arm.position.set(sx*.23,.3,0);arm.rotation.z=sx*.9;k.add(arm);u.arms.push(arm);
  const ft=tMesh(new THREE.SphereGeometry(.075,10,8),0x30343c);ft.scale.set(1,.5,1.3);ft.position.set(sx*.09,.04,.03);k.add(ft)}
 u.frown=new THREE.Mesh(new THREE.TorusGeometry(.05,.012,6,14,Math.PI),dark);u.frown.position.set(0,.285,.174);k.add(u.frown);
 u.smile=new THREE.Mesh(new THREE.TorusGeometry(.05,.012,6,14,Math.PI),dark);u.smile.rotation.z=Math.PI;u.smile.position.set(0,.325,.174);k.add(u.smile);
 milkSkin(g,kind);return g}
function milkSkin(g,kind){const u=g.userData,s=MILK_SKIN[kind]||MILK_SKIN.low;u.kind=MILK_SKIN[kind]?kind:'low';if(u.band.material.map)u.band.material.map.dispose();u.band.material.map=labelTex(s[0],s[1]);u.band.material.needsUpdate=true;
 for(const b of u.brows)b.visible=!!s[2];u.frown.visible=!!s[2];u.smile.visible=!s[2]}
function ingredient(kind){const g=new THREE.Group();
 if(kind==='tin'){const b=tMesh(new THREE.CylinderGeometry(.1,.1,.15,16),0xf4f7ff);b.position.y=.12;g.add(b);const l=new THREE.Mesh(new THREE.CylinderGeometry(.103,.103,.09,16,1,true),toonMat(0x3d8bfd));l.position.y=.12;g.add(l);
  const t=new THREE.Mesh(new THREE.CylinderGeometry(.1,.1,.012,16),toonMat(0xc9ccd4));t.position.y=.2;g.add(t)}
 else{const b=tMesh(new THREE.SphereGeometry(.085,10,8),0x4a2a14);b.scale.set(1,1.35,.8);b.position.y=.14;b.rotation.z=.4;g.add(b)}
 const glow=new THREE.Mesh(new THREE.TorusGeometry(.26,.025,8,24).rotateX(Math.PI/2),new THREE.MeshBasicMaterial({color:0xffd36b,transparent:true,opacity:.8}));glow.position.y=.03;g.add(glow);
 g.scale.setScalar(kind==='tin'?1.5:1.2);return g}
function benchMesh(){const g=new THREE.Group();
 for(let i=0;i<3;i++){const s=tMesh(new THREE.BoxGeometry(1.8,.05,.13),0xb9824f);s.position.set(0,.46,-.18+i*.15);g.add(s)}
 for(let i=0;i<2;i++){const s=tMesh(new THREE.BoxGeometry(1.8,.12,.04),0xb9824f);s.position.set(0,.66+i*.16,-.3);s.rotation.x=-.15;g.add(s)}
 for(const x of[-.78,.78]){const l=tMesh(new THREE.BoxGeometry(.06,.46,.5),0x2c2c30);l.position.set(x,.23,-.06);g.add(l)}g.traverse(o=>{if(o.isMesh)o.receiveShadow=true});return g}
const SPL={pool:[]};
function splash(p,n=14,col=0x7a4a26,pow=1){for(let i=0;i<n;i++){let d=SPL.pool.find(x=>!x.visible);if(!d){if(SPL.pool.length>90)return;d=new THREE.Mesh(new THREE.SphereGeometry(.035,6,4),new THREE.MeshBasicMaterial({color:col}));scene.add(d);SPL.pool.push(d)}
 d.material.color.set(col);d.visible=true;d.position.copy(p);d.scale.setScalar(.7+Math.random()*pow);const a=Math.random()*6.283,s=(1+Math.random()*1.6)*pow;d.userData.v=new THREE.Vector3(Math.cos(a)*s,1.5+Math.random()*2*pow,Math.sin(a)*s);d.userData.t=1.2}}
function splashTick(dt){for(const d of SPL.pool){if(!d.visible)continue;const v=d.userData.v;v.y-=12*dt;d.position.addScaledVector(v,dt);d.userData.t-=dt;if(d.userData.t<=0||d.position.y<0)d.visible=false}}
function sfx(kind){if(!SND.ctx||!SND.on)return;const t=SND.ctx.currentTime;
 if(kind==='grab')[784,1047].forEach((f,i)=>tone(f,t+i*.06,.25,.06,'triangle'));
 else if(kind==='spill'){tone(180,t,.35,.08,'sawtooth');tone(120,t+.08,.4,.06,'sine')}
 else if(kind==='beep')tone(660,t,.18,.07,'square');else if(kind==='go')tone(990,t,.35,.08,'square');
 else if(kind==='lose')[523,440,349].forEach((f,i)=>tone(f,t+i*.12,.3,.06,'triangle'));
 else if(kind==='swing'){tone(520,t,.09,.03,'sawtooth');tone(330,t+.04,.1,.03,'sawtooth')}
 else if(kind==='bonk'){tone(170,t,.16,.1,'square');tone(340,t,.1,.05,'triangle')}
 else if(kind==='thud'){tone(62,t,.4,.16,'sine');tone(90,t,.2,.08,'triangle')}
 else if(kind==='ouch'){tone(392,t,.14,.07,'triangle');tone(311,t+.1,.22,.07,'triangle')}
 else if(kind==='boing'){tone(210,t,.12,.07,'triangle');tone(320,t+.07,.16,.06,'triangle')}
 else if(kind==='pop')[660,880,1320].forEach((f,i)=>tone(f,t+i*.05,.2,.06,'triangle'));
 else if(kind==='squirt'){tone(700,t,.1,.04,'sine');tone(500,t+.05,.14,.04,'sine')}}
// ---- her cups ----
function herCarry(n){for(const c of MS.cups)scene.remove(c);MS.cups=[];for(let i=0;i<n;i++){const c=cupMesh();scene.add(c);MS.cups.push(c)}MS.herCarry=n?1:0}
const _hv=new THREE.Vector3();
// every frame after the animation: carry pose, scene poses, the swing, then stick cups and tools to the hands
function poseTick(dt,t){hbInit();const vis=her.visible&&!driving;
 if(vis&&HB.Hips){if(MS.herCarry&&MS.cups.length)poseApply(HB,ps.face,POSES.carry,1);
  if(ACT.her)try{ACT.her(HB,ps.face,t,dt)}catch(e){dbgNote('her pose',e);ACT.her=null}}
 cbPose(dt,t,vis);
 for(const f of ACT.extra.slice())try{f(t,dt)}catch(e){dbgNote('extra pose',e);ACT.extra.length=0}
 MS.cups.forEach((c,i)=>{if(c.userData.free)return;c.visible=vis;if(!vis||!HB.Hips)return;handPos(HB,i?'Right':'Left',_hv);c.position.copy(_hv);c.position.y-=.03;c.rotation.set(0,ps.face,0);
  c.userData.steam.visible=(MS.heat==null?100:MS.heat)>20;c.userData.steam.position.y=.12+Math.sin(t*3+i)*.01});
 if(MS.cupsMm&&MM.ready&&!MS.cupsMm.userData.free){handPos(MM.bones,'Right',_hv);MS.cupsMm.position.copy(_hv);MS.cupsMm.position.y-=.03;MS.cupsMm.rotation.set(0,MM.face,0);MS.cupsMm.visible=MM.root.visible}
 if(MS.linger>0){MS.linger-=dt;if(MS.linger<=0){herCarry(0);if(MS.cupsMm){scene.remove(MS.cupsMm);MS.cupsMm=null;MM.carry=0}}}
 if(CB.shake>0){CB.shake-=dt;const k=Math.max(0,CB.shake)*.6;camera.position.x+=(Math.random()-.5)*k;camera.position.y+=(Math.random()-.5)*k}}
function pathAt(path,f){let L=pathLen(path)*f;for(let i=1;i<path.length;i++){const a=path[i-1],b=path[i],l=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<=l||i===path.length-1){const k=l?Math.min(1,L/l):0;return[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k]}L-=l}return path[0]}
function freeNear(x,z,r0,r1,n,clear=.8){const out=[];for(let r=r0;r<r1;r+=2.5)for(let k=0;k<12;k++){const a=k/12*6.283+r*.37,px=x+Math.cos(a)*r,pz=z+Math.sin(a)*r;if(navOk(px,pz)&&okSpot(px,pz,clear))out.push([px,pz])}return n?spread(out,n):out}

// ================= Mission: Coffee Run (Downtown Dubai) =================
// The Bean Gang raided the kiosk. 1 bonk the mini coffee beans for espresso beans · 2 chase down the bean that ran off
// with the condensed milk · 3 boss: Full Fat, who guards the low-fat milk (jump his milk waves, hit him when he is
// dizzy; every stage he gets slimmer until he is low-fat) · 4 make two Spanish lattes together (cutscene) ·
// 5 carry them to the bench by the lake without spilling or letting them go cold · 6 the bench: fountain and charades.
MISSIONS.coffee_run={
 stage(n){S.got.coffee_stage=n;save()},
 enter(){const M=MS;M.phase='';mqHud(false);herCarry(0);
  if(LOC!=='dubai_downtown'||!DTC||!DTC.kiosk){mqCard('Take Moomoo to Downtown Dubai (open the Map)');toast('Open the Map: Downtown Dubai');return}
  M.kiosk=toWorld(DTC.kiosk,0,3.6);M.bench=null;M.count=0;const stage=S.got.coffee_stage||0;mqCard('Coffee Run');
  let waited=0;const go=()=>{if(!MS.on||MS.id!=='coffee_run'||MS.phase)return;if((cine||dlg)&&waited<9){waited+=.4;setTimeout(go,400);return}
   if(stage===0)say('Moomoo',["Bad news. The Bean Gang raided the kiosk. Espresso beans, condensed milk, gone.","And the only low-fat milk left in Downtown is guarded by… him. Full Fat.","Take the big spoon. Bonk first, Spanish latte later."],()=>this.startBeans(),MM.root);
   else if(stage===1)this.startThief();else if(stage===2)this.startBoss();else this.toKiosk()};setTimeout(go,700)},
 // 1 ---- the Bean Gang
 startBeans(){const M=MS;M.phase='beans';M.count=0;M.need=10;cbStart();mqHud('fight');CB.onKO=()=>{M.count=Math.max(0,M.count-3);toast('Bonked! You dropped a few beans.')};
  CB.onDrop=k=>{if(k==='bean'){M.count++;sfx('grab')}};
  const [kx,kz]=M.kiosk,pts=freeNear(kx,kz,10,46,9);if(pts.length<4){const sp=CITY.spawn;pts.push(...freeNear(sp[0],sp[1],6,30,6))}
  {const P=her.position;for(let i=pts.length-1;i>=0;i--)if(Math.hypot(pts[i][0]-P.x,pts[i][1]-P.z)<9&&pts.length>4)pts.splice(i,1)}
  pts.forEach(([x,z],i)=>beanSpawn(x,z,{big:i%4===3}));if(pts[0])mqGoal(pts[0][0],pts[0][1],'Bean Gang',true);
  toast(mobile?'Bonk the Bean Gang! Tap Hit':'Bonk the Bean Gang! Press F to swing')},
 // 2 ---- the one that got away
 startThief(){const M=MS;this.stage(1);M.phase='thief';M.tin=false;cbStart();mqHud('fight');CB.onKO=()=>toast('Shake it off!');
  CB.onDrop=k=>{if(k==='tin'){M.tin=true;sfx('pop')}};const P=her.position,c=freeNear(P.x,P.z,12,26,5),p=c[c.length-1]||[P.x+10,P.z];
  M.thief=beanSpawn(p[0],p[1],{thief:true});mqGoal(p[0],p[1],'Condensed milk',true);toast('That bean has the condensed milk. After it!')},
 // 3 ---- Full Fat
 startBoss(){const M=MS;this.stage(2);M.phase='bossWalk';cbStart();mqHud('fight');
  const [kx,kz]=M.kiosk;let ar=null;const open=(x,z,r)=>{for(let k=0;k<12;k++){const a=k/12*6.283;if(!navOk(x+Math.cos(a)*r,z+Math.sin(a)*r)||!navOk(x+Math.cos(a)*r*.5,z+Math.sin(a)*r*.5))return false}return true};
  for(const R of[9,7,5.5]){for(const [x,z] of freeNear(kx,kz,24,80,0,2)){if(open(x,z,R)){ar=[x,z,R];break}}if(ar)break}
  if(!ar){const sp=CITY.spawn;ar=[sp[0],sp[1],6]}
  M.arena=ar;bossSpawn(ar[0],ar[1],ar[2]);mqGoal(ar[0],ar[1],'Full Fat',true);mqCard('Find Full Fat. He has the low-fat milk');
  CB.onKO=()=>{M.phase='talk';say('Moomoo',["Time out. Breathe.","He jumps, you jump. Hit him when he's seeing stars."],()=>{bossReset();M.phase='boss'},MM.root)};
  CB.onBoss=()=>{M.phase='talk';mqNoGoal();say('Full Fat',["…okay. OKAY. I've been meaning to cut down anyway.","Look at me. Low fat. I feel… light.","Take me with you. I've always wanted to be in a Spanish latte."],()=>{chime('quest');cbStop();buddySpawn();this.stage(3);this.toKiosk()},CB.boss&&CB.boss.g)}},
 toKiosk(){const M=MS;M.phase='brew';mqHud(false);if((S.got.coffee_stage||0)>=3&&!CB.buddy)buddySpawn();mqGoal(M.kiosk[0],M.kiosk[1],'Coffee kiosk');mqCard((S.got.coffee_stage||0)>=4?'Get two fresh lattes from the kiosk':'Bring everything to the coffee kiosk')},
 tick(dt,t){const M=MS,P=her.position;
  if(M.phase==='beans'){let near=null,nd=1e9;for(const b of CB.beans){const d=Math.hypot(b.x-P.x,b.z-P.z);if(d<nd){nd=d;near=b}}
   if(!near)for(const d of CB.drops){const dd=Math.hypot(d.x-P.x,d.z-P.z);if(dd<nd){nd=dd;near=d}}
   if(near&&markers[0])markers[0].position.set(near.x,0,near.z);
   if(!CB.beans.length&&!CB.drops.length&&M.count<M.need){for(const [x,z] of freeNear(P.x,P.z,9,22,4))beanSpawn(x,z,{})}
   mqCard(`Bonk the Bean Gang · espresso beans ${M.count}/${M.need}`);
   if(M.count>=M.need){M.phase='talk';for(const b of CB.beans.slice())beanDie(b,true);chime('step');
    say('Moomoo',["That's the espresso sorted.","Wait. That one's running off with the condensed milk! No condensed milk, no Spanish latte!"],()=>this.startThief(),MM.root)}}
  else if(M.phase==='thief'){const b=M.thief;if(b&&!b.dead){if(markers[0])markers[0].position.set(b.x,0,b.z)}
   else{const d=CB.drops[0];if(d&&markers[0])markers[0].position.set(d.x,0,d.z)}
   mqCard(b&&!b.dead?'Catch the bean with the condensed milk!':'Grab the condensed milk');
   if(M.tin){M.phase='talk';chime('step');say('Moomoo',["Got it! Espresso, condensed milk… now the low-fat milk.","Which means him. Stay light on your feet."],()=>this.startBoss(),MM.root)}}
  else if(M.phase==='bossWalk'){const a=M.arena;if(Math.hypot(P.x-a[0],P.z-a[1])<a[2]+5&&!driving){M.phase='talk';
    say('Full Fat',["WHO DARES approach the dairy aisle?","You want low-fat? You'll have to get through ALL of me."],()=>{mqHud('boss');bossGo();M.phase='boss';toast('Jump over his milk waves!')},CB.boss&&CB.boss.g)}}
  else if(M.phase==='boss'){const B=CB.boss;if(B){if(markers[0])markers[0].position.set(B.x,0,B.z);$('mhb').style.width=Math.max(0,B.hp/B.hp0*100)+'%';$('mbn').textContent=({full:'Full Fat',semi:'Half Fat',light:'A Bit Fat',low:'Low Fat'})[B.g.userData.kind]||'Full Fat';
    mqCard(B.st==='dizzy'?"He's dizzy! Hit him!":'Jump his milk waves. Hit him when he is dizzy')}}
  else if(M.phase==='brew'){if(Math.hypot(P.x-M.kiosk[0],P.z-M.kiosk[1])<2.2&&!driving){M.phase='talk';mqNoGoal();
    const ready=()=>{herCarry(2);M.heat=100;M.coffee=100;this.stage(4);if(!M.bench)M.bench=this.pickBench();
     say('Moomoo',['Two Spanish lattes. Our bench by the lake, before they go cold.',"Running sloshes. Sudden stops, sharp turns, jumps and beans spill. Smooth, Juju. I'll keep the Bean Gang off you."],()=>this.startDeliver(),MM.root)};
    if((S.got.coffee_stage||0)>=4||typeof sceneBrew!=='function')say('Barista',['Two Spanish lattes, extra hot. Careful, they are full to the lid.'],ready);
    else{if(CB.buddy)CB.buddy.g.visible=false;try{sceneBrew(()=>{if(CB.buddy)CB.buddy.g.visible=true;ready()})}catch(e){dbgNote('brew scene',e);if(SC.on)scEnd();ready()}}}}
  else if(M.phase==='deliver')this.deliverTick(dt,t)},
 pickBench(){const [kx,kz]=MS.kiosk,sh=(DTC.shore||[]),c=[];
  sh.forEach((p,i)=>{if(i%9>=2&&i%9<=6)return;const sx=p.x-p.nx*2,sz=p.z-p.nz*2,d=Math.hypot(sx-kx,sz-kz);if(d>60&&d<210&&navOk(sx,sz)&&okSpot(p.x-p.nx*3.6,p.z-p.nz*3.6,.9)&&navOk(p.x-p.nx*5,p.z-p.nz*5))c.push({sx,sz,p,d})});
  c.sort((a,b)=>Math.abs(a.d-130)-Math.abs(b.d-130));
  for(const o of c.slice(0,8)){const path=navPath(kx,kz,o.sx,o.sz,30);if(path){const L=pathLen(path);if(L>70&&L<300)return{x:o.sx,z:o.sz,face:Math.atan2(o.p.nx,o.p.nz),L,path}}}
  const sp=CITY.spawn,far=freeNear(sp[0],sp[1],30,80,1)[0]||[sp[0]+30,sp[1]];return{x:far[0],z:far[1],face:0,L:Math.hypot(far[0]-kx,far[1]-kz)+20,path:[[kx,kz],far]}},
 // 5 ---- the delivery
 startDeliver(){const M=MS,b=M.bench;M.phase='deliver';M.slosh=0;M.budget=b.L/3.5+16;M.prevV=null;M.prevP=her.position.clone();M.wasGround=true;M.bumpCD=0;M.quipCD=0;M.spills=0;
  if(!M.benchObj||!M.benchObj.parent){const bm=benchMesh();bm.position.set(b.x-Math.sin(b.face)*1.6,groundAt(b.x,b.z),b.z-Math.cos(b.face)*1.6);bm.rotation.y=b.face;mqAdd(bm);M.benchObj=bm}
  cbStart({armed:false});CB.onKO=null;CB.onDrop=()=>{};for(const f of[.3,.5,.68,.82]){const [x,z]=pathAt(b.path,f),s=freeNear(x,z,2,9,1,.6)[0];if(s)beanSpawn(s[0],s[1],{agro:11})}
  mqGoal(b.x,b.z,'Our bench');mqHud('deliver');toast('Go! Keep them hot.')},
 deliverTick(dt,t){const M=MS,P=her.position,src=driving?car.position:P;
  const v=new THREE.Vector3((src.x-M.prevP.x)/dt,0,(src.z-M.prevP.z)/dt);M.prevP.copy(src);
  const sp=v.length();let acc=0;if(M.prevV){acc=v.clone().sub(M.prevV).length()/dt}M.prevV=v;M.accS=(M.accS||0)+(acc-(M.accS||0))*Math.min(1,dt*10);
  let add=0;
  if(driving)add+=Math.max(0,M.accS-8)*.03+(sp>16?(sp-16)*.03:0);
  else{add+=Math.max(0,M.accS-6)*.03;add+=sp>3.2?.3:0;
   if(ps.ground&&!M.wasGround){M.slosh+=.42;toast('Careful!')}M.wasGround=ps.ground;
   M.bumpCD-=dt;if(M.bumpCD<=0)for(const g of PPL.peds){if(g.visible&&Math.hypot(g.position.x-P.x,g.position.z-P.z)<.85){M.slosh+=.38;M.bumpCD=1.2;toast('Sorry! Excuse me!');break}}}
  M.slosh=Math.max(0,M.slosh+add*dt-dt*(driving?.3:sp<1.8?.6:sp<3.2?.35:.05));
  M.heat-=dt*100/M.budget;
  if(M.slosh>=1){M.coffee-=17;M.slosh=.45;M.spills++;sfx('spill');const c=MS.cups[(Math.random()*MS.cups.length)|0];if(c)splash(c.position);
   if(M.quipCD<=0){toast(['Spilled some!','Noooo, the foam!','That one is going on your shoes.','Smoooth, Juju. Smooth.'][M.spills%4]);M.quipCD=2}}
  M.quipCD-=dt;if(M.slosh>.75&&M.quipCD<=0){toast('Easy… it’s about to spill');M.quipCD=3}
  const d=Math.hypot(P.x-M.bench.x,P.z-M.bench.z);
  mqHudSet(M.heat,M.coffee,M.slosh);mqCard(driving?`Coffee in the car… park and walk them to the bench · ${Math.round(d)} m`:`Bring the lattes to your bench · ${Math.round(d)} m`);
  if(M.heat<=0||M.coffee<35){M.phase='talk';mqHud(false);herCarry(0);cbStop(true);
   say('Moomoo',[M.heat<=0?'Iced Spanish latte. Not what we ordered.':"There's more latte on the floor than in the cups.",'Back to the kiosk. I believe in you.'],()=>this.toKiosk(),MM.root);return}
  if(d<2.4&&!driving)this.finish()},
 // 6 ---- the bench
 finish(){const M=MS;M.phase='done';mqHud(false);cbStop(true);mqNoGoal();
  const stars=1+(M.heat>35?1:0)+(M.coffee>=80?1:0),old=S.got.coffee_stars||0;if(stars>old){S.coins+=(stars-old)*5;S.got.coffee_stars=stars}S.got.coffee_stage=0;save();
  const end=()=>{MS.linger=20;mqWin()};
  if(typeof sceneBench==='function'){try{sceneBench(stars,end)}catch(e){dbgNote('bench scene',e);if(SC.on)scEnd();end()}}
  else say('Moomoo',[`${'★'.repeat(stars)}${'☆'.repeat(3-stars)}  Still my favourite delivery.`],()=>{if(DTF&&!DTF.show)startShow(true,800);end()},MM.root)}};
// run everything new once per frame (after the animation update, before the frame is drawn)
{const _pf=placesFrame;placesFrame=function(dt){_pf(dt);const t=performance.now()/1000;
  try{mmTick(dt)}catch(e){dbgNote('moomoo',e)}
  try{scTick(dt)}catch(e){dbgNote('scene',e)}
  try{if(MS.on&&MISSIONS[MS.id]&&MISSIONS[MS.id].tick&&!dlg&&!SC.on)MISSIONS[MS.id].tick(dt,t)}catch(e){dbgNote('mission',e)}
  try{cbTick(dt,t)}catch(e){dbgNote('combat',e)}
  try{poseTick(dt,t);splashTick(dt)}catch(e){dbgNote('poses',e)}
  try{lookTick()}catch(e){dbgNote('look',e)}}}
// Menu → Missions: start (or replay) a mission straight away; Menu → Look
function mqStartNow(qid,loc,stageKey){closePanel();const q=GD.quests.find(q=>q.id===qid);if(!q)return;if(dlg)closeDlg();S.done=S.done.filter(d=>d!==qid);S.active=qid;S.step=0;S.count=0;S.got[stageKey||'coffee_stage']=0;save();toast('Mission: '+q.title);
 if(LOC!==loc)travel(loc);else{refreshQuestCard();spawnQuestThings()}}
function mqMenuAdd(){if(!GD||!$('panel').classList.contains('on')||$('ptitle').textContent!=='Menu'||$('mqmenu'))return;const box=$('pbody'),wrap=document.createElement('div');wrap.id='mqmenu';
 const done=S.done.includes('q_coffee_run3d'),st=S.got.coffee_stars||0;head(wrap,'Missions');
 btn(wrap,'Happy Anniversary','Our places, Tiger, a boss and fireworks · about 25 min',true,()=>{closePanel();annivStart()});
 btn(wrap,'Coffee Run'+(st?' '+'★'.repeat(st)+'☆'.repeat(3-st):''),done?'Play it again · Downtown Dubai':(S.got.coffee_stage?'Start over · Downtown Dubai':'Play now · Downtown Dubai'),true,()=>mqStartNow('q_coffee_run3d','dubai_downtown'));
 {const d2=S.done.includes('q_baba_spree3d');btn(wrap,"Baba's Card",d2?'Play it again · Yas Mall':(S.got.spree_stage?'Start over · Yas Mall':'Play now · Yas Mall'),true,()=>mqStartNow('q_baba_spree3d',MALL,'spree_stage'))}
 for(const m of MQ_MENU){const dn=S.done.includes(m.qid);btn(wrap,m.title,(dn?'Play it again':(S.got[m.stageKey]?'Start over':'Play now'))+' · '+m.place,true,()=>mqStartNow(m.qid,m.loc,m.stageKey))}
 if(MS.on)btn(wrap,'Leave this mission','You can pick it up again later',true,()=>{closePanel();const back=LOC===MALL,mi=MQ_MENU.find(m=>m.inside&&m.inside===LOC);S.active=null;S.step=0;save();mqStop();refreshQuestCard();spawnQuestThings();if(back)travel('abudhabi_yasmall');else if(mi)travel(mi.exit)});
 head(wrap,'Look');btn(wrap,LOOK.on?'Look: Cartoon':'Look: Realistic',LOOK.on?'Tap for the realistic look':'Tap for the cartoon look',true,()=>{lookSet(!LOOK.on);openMenu()});box.prepend(wrap)}
{const _om=openMenu;openMenu=function(){_om();mqMenuAdd()}}
$('menubtn').addEventListener('click',()=>setTimeout(mqMenuAdd,0));
