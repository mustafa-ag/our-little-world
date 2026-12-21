// ---------- v20 phone: less to draw when Graphics = Fast (Look = Cartoon only; High, Bright and Realistic untouched) ----------
// Everything here is shared by all places and only changes what is drawn, never what exists (collision, missions, paths):
//  1. cars: light copies (models/kit_cars_lite_fn.glb, built by kit/cars_B/build_lite*.py) for traffic and parked cars, three
//     levels. A car changes to the full-size model again as soon as Fast or the Cartoon look is off. Juju's own car (mkCarV16) keeps the full model.
//  2. instanced sets: nothing is drawn outside the camera's own view (the v17 rule kept about 150 degrees; a phone held
//     upright sees about 30). Within PH.keep metres everything stays, for shadows. Also covers the props of the places' models.
//  3. trees and lamps get one more far copy; the far tree trunk uses the light trunk that people_v20.js skips.
//  4. kerbs (one 100k triangle mesh per town): only the part in view, straight runs merged from 45 m, none past 190 m.
//  5. people out of view are skipped.
// phTick() runs right before every composer.render(), so camera cuts and test shots are always right.
const PH={url:'models/kit_cars_lite_fn.glb',g:null,loading:false,on:false,keep:32,q0:null,cone:null,cam:new THREE.Vector3(1e9,0,0),f:new THREE.Vector3(),last:[9,9,9,0],
 root:null,rootT:0,sh:[0,0,0],ims:[],scan:0,kerb:null,cars:[15,48,1e9],trf:[15,48],spheres:new Set(),err:0};
function phWant(){return !high&&typeof FN!=='undefined'&&FN.on&&FNK.on&&!!FNK.rules&&!!PH.g}
function phLoad(){if(PH.g||PH.loading)return;PH.loading=true;gl.load(PH.url,s=>{try{const G={};s.scene.updateMatrixWorld(true);
  s.scene.traverse(o=>{if(!o.isMesh)return;const g=o.geometry;g.applyMatrix4(o.matrixWorld);
   if(/_paint_/.test(o.name)){for(const k of['uv','uv1','color'])if(g.attributes[k])g.deleteAttribute(k);g.userData.keep=1;g.computeBoundingSphere()}else kitPrep(g);G[o.name]=g});
  G.T={};for(const t of['sedan','suv','hatch','coupe']){const T=FNK.Tf&&FNK.Tf[t]||KC.T[t]||kcT(t),R={paint:[],full:[],detail:G['lite_'+t+'_detail_0'],wheel:G.litewheel_0};
   for(let l=0;l<3;l++){R.paint[l]=G['lite_'+t+'_paint_'+l];R.full[l]=kitMerge([G['lite_'+t+'_detail_'+l],...[0,1,2,3].map(i=>kitXf(G['litewheel_'+l],T.wm(i)))]);R.full[l].userData.keep=1}
   G.T[t]=R}
  PH.g=G}catch(e){dbgNote('phone kit',e)}PH.loading=false},undefined,e=>{console.warn('phone kit',e);PH.err=1})}// no file: Fast works as before (loading stays true: no retry)
// ---- what the camera sees, seen from above: a wedge a bit wider than the screen ----
function phCone(){const c=camera,f=c.getWorldDirection(PH.f),fl=Math.hypot(f.x,f.z);if(Math.abs(f.y)>.75||fl<.1)return null;
 const tv=Math.tan(c.fov*Math.PI/360)/(c.zoom||1),pit=Math.atan2(Math.abs(f.y),fl)+Math.atan(tv);if(pit>1.35)return null;
 const a=Math.atan(tv*c.aspect/Math.cos(pit))+.14;if(a>1.45)return null;return{x:f.x/fl,z:f.z/fl,c:Math.cos(a),s:Math.sin(a)}}
