// ---------- v18 Moomoo: his Avaturn avatar walks beside Juju, on her animations retargeted to his skeleton ----------
const MM={root:null,inner:null,mixer:null,A:{},ready:false,loading:false,bones:{},speed:0,face:0,vy:0,y:0,air:false,jumpT:-1,jumpW:0,nodT:0,nodW:0,
 path:null,pathAt:0,pathGoal:null,stuck:0,goal:null,inCar:false,carry:0,side:1,herAir:false,lastPos:new THREE.Vector3(),tagHide:true};
function mmLoad(){if(MM.loading||!AS.mm)return;MM.loading=true;
 gl.load(AS.mm,g=>{try{mmSetup(g)}catch(e){dbgNote('moomoo setup',e)}},undefined,e=>console.warn('moomoo load',e))}
function mmSetup(g){const inner=g.scene,root=new THREE.Group();root.name='moomoo';root.add(inner);
 inner.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;const m=o.material;if(m){m.envMapIntensity=.6;if(!m.metalnessMap)m.metalness=0}}});
 // face +Z like Juju (her model walks toward +Z): read his natural facing from his feet
 root.updateMatrixWorld(true);{const f=inner.getObjectByName('LeftFoot'),t=inner.getObjectByName('LeftToeBase');if(f&&t){const a=f.getWorldPosition(new THREE.Vector3()),b=t.getWorldPosition(new THREE.Vector3());if(b.z-a.z<0)inner.rotation.y=Math.PI}}
 root.updateMatrixWorld(true);
 const clips=[];const idle=g.animations.find(c=>/idle/i.test(c.name));if(idle){idle.name='Idle';clips.push(idle)}
 try{clips.push(...mmRetarget(HERG,inner,['Walk','Run','Jump','Nod'],idle))}catch(e){dbgNote('moomoo animations',e)}
 MM.mixer=new THREE.AnimationMixer(inner);
 for(const c of clips){const a=MM.mixer.clipAction(c);a.play();a.setEffectiveWeight(c.name==='Idle'?1:0);MM.A[c.name]=a}
 if(MM.A.Jump){MM.A.Jump.setLoop(THREE.LoopOnce,1);MM.A.Jump.clampWhenFinished=true}
 inner.traverse(o=>{if(o.isBone)MM.bones[o.name]=o});
 hbInit();
 MM.root=root;MM.inner=inner;scene.add(root);MM.ready=true;
 if(GD&&CITY)mmJoin();window.__mm=MM}
