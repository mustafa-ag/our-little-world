// ---------- v18 combat: the big spoon, the Bean Gang, the milk waves of Full Fat ----------
const CB={on:false,armed:true,root:null,atk:-1,cool:0,hitDone:true,beans:[],drops:[],lives:5,inv:0,kb:null,boss:null,rings:[],shots:[],
 mmAtk:-1,mmCool:0,mmHitDone:true,spoon:null,pin:null,shake:0,buddy:null,onKO:null,onDrop:null,onBoss:null,tip:0,tips:{}};
function cbInit(){if(CB.root)return;CB.root=new THREE.Group();scene.add(CB.root);
 const sp=new THREE.Group(),h=tMesh(new THREE.CylinderGeometry(.022,.028,.62,8),0xc9975b);h.position.y=.31;sp.add(h);const bw=tMesh(new THREE.SphereGeometry(.11,12,8),0xd6a468);bw.scale.set(1,1.25,.45);bw.position.y=.7;sp.add(bw);sp.visible=false;scene.add(sp);CB.spoon=sp;
 {const hb=new THREE.Group(),st=tMesh(new THREE.TorusGeometry(.16,.018,6,14,Math.PI),0x8a5a33);st.position.y=.3;hb.add(st);const bd=tMesh(new THREE.BoxGeometry(.36,.26,.14),0xff4f93);bd.position.y=.5;hb.add(bd);const cl=new THREE.Mesh(new THREE.BoxGeometry(.1,.06,.15),toonMat(0xffc23f));cl.position.y=.6;hb.add(cl);hb.visible=false;scene.add(hb);CB.hbag=hb}
 const pn=new THREE.Group(),r=tMesh(new THREE.CylinderGeometry(.05,.05,.42,12),0xe2c08f);r.position.y=.4;pn.add(r);const hd=tMesh(new THREE.CylinderGeometry(.018,.018,.8,8),0x8a5a33);hd.position.y=.4;pn.add(hd);pn.visible=false;scene.add(pn);CB.pin=pn;
 const b=document.createElement('button');b.id='atk';b.textContent='Hit';b.style.display='none';document.querySelector('.btns').prepend(b);b.addEventListener('pointerdown',e=>{e.stopPropagation();cbAttack()});
 addEventListener('keydown',e=>{if(e.repeat)return;if(e.code==='KeyF'||e.code==='KeyJ')cbAttack()});$('keys').textContent+=' · F swing'}
function cbLives(){const e=$('mlives');if(e)e.textContent='♥'.repeat(Math.max(0,CB.lives))+'♡'.repeat(Math.max(0,5-CB.lives))}
function cbStart(o){cbInit();CB.on=true;CB.armed=!o||o.armed!==false;CB.lives=5;CB.inv=0;CB.kb=null;$('atk').style.display=CB.armed?'block':'none';cbLives()}
function cbStop(keepBuddy){if(!CB.root)return;for(const c of CB.root.children.slice())if(!(keepBuddy&&CB.buddy&&c===CB.buddy.g))CB.root.remove(c);
 CB.beans=[];CB.drops=[];CB.rings=[];CB.shots=[];CB.boss=null;if(!keepBuddy)CB.buddy=null;CB.on=false;CB.atk=CB.mmAtk=-1;CB.kb=null;CB.inv=0;CB.spoon.visible=CB.pin.visible=CB.hbag.visible=false;if(CB.wand)CB.wand.visible=false;CB.onHurt=null;CB.onKill=null;CB.extraHit=null;CB.tool=null;$('atk').style.display='none';if(MM.goal&&MM.goal.cb)MM.goal=null;if(her&&!driving)her.visible=true}
function cbTip(k,text,cd=5){const now=performance.now()/1000;if((CB.tips[k]||0)>now)return;CB.tips[k]=now+cd;toast(text)}
// ---- her swing
const SWING_A={RA:[-.25,.85,-.2],RF:[-.1,.8,.5]},SWING_B={RA:[-.1,-.15,1],RF:[.12,-.35,1]};
function swingPose(B,face,u){const w=u<.6?1:Math.max(0,1-(u-.6)/.4);poseApply(B,face,u<.3?SWING_A:poseMix(SWING_A,SWING_B,Math.min(1,(u-.3)/.22)),u<.3?Math.min(1,u/.12):w)}
function cbAttack(){if(!CB.on||!CB.armed||dlg||SC.lock||driving||CB.cool>0||document.body.classList.contains('panel'))return;
 if(MS.cups.length){cbTip('hands',"Hands full! Moomoo's got your back.",4);return}
 const P=her.position;let best=null,bd=3.4;for(const b of CB.beans)if(b.st!=='fly'){const d=Math.hypot(b.x-P.x,b.z-P.z);if(d<bd){bd=d;best=b}}
 const B=CB.boss;if(B&&!B.gone){const d=Math.hypot(B.x-P.x,B.z-P.z)-B.rad;if(d<bd){bd=d;best=B}}
 if(best)ps.face=Math.atan2(best.x-P.x,best.z-P.z);CB.atk=0;CB.cool=.42;CB.hitDone=false;sfx('swing')}
