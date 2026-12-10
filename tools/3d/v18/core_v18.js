// ---------- v18 core: toon materials, limb poses, cutscene control (shared by Moomoo, missions and scenes) ----------
const TOON_G=(()=>{const d=new Uint8Array([105,105,105,255,185,185,185,255,255,255,255,255]);const t=new THREE.DataTexture(d,3,1,THREE.RGBAFormat);t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;return t})();
function toonMat(c,o={}){return new THREE.MeshToonMaterial({color:c,gradientMap:TOON_G,...o})}
const OUTM=new THREE.MeshBasicMaterial({color:0x2a1a12,side:THREE.BackSide});
// ink outline: a slightly larger copy of the mesh drawn inside-out
function outlined(m,th=.05){const o=new THREE.Mesh(m.geometry,OUTM);o.scale.setScalar(1+th);o.userData.outline=1;m.add(o);return m}
function tMesh(geo,c,o){const m=new THREE.Mesh(geo,toonMat(c,o));m.castShadow=true;return outlined(m)}
// ---- limb poses. A pose is {LIMB:[x,y,z,weight?]}: the direction each limb should point, in the character's own
// frame (x = their left, y = up, z = the way they face). Limbs: LA/RA upper arms, LF/RF forearms, LT/RT thighs,
// LS/RS shins, SP spine, NK neck. Applied on top of whatever animation is playing, on either skeleton.
const _cp={a:new THREE.Vector3(),b:new THREE.Vector3(),c:new THREE.Vector3(),q:new THREE.Quaternion(),w:new THREE.Quaternion(),p:new THREE.Quaternion(),f:new THREE.Vector3(),l:new THREE.Vector3(),d:new THREE.Vector3()};
function cpAim(bone,child,dir,w){const {a,b,q,w:wq,p}=_cp;bone.getWorldPosition(a);child.getWorldPosition(b);const cur=b.sub(a).normalize(),tgt=cur.clone().lerp(dir,w);if(tgt.lengthSq()<1e-6)return;tgt.normalize();
 q.setFromUnitVectors(cur,tgt);bone.getWorldQuaternion(wq);bone.parent.getWorldQuaternion(p);bone.quaternion.copy(p.invert().multiply(q.multiply(wq)));bone.updateMatrixWorld(true)}
const LIMB={SP:['Spine','Neck'],NK:['Neck','Head'],LA:['LeftArm','LeftForeArm'],LF:['LeftForeArm','LeftHand'],RA:['RightArm','RightForeArm'],RF:['RightForeArm','RightHand'],
 LT:['LeftUpLeg','LeftLeg'],LS:['LeftLeg','LeftFoot'],RT:['RightUpLeg','RightLeg'],RS:['RightLeg','RightFoot']};
const LIMB_ORDER=['SP','NK','LA','LF','RA','RF','LT','LS','RT','RS'];
function poseApply(B,face,pose,w=1){if(!pose||w<=0||!B.Hips)return;const f=_cp.f.set(Math.sin(face),0,Math.cos(face)),l=_cp.l.set(Math.cos(face),0,-Math.sin(face));
 for(const k of LIMB_ORDER){const v=pose[k];if(!v)continue;const a=B[LIMB[k][0]],b=B[LIMB[k][1]];if(!a||!b)continue;
  _cp.d.set(0,v[1],0).addScaledVector(l,v[0]).addScaledVector(f,v[2]);if(_cp.d.lengthSq()<1e-6)continue;cpAim(a,b,_cp.d.normalize(),(v[3]==null?1:v[3])*w)}}
// blend two poses (limbs missing from one side keep the other's)
function poseMix(A,B2,t){const o={};for(const k of LIMB_ORDER){const a=A&&A[k],b=B2&&B2[k];if(a&&b)o[k]=[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,(a[3]==null?1:a[3])+((b[3]==null?1:b[3])-(a[3]==null?1:a[3]))*t];
  else if(a)o[k]=[a[0],a[1],a[2],(a[3]==null?1:a[3])*(1-t)];else if(b)o[k]=[b[0],b[1],b[2],(b[3]==null?1:b[3])*t]}return o}