const phIn=(K,dx,dz,r)=>!K||Math.abs(dx*K.z-dz*K.x)*K.c-(dx*K.x+dz*K.z)*K.s<r;
// something out of view whose shadow falls into view (low sun, tall palms): h = its height; the sun's shadow map reaches 60 m
function phShade(K,dx,dz,r,h){const k=PH.sh[2]*h;for(let t=1;t<4;t++)if(phIn(K,dx+PH.sh[0]*k*t/3,dz+PH.sh[1]*k*t/3,r))return true;return false}
function phSun(){let x=0,z=0,l=0;try{const s=sunDir;l=Math.hypot(s.x,s.z);if(l>.01){x=-s.x/l;z=-s.z/l}l=Math.min(6,l/Math.max(.05,s.y))}catch(e){}PH.sh=[x,z,l]}
// ---- the shared LOD sets (parked cars, palms, trees, lamps, benches...) ----
function phSet(S){const P=S.ph={g:S.lv.map(m=>m.geometry),d:S.dists.map(d=>d*.72),x:null},g0=S.im.geometry,F=FNK.g;
 for(const t in PH.g.T){const T=KC.T[t],L=PH.g.T[t];if(!T)continue;const k=g0===T.paint[0]?'paint':g0===T.full[0]?'full':null;
  if(k&&S.lv.length===3){S.lv.forEach((m,i)=>m.geometry=L[k][i]);P.d=PH.cars;return}}
 const far=(g,d)=>{if(!g||S.lv.length!==3)return;const m=new THREE.InstancedMesh(g,S.lv[2].material,S.n);m.castShadow=false;m.receiveShadow=S.im.receiveShadow;m.userData.keepGeo=true;m.userData.lod=1;m.frustumCulled=false;m.count=0;
  if(S.C)m.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(S.n*3),3);S.im.add(m);P.x=m;P.d=d};
 if(g0===F.tree_crown_0)far(PH.g.lite_tree_crown_3,[29,83,150,1e9]);
 else if(g0===F.tree_trunk_0&&S.lv[2])S.lv[2].geometry=F.tree_trunk_2;
 else if(g0===F.lamp_mod_0)far(PH.g.lite_lamp_mod_3,[17,50,95,1e9]);
 else if(g0===F.lamp_old_0)far(PH.g.lite_lamp_old_3,[17,50,95,1e9])}
function phUnset(S){const P=S.ph;if(!P)return;S.lv.forEach((m,i)=>m.geometry=P.g[i]);if(P.x){S.im.remove(P.x);P.x.dispose()}S.ph=null;S.cur.fill(-2)}
function phLods(){const c=camera.position,K=PH.cone;LODM.sets=LODM.sets.filter(S=>{let o=S.im;while(o.parent)o=o.parent;return o===scene});
 // Downtown compares old kit palms with its own by looking at the drawn ones: leave the wide rule on until it has
 const wide=typeof DTB!=='undefined'&&DTB.root&&performance.now()-PH.rootT<4000;
 for(const S of LODM.sets){if(!S.ph)phSet(S);if(!S.im.visible)continue;
  // Downtown hides old kit lamps and palms standing on its own (one mesh at a time): hide the other levels with them
  if(S.lv.some(m=>m.userData.dtbDup===true)&&!S.lv.some(m=>m.userData.dtbDup===false)&&DTB.root){if(S.ph.x)S.ph.x.visible=false;for(const m of S.lv)if(m.count){m.count=0;S.cur.fill(-2)}continue}
  if(S.ph.x)S.ph.x.visible=true;const M=S.M,n=S.n,cur=S.cur,P=S.ph,D=P.d,lv=P.x?[...S.lv,P.x]:S.lv,nl=lv.length,rr=S.r*1.15+.5,hh=Math.min(15,S.r),cs=S.im.castShadow,kp=wide?Math.max(PH.keep,S.vd):PH.keep;let ch=false;
  for(let i=0;i<n;i++){const dx=M[i*16+12]-c.x,dz=M[i*16+14]-c.z,dy=(M[i*16+13]-c.y)*.5,d=Math.sqrt(dx*dx+dz*dz+dy*dy);let L=-1;
   for(let k=0;k<nl;k++)if(d<D[k]*(cur[i]===k?1.1:1)){L=k;break}
   if(L>=0&&d>kp&&(wide?K&&dx*K.x+dz*K.z<d*.22-S.r*1.6:!phIn(K,dx,dz,rr)&&!(cs&&d<95&&phShade(K,dx,dz,rr,hh))))L=-1;
   if(L!==cur[i]){cur[i]=L;ch=true}}
  if(!ch)continue;
  for(let k=0;k<nl;k++){const a=lv[k].instanceMatrix.array,ca=S.C&&lv[k].instanceColor?lv[k].instanceColor.array:null;let m=0;
   for(let i=0;i<n;i++)if(cur[i]===k){for(let j=0;j<16;j++)a[m*16+j]=M[i*16+j];if(ca){ca[m*3]=S.C[i*3];ca[m*3+1]=S.C[i*3+1];ca[m*3+2]=S.C[i*3+2]}m++}
   lv[k].count=m;lv[k].instanceMatrix.needsUpdate=true;if(ca)lv[k].instanceColor.needsUpdate=true}}}