function cbHit(px,pz,face,reach,who){let any=false;const fx=Math.sin(face),fz=Math.cos(face);
 for(const b of CB.beans.slice()){if(b.st==='fly')continue;const dx=b.x-px,dz=b.z-pz,d=Math.hypot(dx,dz)||.01;if(d<reach&&(d<.9||(dx*fx+dz*fz)/d>.15)){beanHit(b,dx/d,dz/d);any=true}}
 const B=CB.boss;if(B&&!B.gone){const dx=B.x-px,dz=B.z-pz,d=Math.hypot(dx,dz)||.01;if(d<reach+B.rad&&(dx*fx+dz*fz)/d>.1){(B.hitFn||bossHit)(who);any=true}}
 if(CB.extraHit&&CB.extraHit(px,pz,face,reach,who))any=true;
 return any}
function toolAt(tool,B,side,face,up){handPos(B,side,_hv);const fa=B[side+'ForeArm'];if(!fa)return;fa.getWorldPosition(_cp.c);const d=_cp.d.copy(_hv).sub(_cp.c).normalize();
 d.multiplyScalar(1-up).add(_cp.a.set(Math.sin(face)*.45,1,Math.cos(face)*.45).multiplyScalar(up)).normalize();tool.position.copy(_hv);tool.quaternion.setFromUnitVectors(_cp.b.set(0,1,0),d)}
// poses and tools, every frame (called from poseTick)
function cbPose(dt,t,vis){if(!CB.root)return;
 if(CB.atk>=0&&vis&&HB.Hips){const u=CB.atk/.4;swingPose(HB,ps.face,u)}
 const show=CB.on&&CB.armed&&vis&&!MS.cups.length&&!SC.on&&HB.Hips,tool=CB.tool||CB.spoon;CB.spoon.visible=CB.hbag.visible=false;if(CB.wand)CB.wand.visible=false;tool.visible=!!show;if(show)toolAt(tool,HB,'Right',ps.face,CB.atk>=0?Math.max(0,1-CB.atk/.14)*.6:(tool===CB.hbag?.1:.8));
 const ms=CB.on&&MM.ready&&MM.root.visible&&!SC.on&&!MM.carry&&!MM.carry2;CB.pin.visible=!!ms;
 if(ms){if(CB.mmAtk>=0)swingPose(MM.bones,MM.face,CB.mmAtk/.4);toolAt(CB.pin,MM.bones,'Right',MM.face,CB.mmAtk>=0?.1:.75)}}
// ---- the Bean Gang
function cloudMesh(){const g=new THREE.Group(),k=new THREE.Group();k.position.y=1.05;g.add(k);const c=0x8b93a7;
 for(const [x,y,z,r] of[[0,0,0,.34],[-.3,-.04,0,.25],[.3,-.04,0,.25],[.05,.2,0,.26]]){const s=tMesh(new THREE.SphereGeometry(r,12,10),c);s.position.set(x,y,z);k.add(s)}
 const dark=new THREE.MeshBasicMaterial({color:0x1c1410}),white=new THREE.MeshBasicMaterial({color:0xffffff});
 for(const sx of[-1,1]){const e=new THREE.Mesh(new THREE.SphereGeometry(.07,10,8),white);e.position.set(sx*.13,.03,.3);k.add(e);const p=new THREE.Mesh(new THREE.SphereGeometry(.035,8,6),dark);p.position.set(sx*.13,.02,.36);k.add(p);
  const b=new THREE.Mesh(new THREE.BoxGeometry(.13,.03,.03),dark);b.position.set(sx*.14,.13,.33);b.rotation.z=sx*.5;k.add(b)}
 const m=new THREE.Mesh(new THREE.BoxGeometry(.14,.03,.03),dark);m.position.set(0,-.12,.33);k.add(m);return g}