// move the hips (world metres) after the animation: sitting, crouching, bouncing
function poseHips(B,dx,dy,dz){const h=B.Hips;if(!h)return;h.getWorldPosition(_cp.a);_cp.a.x+=dx;_cp.a.y+=dy;_cp.a.z+=dz;h.parent.worldToLocal(_cp.a);h.position.copy(_cp.a);h.updateMatrixWorld(true)}
function handPos(B,S,out){const hd=B[S+'Hand'],m=B[S+'HandMiddle1'];hd.getWorldPosition(out);if(m){const v=m.getWorldPosition(new THREE.Vector3());out.lerp(v,.7)}return out}
const POSES={
 carry:{LA:[.14,-.93,.3],LF:[-.3,.18,.92],RA:[-.14,-.93,.3],RF:[.3,.18,.92]},
 sit:{LT:[.1,-.12,1],LS:[.02,-1,.12],RT:[-.1,-.12,1],RS:[-.02,-1,.12]},
 lap:{LA:[.12,-.9,.32],LF:[-.25,-.25,.9],RA:[-.12,-.9,.32],RF:[.25,-.25,.9]},
 hipsHands:{LA:[.75,-.6,-.1],LF:[-.8,-.35,.2],RA:[-.75,-.6,-.1],RF:[.8,-.35,.2]},
 cheer:{LA:[.45,.9,.1],LF:[.15,1,.1],RA:[-.45,.9,.1],RF:[-.15,1,.1]},
 tpose:{LA:[1,0,0],LF:[1,0,0],RA:[-1,0,0],RF:[-1,0,0]}};
// per-frame pose hooks: ACT.her / ACT.mm = function(B,face,t,dt) called after the animation update, before drawing
const ACT={her:null,mm:null,extra:[]};
// family looks, from Moomoo's notes: Baba is clean-shaven with black hair; Mama is blonde in dark blue
try{Object.assign(PPL_LOOKS.baba,{beard:0,grey:0});Object.assign(PPL_LOOKS.mama,{hairCol:'#e2c987',top:'#1f2a44'})}catch(e){}
const HB={};// Juju's bones by plain name (Hips, LeftArm…); Moomoo's are MM.bones
function hbInit(){if(!HB.Hips&&her)her.traverse(o=>{if(o.isBone)HB[o.name.replace(/^mixamorig:?/,'')]=o})}
// ---- cutscenes ----
// scStart() locks her controls, hides the HUD and slides in the letterbox bars; scEnd() gives everything back.
// scCam() sets the camera (cut=true jumps there, otherwise it glides). scPlay(steps,done,onSkip) runs timed steps:
// {dur, enter(), tick(k 0..1, dt, seconds), exit()}; a step without dur waits for scNext(). scWalk() walks her to a spot.
const SC={on:false,lock:false,cam:null,auto:null,steps:null,i:0,st:0,done:null,onSkip:null,capT:0};
{const st=document.createElement('style');st.textContent=`
#cb1,#cb2{position:fixed;left:0;right:0;height:0;background:#0b0c18;z-index:7;transition:height .5s;pointer-events:none}#cb1{top:0}#cb2{bottom:0}
body.cut #cb1,body.cut #cb2{height:9vh}
body.cut .hud:not(#toast):not(#cap),body.cut .btns,body.cut #tags,body.cut #joy{display:none!important}
#cap{position:fixed;left:50%;bottom:calc(9vh + 18px);transform:translateX(-50%);z-index:8;width:max-content;max-width:min(640px,92vw);text-align:center;font:700 clamp(17px,3.6vw,22px) Fredoka,system-ui,sans-serif;text-shadow:0 2px 8px #000,0 0 3px #000;opacity:0;transition:opacity .25s;pointer-events:none}
#cap.on{opacity:1}#cap b{color:#ffd1e3;display:block;font-size:.8em;font-weight:500}
#cskip{position:fixed;right:14px;top:calc(9vh + 12px);z-index:9;display:none;min-height:44px;padding:8px 16px;border-radius:999px;border:1px solid rgba(255,255,255,.4);background:rgba(16,18,40,.55);color:#fff;font:700 14px Fredoka,system-ui,sans-serif;cursor:pointer}
body.cut #cskip.on{display:block}
body.ms #toast{top:22%;font-size:clamp(17px,3.6vw,22px);padding:9px 16px}
#dbg{position:fixed;left:8px;bottom:8px;z-index:30;max-width:80vw;font:12px ui-monospace,monospace;color:#ffb3b3;background:rgba(0,0,0,.6);padding:4px 8px;border-radius:6px;display:none;white-space:pre-wrap}`;document.head.append(st);
 for(const id of['cb1','cb2','cap','dbg']){const d=document.createElement('div');d.id=id;document.body.append(d)}
 const b=document.createElement('button');b.id='cskip';b.textContent='Skip';document.body.append(b);
 b.addEventListener('pointerdown',e=>{e.stopPropagation();scSkip()})}