// ---- the props of the place's own Cartoon model, and the shared street pieces that have no LOD set ----
// Owners (dtbLod, nbLayout...) may rewrite a mesh's list at any time: a changed version means a new full list.
function phScan(){const t=performance.now();if(FNP.root===PH.root&&t-PH.scan<1500)return;if(FNP.root!==PH.root){PH.root=FNP.root;PH.rootT=t;PH.ims=PH.ims.filter(r=>r.mine)}
 PH.scan=t;const have=new Set(PH.ims.map(r=>r.im)),mats=new Set(Object.values(MATS||{}));
 const add=(im,mine)=>{if(!im.isInstancedMesh||have.has(im)||im.userData.lod||im.userData.phSkip||im.instanceMatrix.count<6)return;const g=im.geometry,tr=(g.index?g.index.count:g.attributes.position.count)/3;
  if(tr*im.instanceMatrix.count<1200)return;PH.ims.push({im,mine,v:-1,c:-1,n:0,M:null,C:null,W:null,busy:0})};
 if(PH.root)PH.root.traverse(o=>add(o,false));
 for(const o of cityGroup.children)if(o.isInstancedMesh&&mats.has(o.material)&&o.instanceMatrix.usage===THREE.StaticDrawUsage)add(o,true)}
function phSnap(r){const im=r.im,n=r.n=im.count,g=im.geometry;r.M=new Float32Array(im.instanceMatrix.array.subarray(0,n*16));r.C=im.instanceColor?new Float32Array(im.instanceColor.array.subarray(0,n*3)):null;
 if(!g.boundingSphere)g.computeBoundingSphere();im.updateWorldMatrix(true,false);const e=im.matrixWorld.elements,b=g.boundingSphere,W=r.W=new Float32Array(n*4),_m=new THREE.Matrix4(),_v=new THREE.Vector3();r.cur=new Uint8Array(n).fill(1);
 for(let i=0;i<n;i++){_m.fromArray(r.M,i*16).premultiply(im.matrixWorld);_v.copy(b.center).applyMatrix4(_m);W[i*4]=_v.x;W[i*4+1]=_v.z;W[i*4+2]=b.radius*_m.getMaxScaleOnAxis();W[i*4+3]=Math.min(20,Math.max(0,_v.y)+W[i*4+2])}}