// Retarget: match his rest bones to her bind pose by bone direction (her rig is A-pose, Z-up; his is T-pose, Y-up),
// then every frame of her clip becomes "her world rotation × a fixed per-bone offset" in his space.
function mmRetarget(srcG,dst,names,idle){const FING=/Hand(Thumb|Index|Middle|Ring|Pinky)\d$/;const out=[];
 const src=SkeletonUtils.clone(srcG.scene);src.position.set(0,0,0);src.quaternion.identity();src.scale.set(1,1,1);src.updateMatrixWorld(true);
 let SM=null;src.traverse(o=>{if(o.isSkinnedMesh&&!SM)SM=o});const sb={};src.traverse(o=>{if(o.isBone)sb[o.name.replace(/^mixamorig:?/,'')]=o});
 const ref={},m4=new THREE.Matrix4(),q=new THREE.Quaternion(),p=new THREE.Vector3(),s=new THREE.Vector3();
 const Mloc=SM.matrixWorld.clone(),BI=SM.bindMatrixInverse.clone();
 SM.skeleton.bones.forEach((b,i)=>{m4.copy(SM.skeleton.boneInverses[i]).invert().premultiply(BI).premultiply(Mloc);m4.decompose(p,q,s);ref[b.name.replace(/^mixamorig:?/,'')]={q:q.clone(),p:p.clone()}});
 const db={},order=[];dst.traverse(o=>{if(o.isBone){db[o.name]=o;if(ref[o.name]&&sb[o.name])order.push(o)}});
 const rest={};for(const n in db)rest[n]=db[n].quaternion.clone();
 const wp=n=>db[n].getWorldPosition(new THREE.Vector3()),wq=o=>o.getWorldQuaternion(new THREE.Quaternion());
 const rotW=(b,r)=>{const w=wq(b),pq=wq(b.parent);b.quaternion.copy(pq.invert().multiply(r.clone().multiply(w)));b.updateMatrixWorld(true)};
 const basis=(up,rt)=>{const u=up.clone().normalize(),r=rt.clone().sub(u.clone().multiplyScalar(rt.dot(u))).normalize(),f=new THREE.Vector3().crossVectors(r,u);return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(r,u,f))};
 dst.updateMatrixWorld(true);
 {const bs=basis(ref.Spine.p.clone().sub(ref.Hips.p),ref.RightUpLeg.p.clone().sub(ref.LeftUpLeg.p)),bt=basis(wp('Spine').sub(wp('Hips')),wp('RightUpLeg').sub(wp('LeftUpLeg')));rotW(db.Hips,bs.multiply(bt.invert()))}
 const kid=n=>{const C={Hips:null,Spine:'Spine1',Spine1:'Spine2',Spine2:'Neck',Neck:'Head',LeftShoulder:'LeftArm',LeftArm:'LeftForeArm',LeftForeArm:'LeftHand',LeftHand:'LeftHandMiddle1',
  RightShoulder:'RightArm',RightArm:'RightForeArm',RightForeArm:'RightHand',RightHand:'RightHandMiddle1',LeftUpLeg:'LeftLeg',LeftLeg:'LeftFoot',LeftFoot:'LeftToeBase',RightUpLeg:'RightLeg',RightLeg:'RightFoot',RightFoot:'RightToeBase'};
  if(n in C)return C[n];const m=n.match(/^(.*?)(\d)$/);return m?m[1]+(+m[2]+1):null};
 for(const b of order){const c=kid(b.name);if(!c||!db[c]||!ref[c])continue;const t=wp(c).sub(wp(b.name)),r=ref[c].p.clone().sub(ref[b.name].p);if(t.lengthSq()<1e-8||r.lengthSq()<1e-8)continue;
  rotW(b,new THREE.Quaternion().setFromUnitVectors(t.normalize(),r.normalize()))}
 const C={};for(const b of order)C[b.name]=ref[b.name].q.clone().invert().multiply(wq(b));
 for(const n in db)db[n].quaternion.copy(rest[n]);dst.updateMatrixWorld(true);
 let AIDLE=null;if(idle){const l={},w={},pw={};for(const t of idle.tracks){const m=t.name.match(/^(.+)\.quaternion$/);if(m&&db[m[1]])db[m[1]].quaternion.fromArray(t.values,0)}dst.updateMatrixWorld(true);
  for(const S of['Left','Right'])for(const n of[S+'Shoulder',S+'Arm',S+'ForeArm',S+'Hand']){if(!db[n]){l.bad=1;continue}l[n]=db[n].quaternion.clone();w[n]=wq(db[n]);pw[n]=wq(db[n].parent)}
  if(!l.bad)AIDLE={l,w,pw};for(const n in db)db[n].quaternion.copy(rest[n]);dst.updateMatrixWorld(true)}
 const arm=db.Hips.parent,armQ=wq(arm),armInv=arm.matrixWorld.clone().invert(),hp0=wp('Hips'),k=hp0.y/Math.max(.3,ref.Hips.p.y);
 for(const name of names){const clip=srcG.animations.find(c=>c.name.toLowerCase().includes(name.toLowerCase()));if(!clip)continue;
  const mx=new THREE.AnimationMixer(src),act=mx.clipAction(clip);act.play();
  const fps=30,N=Math.max(2,Math.round(clip.duration*fps)+1),times=new Float32Array(N),qv={},pv=new Float32Array(N*3),W={},pit={L:new Float32Array(N),R:new Float32Array(N)};for(const b of order)qv[b.name]=new Float32Array(N*4);
  for(let i=0;i<N;i++){const t=Math.min(clip.duration,i/fps);times[i]=t;mx.setTime(t);src.updateMatrixWorld(true);
   for(const b of order){const w=wq(sb[b.name]).multiply(C[b.name]);W[b.name]=w;const pq=W[b.parent.name]||armQ;pq.clone().invert().multiply(w).toArray(qv[b.name],i*4)}
   for(const S of['L','R']){const a=sb[(S==='L'?'Left':'Right')+'UpLeg'].getWorldPosition(new THREE.Vector3()),b=sb[(S==='L'?'Left':'Right')+'Leg'].getWorldPosition(new THREE.Vector3()).sub(a);pit[S][i]=Math.atan2(b.z,-b.y)}
   sb.Hips.getWorldPosition(p);p.sub(ref.Hips.p).multiplyScalar(k);p.x*=.3;p.z*=.3;p.add(hp0).applyMatrix4(armInv).toArray(pv,i*3)}
  for(const n in qv){const a=qv[n];for(let i=1;i<N;i++){const o=i*4,b=o-4;if(a[o]*a[b]+a[o+1]*a[b+1]+a[o+2]*a[b+2]+a[o+3]*a[b+3]<0)for(let j=0;j<4;j++)a[o+j]*=-1}}
  // posture: her clips carry her slouch; take most of the clip's average lean out of his hips, spine, neck and head
  const H0=qv.Hips?Float32Array.from(qv.Hips):null;
  for(const n of['Hips','Spine','Spine1','Spine2','Neck','Head']){const a=qv[n];if(!a||!rest[n])continue;const m=new THREE.Quaternion(0,0,0,0),qi=new THREE.Quaternion();
   for(let i=0;i<N;i++){qi.fromArray(a,i*4);if(m.x*qi.x+m.y*qi.y+m.z*qi.z+m.w*qi.w<0)qi.set(-qi.x,-qi.y,-qi.z,-qi.w);m.x+=qi.x;m.y+=qi.y;m.z+=qi.z;m.w+=qi.w}m.normalize();
   const corr=rest[n].clone().multiply(m.clone().invert());
   for(let i=0;i<N;i++){qi.fromArray(a,i*4);const c=corr.clone().multiply(qi);qi.slerp(c,POSTURE[n]).toArray(a,i*4)}}
  // the legs hang from the hips: undo the hips' posture change on the thighs so the legs move exactly as before
  if(H0)for(const L of['LeftUpLeg','RightUpLeg']){const a=qv[L];if(!a)continue;const h0=new THREE.Quaternion(),h1=new THREE.Quaternion(),l=new THREE.Quaternion();
   for(let i=0;i<N;i++){h0.fromArray(H0,i*4);h1.fromArray(qv.Hips,i*4);l.fromArray(a,i*4);h1.invert().multiply(h0).multiply(l).toArray(a,i*4)}}
  // arms: his own relaxed arms (from his idle), swung opposite to the legs, elbows bending more when running
  if(AIDLE){const cfg={Walk:[.5,.22,.1],Run:[.8,1.2,.2],Jump:[0,.55,0],Nod:[0,.12,0]}[name]||[0,.1,0];const X=new THREE.Vector3(1,0,0),r1=new THREE.Quaternion(),r2=new THREE.Quaternion();
   const n1=N-1,sw={};for(const S of['L','R']){let m=0,ca=0,sa=0;for(let i=0;i<n1;i++){m+=pit[S][i]/n1}for(let i=0;i<n1;i++){const th=6.2832*i/n1,v=pit[S][i]-m;ca+=v*Math.cos(th)*2/n1;sa+=v*Math.sin(th)*2/n1}
    sw[S]=new Float32Array(N);for(let i=0;i<N;i++){const th=6.2832*i/n1;sw[S][i]=ca*Math.cos(th)+sa*Math.sin(th)}}
   for(const S of['Left','Right']){const o=S==='Left'?'R':'L',sh=S+'Shoulder',ar=S+'Arm',fa=S+'ForeArm',hd=S+'Hand',I=AIDLE;
    for(const n of[sh,ar,fa,hd])qv[n]=new Float32Array(N*4);
    for(let i=0;i<N;i++){const phi=sw[o][i]*cfg[0],bend=cfg[1]+Math.max(0,phi)*cfg[2];
     I.l[sh].toArray(qv[sh],i*4);I.l[hd].toArray(qv[hd],i*4);
     r1.setFromAxisAngle(X,-phi);I.pw[ar].clone().invert().multiply(r1).multiply(I.w[ar]).toArray(qv[ar],i*4);
     r2.setFromAxisAngle(X,-bend);I.w[ar].clone().invert().multiply(r2).multiply(I.w[fa]).toArray(qv[fa],i*4)}}}
  // fingers: his own relaxed hand from his idle, not her finger pose
  for(const n in qv)if(FING.test(n)){delete qv[n];if(idle){const tr=idle.tracks.find(t=>t.name===n+'.quaternion');if(tr)qv[n]=Float32Array.from({length:N*4},(_,j)=>tr.values[j%4])}}
  const tracks=[new THREE.VectorKeyframeTrack('Hips.position',times,pv)];for(const n in qv)tracks.push(new THREE.QuaternionKeyframeTrack(n+'.quaternion',times,qv[n]));
  out.push(new THREE.AnimationClip(name,clip.duration,tracks));mx.stopAllAction();mx.uncacheRoot(src)}
 return out}