function beanMesh(o){if(o.cloud)return cloudMesh();const g=new THREE.Group(),body=tMesh(new THREE.SphereGeometry(.22,14,10),o.thief?0x8a4a1c:0x6b3d1e);body.scale.set(1,1.3,.85);body.position.y=.36;g.add(body);
 const dark=new THREE.MeshBasicMaterial({color:0x24120a}),white=new THREE.MeshBasicMaterial({color:0xffffff});
 const cr=new THREE.Mesh(new THREE.BoxGeometry(.028,.4,.03),dark);cr.position.set(0,.36,.178);g.add(cr);
 for(const sx of[-1,1]){const e=new THREE.Mesh(new THREE.SphereGeometry(.055,10,8),white);e.position.set(sx*.09,.44,.15);g.add(e);const p=new THREE.Mesh(new THREE.SphereGeometry(.028,8,6),dark);p.position.set(sx*.085,.435,.195);g.add(p);
  if(!o.thief){const b=new THREE.Mesh(new THREE.BoxGeometry(.1,.024,.02),dark);b.position.set(sx*.09,.51,.17);b.rotation.z=sx*.5;g.add(b)}
  const f=tMesh(new THREE.SphereGeometry(.07,8,6),0x3a2010);f.scale.set(1,.55,1.3);f.position.set(sx*.1,.04,.03);g.add(f)}
 if(o.thief){const tin=ingredient('tin');tin.children[tin.children.length-1].visible=false;tin.scale.setScalar(1.25);tin.position.y=.62;g.add(tin);
  const m=new THREE.Mesh(new THREE.BoxGeometry(.34,.07,.2),dark);m.position.set(0,.45,.1);g.add(m)}// a bandit mask
 return g}
function beanSpawn(x,z,o={}){const s=o.big?1.7:o.thief?1.25:1,b={g:beanMesh(o),x,z,y:0,hx:x,hz:z,wx:x,wz:z,wt:0,hp:o.big?2:1,big:!!o.big,thief:!!o.thief,cloud:!!o.cloud,agro:o.agro||10,s,st:'live',ph:Math.random()*2,face:Math.random()*6.28,cd:0,stun:0,dir:Math.random()*6.28,st2:0,age:0,vx:0,vz:0,vy:0,life:0,dead:false};
 b.g.scale.setScalar(s);b.g.position.set(x,groundAt(x,z),z);CB.root.add(b.g);CB.beans.push(b);return b}
function beanHit(b,dx,dz){b.hp--;sfx('bonk');CB.shake=Math.max(CB.shake,.12);_hv.set(b.x,groundAt(b.x,b.z)+.4,b.z);splash(_hv,6,b.cloud?0xbfd4ff:0xc9975b,.8);
 if(b.hp<=0){b.st='fly';b.vx=dx*7;b.vz=dz*7;b.vy=6.5;b.life=.7;b.y=.3}else{b.stun=.7;const nx=b.x+dx*1.2,nz=b.z+dz*1.2;if(navOk(nx,nz)){b.x=nx;b.z=nz}}}
function beanDie(b,quiet){if(b.dead)return;b.dead=true;CB.root.remove(b.g);CB.beans=CB.beans.filter(x=>x!==b);_hv.set(b.x,groundAt(b.x,b.z)+Math.max(.2,b.y),b.z);splash(_hv,10,b.cloud?0xbfd4ff:0x6b3d1e);if(quiet)return;if(CB.onKill)CB.onKill(b);if(b.cloud)return;
 let x=b.x,z=b.z;if(!navOk(x,z)){x=b.hx;z=b.hz}
 if(b.thief)dropSpawn(x,z,'tin');else for(let i=0;i<(b.big?3:1);i++)dropSpawn(x,z,'bean')}
function dropSpawn(x,z,kind){const a=Math.random()*6.283,d={g:ingredient(kind),x,z,y:.4,vx:Math.cos(a)*1.6,vz:Math.sin(a)*1.6,vy:4,kind,t:0};d.g.position.set(x,groundAt(x,z)+.4,z);CB.root.add(d.g);CB.drops.push(d)}
function cbHurt(sx,sz,pow=7){if(CB.inv>0||driving||SC.lock)return false;const P=her.position;let dx=P.x-sx,dz=P.z-sz;const d=Math.hypot(dx,dz)||1;dx/=d;dz/=d;
 CB.kb={x:dx*pow,z:dz*pow,t:.22};CB.inv=1.3;CB.shake=.25;sfx('ouch');
 if(CB.onHurt){CB.onHurt();return true}
 if(MS.phase==='deliver'){MS.slosh=(MS.slosh||0)+.55;return true}
 ps.vy=4.2;ps.ground=false;CB.lives--;cbLives();if(CB.lives<=0){CB.lives=5;cbLives();CB.onKO&&CB.onKO()}return true}