function phInst(moved){const c=camera.position,K=PH.cone;
 for(const r of PH.ims){const im=r.im;if(r.off||!im.visible||!im.parent)continue;const fresh=im.instanceMatrix.version!==r.v||im.count!==r.c;
  if(fresh){if(r.v>=0&&++r.busy>30){r.off=true;im.userData.phSkip=1;continue}// something animates it every frame: leave it alone
   phSnap(r)}else{r.busy=0;if(!moved)continue}
  let ch=false;const W=r.W,cur=r.cur,n=r.n;
  for(let i=0;i<n;i++){const dx=W[i*4]-c.x,dz=W[i*4+1]-c.z,rr=W[i*4+2],d=Math.sqrt(dx*dx+dz*dz),v=(d<PH.keep+rr||phIn(K,dx,dz,rr+.5)||im.castShadow&&d<95&&phShade(K,dx,dz,rr+.5,W[i*4+3]))&&d<rr*700?1:0;if(v!==cur[i]){cur[i]=v;ch=true}}
  if(ch){const a=im.instanceMatrix.array,ca=r.C?im.instanceColor.array:null;let m=0;for(let i=0;i<n;i++)if(cur[i]){a.set(r.M.subarray(i*16,i*16+16),m*16);if(ca)ca.set(r.C.subarray(i*3,i*3+3),m*3);m++}
   im.count=m;im.instanceMatrix.needsUpdate=true;if(ca)im.instanceColor.needsUpdate=true}
  r.v=im.instanceMatrix.version;r.c=im.count}}
function phInstOff(){for(const r of PH.ims){const im=r.im;if(!r.M||r.off||im.instanceMatrix.version!==r.v||im.count!==r.c)continue;im.instanceMatrix.array.set(r.M);im.count=r.n;im.instanceMatrix.needsUpdate=true;
  if(r.C){im.instanceColor.array.set(r.C);im.instanceColor.needsUpdate=true}}PH.ims=[];PH.root=null}
// ---- kerbs: 18 vertices a piece (road face, top, pavement face), 1.2 m long, drawn through an index of what is needed ----
function phKerb(){if(PH.kerb&&PH.kerb.city===cityGroup)return PH.kerb;PH.kerb={city:cityGroup};const me=cityGroup.children.find(o=>o.isMesh&&!o.isInstancedMesh&&MATS&&o.material===MATS.kerb&&!o.geometry.index);if(!me)return PH.kerb;
 const g=me.geometry,p=g.attributes.position.array,ns=g.attributes.position.count/18|0,R=[],X=(s,v)=>p[(s*18+v)*3],Z=(s,v)=>p[(s*18+v)*3+2];
 if(ns*18!==g.attributes.position.count)return PH.kerb;
 for(let s=0;s<ns;){let e=s;const ux=X(s,5)-X(s,0),uz=Z(s,5)-Z(s,0),l=Math.hypot(ux,uz)||1;
  while(e+1<ns&&e-s<9){const vx=X(e+1,5)-X(e+1,0),vz=Z(e+1,5)-Z(e+1,0),q=Math.hypot(vx,vz)||1;if(Math.abs(X(e+1,0)-X(e,5))+Math.abs(Z(e+1,0)-Z(e,5))>.02||(ux*vx+uz*vz)/(l*q)<.9999)break;e++}
  R.push(s,e,(X(s,0)+X(e,5))/2,(Z(s,0)+Z(e,5))/2,Math.hypot(X(e,5)-X(s,0),Z(e,5)-Z(s,0))/2+.4);s=e+1}
 const ix=new THREE.BufferAttribute(new Uint32Array(ns*18),1);ix.setUsage(THREE.DynamicDrawUsage);Object.assign(PH.kerb,{me,g,R,ix});return PH.kerb}
function phKerbDraw(){const Q=phKerb();if(!Q.me||!Q.me.visible)return;const c=camera.position,K=PH.cone,R=Q.R,a=Q.ix.array,far=190+8*Math.max(0,c.y-6);let k=0;
 for(let i=0;i<R.length;i+=5){const dx=R[i+2]-c.x,dz=R[i+3]-c.z,r=R[i+4],d=Math.sqrt(dx*dx+dz*dz)-r;if(d>far||d>4&&!phIn(K,dx,dz,r))continue;const s=R[i]*18,e=R[i+1]*18;
  if(d<45)for(let v=s;v<e+18;v++)a[k++]=v;
  else{a[k++]=s;a[k++]=s+1;a[k++]=e+2;a[k++]=s;a[k++]=e+2;a[k++]=e+5;a[k++]=s+6;a[k++]=s+7;a[k++]=e+8;a[k++]=s+6;a[k++]=e+8;a[k++]=e+11}}
 if(Q.g.index!==Q.ix)Q.g.setIndex(Q.ix);Q.g.setDrawRange(0,k);Q.ix.clearUpdateRanges();Q.ix.addUpdateRange(0,k);Q.ix.needsUpdate=true}