const POSTURE={Hips:.6,Spine:.85,Spine1:.85,Spine2:.85,Neck:.8,Head:.7};
// he is the 'moomoo' character now: in every place, beside her
function mmJoin(){if(!MM.ready||!GD)return;const n=npcById('moomoo');if(!n)return;n.location=LOC;
 const R=MM.root;R.userData.npc=n;R.userData.mm=1;if(R.userData.dom)R.userData.dom.remove();R.userData.dom=domTag(n.name);if(!people.includes(R))people.push(R);mmPlace();refreshMarkers()}
function mmPlace(){if(!MM.ready||!her)return;const P=her.position,f=ps.face,fx=Math.sin(f),fz=Math.cos(f),rx=Math.cos(f),rz=-Math.sin(f);
 for(const [b,sd] of[[1.4,1],[1.4,-1],[2.2,0],[0,1.3],[0,-1.3],[-1.6,0]]){const x=P.x-fx*b+rx*sd,z=P.z-fz*b+rz*sd;if(navOk(x,z)){MM.root.position.set(x,groundAt(x,z),z);MM.root.rotation.y=MM.face=f;MM.path=null;MM.stuck=0;return}}
 MM.root.position.set(P.x+rx,P.y,P.z+rz);MM.root.rotation.y=MM.face=f}