function beanTick(b,dt,t,P){const g=b.g,gy=groundAt(b.x,b.z);
 if(b.st==='fly'){b.vy-=20*dt;b.x+=b.vx*dt;b.z+=b.vz*dt;b.y+=b.vy*dt;g.rotation.x+=dt*14;b.life-=dt;g.position.set(b.x,gy+b.y,b.z);if(b.life<=0||b.y<0)beanDie(b);return}
 const dh=Math.hypot(P.x-b.x,P.z-b.z),hy=P.y-gy;let tx=b.x,tz=b.z,spd=0;
 if(b.thief){b.age+=dt;b.st2-=dt;if(b.st2<=0){b.st2=.2;let bs=-1e9,ba=b.dir;const ax=b.x-P.x,az=b.z-P.z,al=Math.hypot(ax,az)||1,m=MM.ready&&MM.root.visible?MM.root.position:null,K=MS.kiosk||[b.hx,b.hz];
   for(let k=0;k<16;k++){const a=k/16*6.283,cx=Math.sin(a),cz=Math.cos(a);if(!navOk(b.x+cx*1.5,b.z+cz*1.5)||!navOk(b.x+cx*3.2,b.z+cz*3.2))continue;
    let sc=(cx*ax+cz*az)/al*(dh<14?1.4:.2)+Math.cos(a-b.dir)*.5+Math.random()*.15;
    if(m){const mx=b.x-m.x,mz=b.z-m.z,ml=Math.hypot(mx,mz)||1;if(ml<7)sc+=(cx*mx+cz*mz)/ml*.8}
    sc-=Math.max(0,Math.hypot(b.x+cx*6-K[0],b.z+cz*6-K[1])-45)*.15;if(sc>bs){bs=sc;ba=a}}
   b.dir=ba;if(dh<5)cbTip('thief',['Hehehe!','Too slow!','My milk now!'][(Math.random()*3)|0],6)}
  spd=dh>18?1.4:b.age>16?3.7:4.6;tx=b.x+Math.sin(b.dir)*3;tz=b.z+Math.cos(b.dir)*3}
 else if(!driving&&!SC.on&&dh<b.agro&&Math.hypot(b.x-b.hx,b.z-b.hz)<32){tx=P.x;tz=P.z;spd=b.big?2.1:2.7}
 else{b.wt-=dt;if(b.wt<=0){b.wt=1.5+Math.random()*2.5;const a=Math.random()*6.283,r=Math.random()*4;b.wx=b.hx+Math.cos(a)*r;b.wz=b.hz+Math.sin(a)*r}tx=b.wx;tz=b.wz;spd=1}
 if(b.stun>0){b.stun-=dt;spd=0}b.cd-=dt;
 const ddx=tx-b.x,ddz=tz-b.z,dd=Math.hypot(ddx,ddz);
 if(dd>.5&&spd>0){const nx=b.x+ddx/dd*spd*dt,nz=b.z+ddz/dd*spd*dt;if(navOk(nx,nz)){b.x=nx;b.z=nz}else{b.wt=0;b.st2=0}b.face=angLerp(b.face,Math.atan2(ddx,ddz),Math.min(1,dt*8))}
 b.ph+=dt*(spd>1.5?3.4:2.2);const hop=Math.abs(Math.sin(b.ph*Math.PI));b.y=hop*(spd>0?.3:.04)*b.s;
 g.position.set(b.x,gy+b.y,b.z);g.rotation.set(b.stun>0?Math.sin(t*30)*.2:0,b.face,0);g.scale.set(b.s*(1.1-.12*hop),b.s*(.86+.2*hop),b.s*(1.1-.12*hop));
 // stomp, car, bite
 if(!driving&&!ps.ground&&ps.vy<-1&&dh<.5+.25*b.s&&hy>.12&&hy<1.3){b.hp=1;beanHit(b,Math.sin(ps.face),Math.cos(ps.face));b.vy=2;b.vx*=.3;b.vz*=.3;b.life=.25;ps.vy=6.6;if(MS.phase==='deliver')MS.wasGround=true;return}
 if(driving&&Math.hypot(car.position.x-b.x,car.position.z-b.z)<1.9&&Math.abs(cs.v)>4){b.hp=1;beanHit(b,Math.sin(cs.h),Math.cos(cs.h));return}
 if(!driving&&!b.thief&&dh<.72&&b.cd<=0&&hy<.5&&b.stun<=0){if(cbHurt(b.x,b.z,6)){b.cd=1.6;b.stun=.6}}}