// shows a one-line note on screen if something in the new code throws, so it can be reported from a phone
function dbgNote(where,e){if(SC.dbg&&SC.dbg[where])return;(SC.dbg=SC.dbg||{})[where]=1;console.warn(where,e);const d=$('dbg');d.style.display='block';d.textContent+=(d.textContent?'\n':'')+'⚠ '+where+': '+String(e&&e.message||e).slice(0,140)}
function scStart(){SC.on=SC.lock=true;cine=null;if(driving)toggleCar();if(mini&&mini.bags)mini=null;document.body.classList.add('cut')}
function scEnd(){SC.on=SC.lock=false;SC.cam=null;SC.auto=null;SC.steps=null;keys.ShiftLeft=0;document.body.classList.remove('cut');scCap();$('cskip').classList.remove('on');ACT.her=ACT.mm=null;ACT.extra.length=0;MM.hold=null}
function scCam(px,py,pz,tx,ty,tz,cut){SC.cam=[[px,py,pz],[tx,ty,tz]];if(cut){camera.position.set(px,py,pz);camera.lookAt(tx,ty,tz)}}
function scCap(name,text,sec=3.2){const c=$('cap');if(!text){c.classList.remove('on');SC.capT=0;return}c.innerHTML='';if(name){const b=document.createElement('b');b.textContent=name;c.append(b)}c.append(document.createTextNode(text));c.classList.add('on');SC.capT=sec}
function scPlay(steps,done,onSkip){SC.steps=steps.slice();SC.i=-1;SC.st=0;SC.done=done;SC.onSkip=onSkip;$('cskip').classList.toggle('on',!!onSkip);scNext()}
function scNext(){if(!SC.steps)return;const cur=SC.steps[SC.i];if(cur&&cur.exit)cur.exit();SC.i++;SC.st=0;const s=SC.steps[SC.i];
 if(!s){const d=SC.done;SC.steps=null;SC.done=null;$('cskip').classList.remove('on');d&&d();return}s.enter&&s.enter()}
function scSkip(){if(!SC.steps)return;if(dlg)closeDlg();const cur=SC.steps[SC.i];try{cur&&cur.exit&&cur.exit()}catch(e){}const d=SC.done,k=SC.onSkip;SC.steps=null;SC.done=null;SC.auto=null;keys.ShiftLeft=0;$('cskip').classList.remove('on');scCap();k&&k();d&&d()}
function scWalk(x,z,done,run){SC.auto={x,z,done,t:0,stop:.3};keys.ShiftLeft=run?0:1}
function scTick(dt){if(SC.capT>0){SC.capT-=dt;if(SC.capT<=0)$('cap').classList.remove('on')}
 if(SC.auto){const a=SC.auto;a.t+=dt;const d=Math.hypot(a.x-her.position.x,a.z-her.position.z);if(d<a.stop||a.t>6){if(d>=a.stop){her.position.x=a.x;her.position.z=a.z}SC.auto=null;keys.ShiftLeft=0;a.done&&a.done()}}
 if(!SC.steps||dlg)return;const s=SC.steps[SC.i];if(!s)return;SC.st+=dt;const k=s.dur?Math.min(1,SC.st/s.dur):0;
 try{s.tick&&s.tick(k,dt,SC.st)}catch(e){dbgNote('scene step',e);scSkip();return}if(s.dur&&SC.st>=s.dur&&SC.steps&&SC.steps[SC.i]===s)scNext()}
// input used by frame(): a cutscene can walk her to a point (patched into frame() by v18_patch.py)
function scInput(yaw){const a=SC.auto;if(!a)return null;const dx=a.x-her.position.x,dz=a.z-her.position.z,d=Math.hypot(dx,dz)||1,fx=-Math.sin(yaw),fz=-Math.cos(yaw),rx=Math.cos(yaw),rz=-Math.sin(yaw);
 return[(dx*rx+dz*rz)/d,(dx*fx+dz*fz)/d]}
{const _ac=ammanCam;ammanCam=function(){return SC.cam||_ac()}}
{const _j=jump;jump=function(){if(SC.lock)return;_j()};window.__herJump=_j}
{const _a=action;action=function(){if(SC.lock&&!dlg)return;_a()}}
{const _m=openMap;openMap=function(){if(SC.lock)return;_m()}}