// ---- navigation: a small grid A* over walkable ground, used by his following and the missions ----
function navOk(x,z){return walkable(x,z)&&!inBuilding(x,z,.45)}
function navFree(ax,az,bx,bz){const d=Math.hypot(bx-ax,bz-az),n=Math.ceil(d/.7);for(let i=1;i<=n;i++){const t=i/n;if(!navOk(ax+(bx-ax)*t,az+(bz-az)*t))return false}return true}
function navPath(ax,az,bx,bz,pad=40){let G=1.5;const x0=Math.min(ax,bx)-pad,z0=Math.min(az,bz)-pad;let W=Math.ceil((Math.max(ax,bx)+pad-x0)/G),H=Math.ceil((Math.max(az,bz)+pad-z0)/G);
 while(W*H>90000){G*=1.4;W=Math.ceil((Math.max(ax,bx)+pad-x0)/G);H=Math.ceil((Math.max(az,bz)+pad-z0)/G)}
 const ok=new Int8Array(W*H),cx=i=>x0+(i%W+.5)*G,cz=i=>z0+(((i/W)|0)+.5)*G,okc=i=>{if(!ok[i])ok[i]=navOk(cx(i),cz(i))?1:-1;return ok[i]>0};
 const cell=(x,z)=>{const i=Math.floor((x-x0)/G),j=Math.floor((z-z0)/G);return i<0||j<0||i>=W||j>=H?-1:j*W+i};
 const snap=(x,z)=>{const c=cell(x,z);if(c>=0&&okc(c))return c;for(let r=1;r<5;r++)for(let dj=-r;dj<=r;dj++)for(let di=-r;di<=r;di++){const i=Math.floor((x-x0)/G)+di,j=Math.floor((z-z0)/G)+dj;if(i<0||j<0||i>=W||j>=H)continue;const k=j*W+i;if(okc(k))return k}return -1};
 const s=snap(ax,az),e=snap(bx,bz);if(s<0||e<0)return null;
 const g=new Float32Array(W*H).fill(1e9),from=new Int32Array(W*H).fill(-1),heap=[],hv=[];const ex=e%W,ez=(e/W)|0;
 const hh=i=>{const dx=Math.abs(i%W-ex),dz=Math.abs(((i/W)|0)-ez);return (Math.max(dx,dz)+.414*Math.min(dx,dz))*G};
 const push=(i,f)=>{heap.push(i);hv.push(f);let c=heap.length-1;while(c>0){const p=(c-1)>>1;if(hv[p]<=hv[c])break;[heap[p],heap[c]]=[heap[c],heap[p]];[hv[p],hv[c]]=[hv[c],hv[p]];c=p}};
 const pop=()=>{const top=heap[0],li=heap.pop(),lv=hv.pop();if(heap.length){heap[0]=li;hv[0]=lv;let c=0;for(;;){const l=c*2+1,r=l+1;let m=c;if(l<heap.length&&hv[l]<hv[m])m=l;if(r<heap.length&&hv[r]<hv[m])m=r;if(m===c)break;[heap[m],heap[c]]=[heap[c],heap[m]];[hv[m],hv[c]]=[hv[c],hv[m]];c=m}}return top};
 g[s]=0;push(s,hh(s));let n=0,found=false;const D=[[1,0,1],[-1,0,1],[0,1,1],[0,-1,1],[1,1,1.414],[1,-1,1.414],[-1,1,1.414],[-1,-1,1.414]];
 while(heap.length&&n++<40000){const c=pop();if(c===e){found=true;break}const ci=c%W,cj=(c/W)|0;
  for(const [di,dj,w] of D){const i=ci+di,j=cj+dj;if(i<0||j<0||i>=W||j>=H)continue;const k=j*W+i;if(!okc(k))continue;if(di&&dj&&(!okc(cj*W+i)||!okc(j*W+ci)))continue;
   const ng=g[c]+w*G;if(ng<g[k]){g[k]=ng;from[k]=c;push(k,ng+hh(k))}}}
 if(!found)return null;const pts=[];for(let c=e;c>=0;c=from[c])pts.push([cx(c),cz(c)]);pts.reverse();pts[pts.length-1]=[bx,bz];
 const out=[[ax,az]];let i=0;while(i<pts.length-1){let j=pts.length-1;while(j>i+1&&!navFree(pts[i][0],pts[i][1],pts[j][0],pts[j][1]))j--;out.push(pts[j]);i=j}return out}