// ---- Full Fat
function bossSpawn(x,z,R){const g=milkCarton('full'),B={g,x,z,ax:x,az:z,AR:R,y:0,vy:0,vx:0,vz:0,hp:9,hp0:9,stage:0,st:'idle',t:0,hops:3,air:false,face:0,gone:false,S:4.2,sxz:1.55,sx0:1.55,S0:4.2,rad:1.2,tx:x,tz:z,mmHit:false};
 CB.root.add(g);B.stars=new THREE.Group();for(let i=0;i<3;i++){const s=new THREE.Mesh(new THREE.OctahedronGeometry(.16,0),new THREE.MeshBasicMaterial({color:0xffd23f}));s.position.set(Math.cos(i*2.094)*.9,0,Math.sin(i*2.094)*.9);B.stars.add(s)}B.stars.visible=false;CB.root.add(B.stars);
 B.mark=new THREE.Mesh(new THREE.RingGeometry(.9,1.25,40).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0xff3b3b,transparent:true,opacity:.75,depthWrite:false}));B.mark.visible=false;CB.root.add(B.mark);
 CB.boss=B;bossPlace(B,0,1);return B}
function bossPlace(B,t,sq){const gy=groundAt(B.x,B.z);B.rad=.14*B.S*B.sxz+.3;B.g.position.set(B.x,gy+B.y,B.z);B.g.rotation.y=B.face;const k=1+(1-sq)*.5;B.g.scale.set(B.S*B.sxz*k,B.S*sq,B.S*B.sxz*k)}
function bossGo(){const B=CB.boss;if(!B)return;B.st='hop';B.t=0;B.hops=3;B.air=false}
function bossReset(){const B=CB.boss;if(!B)return;B.hp=B.hp0-B.stage*3;B.x=B.ax;B.z=B.az;B.y=0;B.air=false;B.st='hop';B.t=0;B.hops=3;B.stars.visible=false;B.mark.visible=false;B.g.rotation.set(0,0,0);B.fired=false;for(const r of CB.rings)CB.root.remove(r.g);for(const s of CB.shots)CB.root.remove(s.g);CB.rings=[];CB.shots=[];
 const P=her.position,a=Math.atan2(P.x-B.ax,P.z-B.az),x=B.ax+Math.sin(a)*(B.AR+2),z=B.az+Math.cos(a)*(B.AR+2);if(navOk(x,z)){P.x=x;P.z=z}cbLives()}
function ringSpawn(x,z,max,spd,big){const g=new THREE.Mesh(new THREE.TorusGeometry(1,big?.09:.06,8,56).rotateX(Math.PI/2),new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.95}));g.position.set(x,groundAt(x,z)+.14,z);CB.root.add(g);CB.rings.push({g,x,z,r:1.2,max,spd,big,hit:false})}
function bossHit(who){const B=CB.boss;if(!B||B.gone||B.st==='lose'||B.st==='pop')return;
 if(B.st!=='dizzy'){if(who!=='mm'){sfx('boing');const P=her.position,d=Math.hypot(P.x-B.x,P.z-B.z)||1;CB.kb={x:(P.x-B.x)/d*5,z:(P.z-B.z)/d*5,t:.15};cbTip('thick',"He's too thick! Wait till he's dizzy.",4)}return}
 if(who==='mm'){if(B.mmHit)return;B.mmHit=true}
 B.hp--;sfx('bonk');CB.shake=.22;B.pulse=.25;_hv.set(B.x,groundAt(B.x,B.z)+1.4,B.z);splash(_hv,14,0xffffff,1.6);
 if(B.hp<=0){B.st='lose';B.t=0;B.stars.visible=false;sfx('pop')}
 else if(B.hp===6||B.hp===3){B.stage++;B.st='pop';B.t=0;B.sx0=B.sxz;B.stars.visible=false;milkSkin(B.g,B.stage===1?'semi':'light');sfx('pop');toast(B.stage===1?'He is slimming down!':'Nearly low-fat!');
  const P=her.position,d=Math.hypot(P.x-B.x,P.z-B.z)||1;CB.kb={x:(P.x-B.x)/d*9,z:(P.z-B.z)/d*9,t:.25}}}