function phKerbOff(){const Q=PH.kerb;PH.kerb=null;if(!Q||!Q.g||Q.g.index!==Q.ix)return;Q.g.setIndex(null);Q.g.setDrawRange(0,Infinity);Q.g.dispose()}
// ---- traffic: the same as cvFrame's pool, with the light copies, a third level and nothing behind the camera ----
const phCars=(()=>{const W=new THREE.Matrix4(),M=new THREE.Matrix4(),RX=new THREE.Matrix4(),C=new THREE.Color();
 return function(P){cvPoolBuild();const cp=camera.position,K=PH.cone,[n0,n1]=PH.trf;
  for(const t in P.byType){const B=P.byType[t];if(!B.list)continue;const T=B.T,L=PH.g.T[t];let a=0,b=0,f=0,k=0;
   if(!B.ph){B.ph={p0:B.p0.geometry,d0:B.d0.geometry,w0:B.w0.geometry,p1:B.p1.geometry,d1:B.d1.geometry};B.p0.geometry=L.paint[0];B.d0.geometry=L.detail;B.w0.geometry=L.wheel;B.p1.geometry=L.paint[1];B.d1.geometry=L.full[1]}
   if(!B.p2){const mk=(g,m,col)=>{const im=new THREE.InstancedMesh(g,m,B.list.length);im.receiveShadow=true;im.frustumCulled=false;im.userData.keepGeo=true;im.userData.lod=1;im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
     if(col){im.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(B.list.length*3).fill(1),3);im.instanceColor.setUsage(THREE.DynamicDrawUsage)}cityGroup.add(im);P.ims.push(im);return im};B.p2=mk(L.paint[2],B.p1.material,1);B.d2=mk(L.full[2],B.d1.material)}
   for(const g of B.list){const cv=g.__cv;g.updateMatrixWorld();W.copy(g.matrixWorld);
    if(cv.last){const d=Math.hypot(g.position.x-cv.last.x,g.position.z-cv.last.z);if(d<5)cv.odo+=d}cv.last=(cv.last||new THREE.Vector3()).copy(g.position);
    const dx=W.elements[12]-cp.x,dz=W.elements[14]-cp.z,d=Math.hypot(dx,dz);if(d>18&&!phIn(K,dx,dz,3))continue;C.set(cv.c);B.sh.setMatrixAt(k++,W);
    if(d<n0){B.p0.setMatrixAt(a,W);B.p0.setColorAt(a,C);B.d0.setMatrixAt(a,W);
     for(let i=0;i<4;i++){RX.makeRotationX(cv.odo/T.R*(T.W[i*3]<0?-1:1));M.copy(W).multiply(T.wm(i)).multiply(RX);B.w0.setMatrixAt(a*4+i,M)}a++}
    else if(d<n1){B.p1.setMatrixAt(b,W);B.p1.setColorAt(b,C);B.d1.setMatrixAt(b,W);b++}
    else{B.p2.setMatrixAt(f,W);B.p2.setColorAt(f,C);B.d2.setMatrixAt(f,W);f++}}
   B.p0.count=B.d0.count=a;B.w0.count=a*4;B.p1.count=B.d1.count=b;B.p2.count=B.d2.count=f;B.sh.count=k;
   for(const im of [B.p0,B.d0,B.w0,B.p1,B.d1,B.p2,B.d2,B.sh]){if(!im.count)continue;im.instanceMatrix.needsUpdate=true;if(im.instanceColor)im.instanceColor.needsUpdate=true}}}})();