const pathLen=p=>{let L=0;for(let i=1;i<p.length;i++)L+=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);return L};
// ---- his brain: follow her, or go where a mission sends him ----
function mmTick(dt){if(!MM.ready||!her)return;const R=MM.root,P=her.position,t=performance.now()/1000;
 if(!people.includes(R)&&GD&&CITY)mmJoin();
 if(driving){R.visible=false;MM.inCar=true;R.position.copy(car.position);return}
 if(MM.inCar){MM.inCar=false;R.visible=true;mmPlace()}
 const pos=R.position;
 // she jumps, he jumps a beat later (when he is close and just walking with her)
 if(!ps.ground&&!MM.herAir&&ps.vy>5&&!MM.goal&&!MM.hold&&Math.hypot(pos.x-P.x,pos.z-P.z)<5)MM.jumpT=.14;MM.herAir=!ps.ground;
 if(MM.jumpT>=0){MM.jumpT-=dt;if(MM.jumpT<0)mmJump()}
 if(MM.hold){const h=MM.hold;pos.x=h.x;pos.z=h.z;MM.face=h.face;MM.speed+=(0-MM.speed)*Math.min(1,dt*8);MM.path=null;MM.stuck=0}
 let gx,gz,stopD,vmax;
 if(MM.hold){gx=pos.x;gz=pos.z;stopD=1;vmax=0}
 else if(MM.goal){gx=MM.goal.x;gz=MM.goal.z;stopD=MM.goal.stop||.4;vmax=MM.goal.speed||4}
 else{const f=ps.face,fx=Math.sin(f),fz=Math.cos(f),rx=Math.cos(f),rz=-Math.sin(f);
  const bk=MM.beside?.05:1.2;let side=MM.side;const sx=P.x-fx*bk+rx*side*1.05,sz=P.z-fz*bk+rz*side*1.05;if(!navOk(sx,sz)){MM.side=-side;side=-side}
  gx=P.x-fx*bk+rx*side*1.05;gz=P.z-fz*bk+rz*side*1.05;stopD=.35;vmax=ps.speed>3?6.4:4.2;
  const dh=Math.hypot(pos.x-P.x,pos.z-P.z);if(dh>38||MM.stuck>2.2||Math.abs(pos.y-P.y)>4){mmPlace();return}}
 if(MM.goal&&MM.stuck>3){MM.root.position.set(MM.goal.x,groundAt(MM.goal.x,MM.goal.z),MM.goal.z);MM.stuck=0}
 let tx=gx,tz=gz;const d=Math.hypot(gx-pos.x,gz-pos.z);
 if(d>1.5&&!navFree(pos.x,pos.z,gx,gz)){if(!MM.path||t-MM.pathAt>1||Math.hypot(MM.pathGoal[0]-gx,MM.pathGoal[1]-gz)>3){MM.path=navPath(pos.x,pos.z,gx,gz,25);MM.pathAt=t;MM.pathGoal=[gx,gz]}
  if(MM.path){while(MM.path.length>1&&Math.hypot(MM.path[1][0]-pos.x,MM.path[1][1]-pos.z)<.8)MM.path.shift();if(MM.path.length>1){tx=MM.path[1][0];tz=MM.path[1][1]}}}
 else MM.path=null;
 let want=d<stopD?0:Math.min(vmax,(d-stopD)*2.4+(MM.goal?vmax*.6:0));if(MM.nodT>0)want=0;
 MM.speed+=(want-MM.speed)*Math.min(1,dt*6);
 const dl=Math.hypot(tx-pos.x,tz-pos.z);
 if(MM.speed>.05&&dl>.01){MM.face=angLerp(MM.face,Math.atan2(tx-pos.x,tz-pos.z),Math.min(1,dt*9));
  const ox=pos.x,oz=pos.z;pos.x+=Math.sin(MM.face)*MM.speed*dt;pos.z+=Math.cos(MM.face)*MM.speed*dt;pushOut(pos,.35);
  if(!walkable(pos.x,pos.z)){pos.x=ox;pos.z=oz}
  const moved=Math.hypot(pos.x-ox,pos.z-oz);MM.stuck=moved<MM.speed*dt*.3?MM.stuck+dt:Math.max(0,MM.stuck-dt)}
 else{MM.stuck=Math.max(0,MM.stuck-dt);const dh=Math.hypot(P.x-pos.x,P.z-pos.z);if(dh<5&&!MM.goal)MM.face=angLerp(MM.face,Math.atan2(P.x-pos.x,P.z-pos.z),Math.min(1,dt*3))}
 if(!MM.hold){const dx=pos.x-P.x,dz=pos.z-P.z,dd=Math.hypot(dx,dz);if(dd<.75&&dd>1e-3){pos.x=P.x+dx/dd*.75;pos.z=P.z+dz/dd*.75}}
 if(dlg&&dlg.who===R){MM.face=angLerp(MM.face,Math.atan2(P.x-pos.x,P.z-pos.z),Math.min(1,dt*6))}
 const gy=groundAt(pos.x,pos.z);if(MM.air){MM.vy-=22*dt;MM.y+=MM.vy*dt;if(MM.y<=gy&&MM.vy<0){MM.y=gy;MM.air=false;MM.vy=0}}else MM.y+=(gy-MM.y)*Math.min(1,dt*14);
 if(MM.hold&&MM.hold.y!=null){MM.y=MM.hold.y;MM.air=false}
 pos.y=MM.y;R.rotation.y=MM.face;
 // animation blend, the same rules as hers
 const s=MM.speed,runW=Math.min(1,Math.max(0,(s-2.2)/2.6)),walkW=s<2.2?Math.min(1,s/1.2):1-runW;
 MM.jumpW+=((MM.air?1:0)-MM.jumpW)*Math.min(1,dt*(MM.air?14:8));if(MM.nodT>0)MM.nodT-=dt;MM.nodW+=((MM.nodT>0?1:0)-MM.nodW)*Math.min(1,dt*5);
 const free=(1-MM.jumpW)*(1-MM.nodW),A2=MM.A;
 if(A2.Walk){A2.Walk.setEffectiveWeight(walkW*free);A2.Walk.timeScale=Math.min(1.5,Math.max(.7,s/1.8))}
 if(A2.Run){A2.Run.setEffectiveWeight(runW*free);A2.Run.timeScale=Math.min(1.3,Math.max(.8,s/5))}
 if(A2.Idle)A2.Idle.setEffectiveWeight(Math.max(0,1-(A2.Walk?walkW:0)-(A2.Run?runW:0))*(A2.Jump?free:1));if(A2.Jump)A2.Jump.setEffectiveWeight(MM.jumpW*(1-MM.nodW));if(A2.Nod)A2.Nod.setEffectiveWeight(MM.nodW);
 MM.mixer.update(dt);
 if(MM.carry2)carryPose(MM.bones,MM.face,1);else if(MM.carry>0)carryPose(MM.bones,MM.face,MM.carry,['Right']);
 if(ACT.mm)try{ACT.mm(MM.bones,MM.face,t,dt)}catch(e){dbgNote('moomoo pose',e);ACT.mm=null}
 const tag=R.userData.dom;if(tag)tag.style.visibility=tag.querySelector('i')?'visible':'hidden'}