function bossTick(B,dt,t,P){let sq=1;B.t+=dt;const toP=Math.atan2(P.x-B.x,P.z-B.z),G=24,gyP=groundAt(P.x,P.z);
 const land=(ringMax,ringSpd,big)=>{B.y=0;B.air=false;B.t=0;ringSpawn(B.x,B.z,ringMax,ringSpd,big);CB.shake=big?.45:.18;sfx('thud');if(Math.hypot(P.x-B.x,P.z-B.z)<B.rad+.5&&P.y-gyP<1)cbHurt(B.x,B.z,9)};
 const clampA=(x,z)=>{const dx=x-B.ax,dz=z-B.az,d=Math.hypot(dx,dz),m=Math.max(1,B.AR-1.5);return d>m?[B.ax+dx/d*m,B.az+dz/d*m]:[x,z]};
 if(B.st==='idle'){B.face=angLerp(B.face,toP,dt*2);sq=1+Math.sin(t*2)*.03}
 else if(B.st==='hop'){if(B.air){B.vy-=G*dt;B.y+=B.vy*dt;B.x+=B.vx*dt;B.z+=B.vz*dt;sq=1.1;if(B.y<=0&&B.vy<0){land(3.6,4.6,false);if(--B.hops<=0){B.st=B.stage>=1?'squirt':'wind';B.t=0}}}
  else{sq=1-.2*Math.min(1,B.t/.4);B.face=angLerp(B.face,toP,dt*5);if(B.t>(B.stage>=2?.34:.46)){const d=Math.hypot(P.x-B.x,P.z-B.z)||1,L=Math.min(3.4,Math.max(0,d-B.rad-.3)),T=.6;
    let [lx,lz]=clampA(B.x+(P.x-B.x)/d*L,B.z+(P.z-B.z)/d*L);if(!navOk(lx,lz)){lx=B.x;lz=B.z}B.vx=(lx-B.x)/T;B.vz=(lz-B.z)/T;B.vy=G*T/2;B.air=true}}}
 else if(B.st==='squirt'){B.face=angLerp(B.face,toP,dt*6);sq=1+.12*Math.min(1,B.t/.7);B.g.rotation.x=-.22*Math.min(1,B.t/.7);
  if(B.t>.75&&!B.fired){B.fired=true;sfx('squirt');const n=B.stage>=2?7:5;for(let i=0;i<n;i++){const a=B.face+(i-(n-1)/2)*.24,g=new THREE.Mesh(new THREE.SphereGeometry(.24,10,8),new THREE.MeshBasicMaterial({color:0xffffff}));CB.root.add(g);CB.shots.push({g,x:B.x+Math.sin(a)*B.rad,z:B.z+Math.cos(a)*B.rad,vx:Math.sin(a)*7.5,vz:Math.cos(a)*7.5,life:1.7})}}
  if(B.t>1.3){B.fired=false;B.g.rotation.x=0;B.st='wind';B.t=0}}
 else if(B.st==='wind'){const k=Math.min(1,B.t/1.1);sq=1-.34*k;B.face=angLerp(B.face,toP,dt*6);if(B.t<.75){[B.tx,B.tz]=clampA(P.x,P.z);if(!navOk(B.tx,B.tz)){B.tx=B.x;B.tz=B.z}}
  B.mark.visible=true;B.mark.position.set(B.tx,groundAt(B.tx,B.tz)+.08,B.tz);B.mark.scale.setScalar(B.rad*(1.15+Math.sin(t*14)*.08));
  if(B.t>=1.1){const T=1;B.vx=(B.tx-B.x)/T;B.vz=(B.tz-B.z)/T;B.vy=G*T/2;B.air=true;B.st='leap';B.t=0;cbTip('leap','Move! Then jump the wave!',9)}}
 else if(B.st==='leap'){B.vy-=G*dt;B.y+=B.vy*dt;B.x+=B.vx*dt;B.z+=B.vz*dt;sq=1.15;B.g.rotation.x=B.t*6.283;if(B.y<=0&&B.vy<0){B.g.rotation.x=0;B.mark.visible=false;land(Math.max(11,B.AR+3),5.4,true);B.st='dizzy';B.t=0;B.mmHit=false;cbTip('dizzy',"He's dizzy! Hit him!",3)}}
 else if(B.st==='dizzy'){B.g.rotation.z=Math.sin(t*9)*.13;sq=.92+Math.sin(t*6)*.03;B.stars.visible=true;B.stars.position.set(B.x,groundAt(B.x,B.z)+B.S*.62,B.z);B.stars.rotation.y=t*4;
  if(B.t>(B.stage>=2?2.8:3.4)){B.g.rotation.z=0;B.stars.visible=false;B.st='hop';B.t=0;B.hops=B.stage>=2?2:3}}
 else if(B.st==='pop'){const k=Math.min(1,B.t/.9);B.g.rotation.z=0;B.face+=dt*14*(1-k);B.sxz=B.sx0+((B.stage===1?1.25:1)-B.sx0)*k;sq=1+Math.sin(k*Math.PI)*.2;if(k>=1){B.st='hop';B.t=0;B.hops=B.stage>=2?2:3}}
 else if(B.st==='lose'){const k=Math.min(1,B.t/1.6);B.g.rotation.z=0;B.face+=dt*18*(1-k*.8);B.sxz=B.sxz+(1-B.sxz)*Math.min(1,dt*4);B.S=B.S0+(1.25-B.S0)*k*k;B.y=Math.sin(k*Math.PI)*1.2;
  if(k>=1&&!B.gone){B.gone=true;B.y=0;milkSkin(B.g,'low');B.face=toP;bossPlace(B,t,1);_hv.copy(B.g.position);_hv.y+=.5;splash(_hv,16,0xffffff,1.4);CB.onBoss&&CB.onBoss();return}}
 if(B.pulse>0){B.pulse-=dt;sq*=1+B.pulse}
 bossPlace(B,t,sq);if(B.gone)return;
 // she can't walk through him; touching him while he is up hurts
 if(!driving&&!B.air){const dx=P.x-B.x,dz=P.z-B.z,d=Math.hypot(dx,dz)||.01,m=B.rad+.45;if(d<m&&P.y-gyP<B.S*.5){P.x=B.x+dx/d*m;P.z=B.z+dz/d*m;if(B.st==='hop'||B.st==='wind'||B.st==='squirt')cbHurt(B.x,B.z,7)}}}