function phCarsOff(){const P=CARV.pool;if(!P||!P.byType)return;for(const t in P.byType){const B=P.byType[t];if(!B.ph)continue;for(const k in B.ph)B[k].geometry=B.ph[k];B.ph=null;if(B.p2)B.p2.count=B.d2.count=0}}
{const _cf=cvFrame;cvFrame=function(){const P=CARV.pool;if(!PH.on||!P||P.city!==cityGroup)return _cf.apply(this,arguments);
  CARV.pool=null;try{_cf.apply(this,arguments)}finally{CARV.pool=P}// Juju's own car: wheels and lights as always
  phCone0();try{phCars(P)}catch(e){dbgNote('phone traffic',e);PH.err=2}}}
function phCone0(){camera.updateMatrixWorld();PH.cone=phCone()}
// ---- people: a sphere round each one, so the ones out of view are skipped ----
function phPeople(){if(PH.pc!==cityGroup){PH.pc=cityGroup;for(const m of PH.spheres)if(!m.parent||!PPL.list.some(g=>g.userData.ppl&&(g.userData.ppl.mesh===m||g.userData.ppl.m1===m)))PH.spheres.delete(m)}
 for(const g of PPL.list){const u=g.userData.ppl;if(!u)continue;for(const m of[u.mesh,u.m1]){if(!m||PH.spheres.has(m)||!m.isSkinnedMesh)continue;PH.spheres.add(m);m.updateWorldMatrix(true,false);
   const s=m.matrixWorld.getMaxScaleOnAxis()||1,v=new THREE.Vector3().setFromMatrixPosition(g.matrixWorld);v.y+=1;m.userData.phBS=m.boundingSphere;m.boundingSphere=new THREE.Sphere(m.worldToLocal(v),3.2/s);m.frustumCulled=true}}}
function phPeopleOff(){for(const m of PH.spheres){m.frustumCulled=false;m.boundingSphere=m.userData.phBS||null}PH.spheres.clear()}
// ---- on, off, every frame ----
function phOff(){if(!PH.on)return;PH.on=false;for(const S of LODM.sets)phUnset(S);phInstOff();phKerbOff();phCarsOff();phPeopleOff();if(PH.q0!=null){LODM.q=PH.q0;PH.q0=null}lodUpdate(true)}
function phOn(){PH.on=true;PH.q0=LODM.q;LODM.q=Math.min(LODM.q,.72);PH.last[3]=0}
function phTick(){if(PH.err>1)return;if(!phWant()){if(PH.on)phOff();if(!high&&typeof FN!=='undefined'&&FN.on&&FNK.on&&FNK.rules)phLoad();return}
 if(!PH.on)phOn();phCone0();phSun();const c=camera.position,f=PH.f,l=PH.last,moved=!l[3]||Math.abs(c.x-PH.cam.x)+Math.abs(c.z-PH.cam.z)>1||Math.abs(c.y-PH.cam.y)>1.5||Math.abs(f.x-l[0])+Math.abs(f.y-l[1])+Math.abs(f.z-l[2])>.06||l[3]!==camera.fov*camera.aspect||l[4]!==LODM.sets.length||l[5]!==cityGroup;
 phScan();phInst(moved);if(!moved&&performance.now()-l[6]<500)return;PH.cam.copy(c);PH.last=[f.x,f.y,f.z,camera.fov*camera.aspect,LODM.sets.length,cityGroup,performance.now()];phLods();phKerbDraw();phPeople()}
{const _lu=lodUpdate;lodUpdate=function(force){if(!PH.on)return _lu(force)}}
{const _r=composer.render;composer.render=function(){try{phTick()}catch(e){PH.err=2;try{phOff()}catch(_){}dbgNote('phone',e)}return _r.apply(composer,arguments)}}
// the kit swap compares geometries: put the full ones back first, the light ones return on the next frame
{const _a=fnkApply;fnkApply=function(on){phOff();return _a.apply(this,arguments)}}