function mmJump(){if(MM.air||!MM.ready)return;MM.air=true;MM.vy=6.6;if(MM.A.Jump){MM.A.Jump.reset();MM.A.Jump.timeScale=MM.A.Jump.getClip().duration/1.0;MM.A.Jump.play()}}
function mmNod(sec=1){MM.nodT=sec;if(MM.A.Nod)MM.A.Nod.reset().play()}
function carryPose(B,face,w,sides){const P=POSES.carry;poseApply(B,face,sides&&sides.length===1?(sides[0]==='Left'?{LA:P.LA,LF:P.LF}:{RA:P.RA,RF:P.RF}):P,w)}
{const _sp=spawnPeople;spawnPeople=function(){const n=GD&&npcById('moomoo');mqInject();if(n)n.location='__with_her';_sp();if(n)n.location=LOC;mmLoad();if(MM.ready)mmJoin()}}
{const _rm=refreshMarkers;refreshMarkers=function(){_rm();const R=MM.root;if(R&&R.userData.dom)R.userData.dom.style.visibility=R.userData.dom.querySelector('i')?'visible':'hidden'}}
// he is always next to her, so he only takes the Talk button when he has something to say (the Car button stays usable)
{const _np=nearestPerson;nearestPerson=function(){const p=_np();if(p&&p.userData.mm){const st=curStep();
  const has=(!S.active&&GD.quests.some(q=>q.giver==='moomoo'&&questOpen(q)&&questPlayable(q)))||(st&&((st.type==='talk'&&st.target==='moomoo')||(st.type==='giveItem'&&st.target.startsWith('moomoo:'))));
  if(!has&&(nearCar()||MS.on))return null}return p}}