// ---- Moomoo fights too (rolling pin), and the low-fat buddy tags along
function cbMm(dt,P){if(!MM.ready||!MM.root.visible||MM.hold||MM.carry2)return;const R=MM.root.position;CB.mmCool-=dt;let tgt=null,stop=1,reach=1.6;const B=CB.boss;
 if(B&&!B.gone&&MS.phase==='boss'){if(B.st==='dizzy'){tgt=B;stop=B.rad+.9;reach=B.rad+1.7}else{const a=Math.atan2(P.x-B.x,P.z-B.z)+2,x=B.x+Math.sin(a)*(B.AR*.8),z=B.z+Math.cos(a)*(B.AR*.8);MM.goal=navOk(x,z)?{x,z,speed:5,stop:.6,cb:1}:null;return}}
 else{let bd=1e9,nh=null,nd=1e9;for(const b of CB.beans)if(b.st==='live'){const dh=Math.hypot(b.x-P.x,b.z-P.z);if(dh<nd){nd=dh;nh=b}}
  for(const b of CB.beans){if(b.st!=='live')continue;const dh=Math.hypot(b.x-P.x,b.z-P.z);if(dh>15)continue;if(b===nh&&CB.beans.length>1&&MS.phase!=='deliver')continue;const d=Math.hypot(b.x-R.x,b.z-R.z);if(d<bd){bd=d;tgt=b}}}
 if(!tgt){if(MM.goal&&MM.goal.cb)MM.goal=null;return}
 const lead=tgt.thief?4:0,gx=tgt.x+(lead?Math.sin(tgt.dir)*lead:0),gz=tgt.z+(lead?Math.cos(tgt.dir)*lead:0);MM.goal={x:gx,z:gz,speed:tgt.thief?5.3:4.8,stop,cb:1};
 const d=Math.hypot(tgt.x-R.x,tgt.z-R.z);if(d<reach&&CB.mmCool<=0&&CB.mmAtk<0){MM.face=Math.atan2(tgt.x-R.x,tgt.z-R.z);CB.mmAtk=0;CB.mmHitDone=false;CB.mmCool=MS.phase==='deliver'?.9:1.5}}
function buddySpawn(){if(CB.buddy||!her)return;cbInit();const g=milkCarton('low'),P=her.position;g.position.copy(P);CB.root.add(g);CB.buddy={g,x:P.x,z:P.z,ph:0,face:0}}
function buddyTick(dt,t,P){const b=CB.buddy;if(!b)return;b.g.visible=!SC.on&&!driving;if(driving){b.x=car.position.x;b.z=car.position.z;b.g.visible=false;return}
 const f=ps.face,tx=P.x-Math.sin(f)*1.5-Math.cos(f)*.9,tz=P.z-Math.cos(f)*1.5+Math.sin(f)*.9,dx=tx-b.x,dz=tz-b.z,d=Math.hypot(dx,dz);
 if(d>30){b.x=tx;b.z=tz}else if(d>.5){const sp=Math.min(7,d*2.5),nx=b.x+dx/d*sp*dt,nz=b.z+dz/d*sp*dt;if(walkable(nx,nz)){b.x=nx;b.z=nz}b.face=angLerp(b.face,Math.atan2(dx,dz),Math.min(1,dt*8));b.ph+=dt*3.2}
 else{b.face=angLerp(b.face,Math.atan2(P.x-b.x,P.z-b.z),Math.min(1,dt*4));b.ph+=dt*.8}
 const hop=Math.abs(Math.sin(b.ph*Math.PI));b.g.position.set(b.x,groundAt(b.x,b.z)+hop*(d>.5?.28:.05),b.z);b.g.rotation.y=b.face;b.g.scale.set(1.08-.1*hop,.9+.18*hop,1.08-.1*hop)}
// ---- everything, every frame
function cbTick(dt,t){if(!CB.root)return;const P=her.position;
 if(CB.cool>0)CB.cool-=dt;
 if(CB.atk>=0){CB.atk+=dt;if(!CB.hitDone&&CB.atk>.17){CB.hitDone=true;if(cbHit(P.x,P.z,ps.face,2.05,'her')){}}if(CB.atk>.4)CB.atk=-1}
 if(CB.mmAtk>=0){CB.mmAtk+=dt;if(!CB.mmHitDone&&CB.mmAtk>.17&&MM.ready){CB.mmHitDone=true;cbHit(MM.root.position.x,MM.root.position.z,MM.face,2,'mm')}if(CB.mmAtk>.4)CB.mmAtk=-1}
 if(CB.kb){const k=CB.kb,nx=P.x+k.x*dt,nz=P.z+k.z*dt;if(navOk(nx,nz)){P.x=nx;P.z=nz}k.t-=dt;if(k.t<=0)CB.kb=null}
 if(CB.inv>0){CB.inv-=dt;if(!driving)her.visible=CB.inv<=0||Math.floor(t*14)%2===0}
 buddyTick(dt,t,P);
 if(!CB.on||dlg||SC.on)return;
 for(const b of CB.beans.slice())beanTick(b,dt,t,P);
 for(const d of CB.drops.slice()){d.t+=dt;const gy=groundAt(d.x,d.z);if(d.y>0||d.vy>0){d.vy-=14*dt;d.y=Math.max(0,d.y+d.vy*dt);const nx=d.x+d.vx*dt,nz=d.z+d.vz*dt;if(navOk(nx,nz)){d.x=nx;d.z=nz}}
  const dx=P.x-d.x,dz=P.z-d.z,dd=Math.hypot(dx,dz);if(d.t>.35&&dd<3.4&&!driving){d.x+=dx/dd*Math.min(dd,9*dt);d.z+=dz/dd*Math.min(dd,9*dt)}
  d.g.position.set(d.x,gy+d.y+.08+Math.sin(t*4+d.x)*.05,d.z);d.g.rotation.y+=dt*3;
  if(d.t>.35&&dd<(driving?2.5:.85)){CB.root.remove(d.g);CB.drops=CB.drops.filter(x=>x!==d);CB.onDrop&&CB.onDrop(d.kind)}}
 const B=CB.boss;if(B&&!B.gone)(B.tickFn||bossTick)(B,dt,t,P);
 for(const r of CB.rings.slice()){r.r+=r.spd*dt;r.g.scale.set(r.r,1,r.r);r.g.material.opacity=Math.max(0,1-r.r/r.max);const d=Math.hypot(P.x-r.x,P.z-r.z);
  if(!r.hit&&!driving&&Math.abs(d-r.r)<.36&&P.y-groundAt(P.x,P.z)<.3){r.hit=true;cbHurt(r.x,r.z,6)}
  if(MM.ready&&!MM.air&&MM.root.visible){const dm=Math.hypot(MM.root.position.x-r.x,MM.root.position.z-r.z);if(dm>r.r&&dm-r.r<1.3)mmJump()}
  if(r.r>=r.max){CB.root.remove(r.g);CB.rings=CB.rings.filter(x=>x!==r)}}
 for(const s of CB.shots.slice()){s.x+=s.vx*dt;s.z+=s.vz*dt;s.life-=dt;const gy=groundAt(s.x,s.z);s.g.position.set(s.x,gy+.45+Math.sin(s.life*12)*.06,s.z);
  const hit=!driving&&Math.hypot(P.x-s.x,P.z-s.z)<.6&&P.y-gy<.95;if(hit)cbHurt(s.x-s.vx,s.z-s.vz,6);
  if(hit||s.life<=0||!walkable(s.x,s.z)){splash(s.g.position,5,0xffffff,.7);CB.root.remove(s.g);CB.shots=CB.shots.filter(x=>x!==s)}}
 cbMm(dt,P)}
