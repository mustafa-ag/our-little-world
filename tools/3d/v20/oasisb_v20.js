// ---------- v21: Dubai Silicon Oasis, style B (21 Dec 2026) ----------
// With Look = Cartoon, dubai_oasis loads models/oasis_B.glb (Blender scene oasis_B, kit/oasis_B/p*.py, exported by
// p9_export.py) instead of dubai_oasis_fn.glb. Must load after neighbourhoods_v20.js (it re-registers the place) and
// after dtb_v20.js (uses dtbParts, dtbLawn, DTB_GLOW). In the GLB, in GAME coordinates:
//   osB_static_cNN    ground, SO2 with its lobby, the Saddle cafe, every building, in map squares, one primitive per material
//   P_<kind>_<lod>    prop prototypes; spots in the extras of node osB_inst {kind:{d:[lod distances],s:[[x,y,z,a,sx,sy,sz]]}}
// Hidden while it is in: everything the game's own build steps made for this place (nbT below) except lights.
// Kept: parked cars, traffic, people, hearts, mission things. Palms stand on the game's own 0.7 m solids, so collision is
// unchanged there; the flower beds and benches (new) get solids, removed again when the look changes.
// Sun: from the east while it is in, so the front of SO2 is lit in the start view and the opening shot.
const OSB={root:null,kinds:{},mats:[],night:-1,cam:new THREE.Vector3(1e9,0,1e9),dir:new THREE.Vector3(),az:[.93,-.36],el:36};
const OSB_T={after_start:1,after_oldPost:1,roofDetail:1,after_roofDetail:1,placeSO2:1,streetV15:1,groundV16:1};
const OSB_GLOW=Object.assign({},typeof DTB_GLOW!=='undefined'?DTB_GLOW:{},{osB_villa0:[0,1.15],osB_villa1:[0,1.15],osB_villa2:[0,1.15],osB_sign:[.35,2.2],
 dtB_shopfront:[.06,.62],dtB_shopwin:[.06,.62],dtB_towerglass:[0,.95],dtB_lobby:[.22,1.0],dtB_led:[.6,3],dtB_lampglow:[.3,3.2],osB_windowlit:[0,1.3]});
const OSB_NIGHTDIM={dtB_towerglass:.35,osB_window:.5,dtB_shopwin:.6};
const OSB_FAR={lamp:230,bush:210,bushf:210,ring:230,balc:170,table:90,tableb:90,chair:70,bin:120,bench:140,pot:120,potbase:120};
function osbHide(c){if(c.isLight)return false;return !!OSB_T[c.userData.nbT]}
function osbPut(m){OSB.root=m;OSB.kinds={};OSB.mats=[];const seen=new Set(),protos={};let ins={};
 m.traverse(o=>{if(o.userData&&o.userData.inst)try{ins=JSON.parse(o.userData.inst)}catch(e){dbgNote('oasis B',e)}});
 for(const o of m.children.slice()){const p=/^P_([a-z]+)_(\d)$/.exec(o.name);if(p){(protos[p[1]]=protos[p[1]]||[])[+p[2]]=o;m.remove(o)}}
 const add=mt=>{if(!seen.has(mt)){seen.add(mt);OSB.mats.push(mt)}};
 m.traverse(o=>{if(!o.isMesh)return;add(o.material);const mt=o.material;
  if(mt.transparent||/paving|promenade|asphalt|lawn|roadpaint|kerb|marble|deck|desert|sand|led|sign|lobby|rug|litpanel|soil/.test(mt.name))o.castShadow=false});
 for(const k in protos)for(const p of protos[k])if(p)for(const c of dtbParts(p))add(c.material);
 for(const mt of OSB.mats){const n=mt.name;
  if(mt.color&&!mt.userData.dtbTone){mt.userData.dtbTone=1;const c=mt.color,l=Math.max(.2126*c.r+.7152*c.g+.0722*c.b,1e-3);
   c.multiplyScalar(mt.metalness>.5?1:mt.vertexColors?.85:mt.map?.72:Math.min(1,.5/l))}
  if(mt.clearcoat>0)mt.clearcoatRoughness=Math.max(mt.clearcoatRoughness||0,.35);
  if(mt.transparent)mt.depthWrite=false;
  if(/awning|forest/.test(n)){mt.roughness=.95;mt.envMapIntensity=.4}// the cafe's own light burned a hot spot into the awning
  if(/glass|window|shopwin/.test(n))mt.envMapIntensity=.8;
  if(mt.emissiveMap)mt.emissive.setRGB(1,1,1);else if(n==='osB_windowlit')mt.emissive.setRGB(1,.72,.38);
  const nk=(typeof DTB_NIGHTK!=='undefined'?DTB_NIGHTK:{})[n];if(nk&&mt.emissiveMap){const t=mt.emissiveMap;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(1/nk,1/nk);t.needsUpdate=true}
  if(n==='dtB_lawn')dtbLawn(mt);
  const g=OSB_GLOW[n];if(g)mt.emissiveIntensity=g[0]}
 const q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0);
 for(const k in ins){const P=protos[k];if(!P)continue;const S=ins[k].s,K={d:ins[k].d,far:OSB_FAR[k]||1e9,M:[],x:[],y:[],z:[],ims:[],r:k==='palm'?9:k==='lamp'?6:2};
  for(const s of S){K.M.push(new THREE.Matrix4().compose(new THREE.Vector3(s[0],s[1],s[2]),q.setFromAxisAngle(Y,s[3]),new THREE.Vector3(s[4],s[5],s[6])));K.x.push(s[0]);K.y.push(s[1]);K.z.push(s[2])}
  for(let l=0;l<P.length;l++){const parts=P[l]?dtbParts(P[l]):[];K.ims[l]=parts.map(c=>{c.updateWorldMatrix(true,false);const g=c.geometry.clone();g.applyMatrix4(c.matrixWorld);
    const im=new THREE.InstancedMesh(g,c.material,S.length);im.count=0;im.frustumCulled=false;im.castShadow=l<2&&!c.material.transparent;im.receiveShadow=true;
    im.userData.keepGeo=true;im.name='osB_'+k+'_'+l;m.add(im);return im})}
  OSB.kinds[k]=K}
 osbSolids(ins,true);OSB.night=-1;OSB.cam.set(1e9,0,1e9);osbTick();try{skyApply()}catch(e){}}
// per-instance LOD, distance and view cull from the camera; refreshed when it has moved 1.5 m or turned ~3 degrees.
// The view test is widened by 8 m plus the prop's size, so nothing pops at the edges and near shadows stay.
const osbF=new THREE.Frustum(),osbPM=new THREE.Matrix4(),osbS=new THREE.Sphere(),osbD=new THREE.Vector3();
function osbLod(){const c=camera.position;camera.getWorldDirection(osbD);
 if(c.distanceToSquared(OSB.cam)<2.2&&osbD.dot(OSB.dir)>.9986)return;OSB.cam.copy(c);OSB.dir.copy(osbD);
 camera.updateMatrixWorld();osbF.setFromProjectionMatrix(osbPM.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
 for(const k in OSB.kinds){const K=OSB.kinds[k],n=K.ims.map(()=>0);
  for(let i=0;i<K.M.length;i++){const d=Math.hypot(K.x[i]-c.x,K.z[i]-c.z);if(d>K.far)continue;
   if(d>16){osbS.center.set(K.x[i],K.y[i]+K.r*.5,K.z[i]);osbS.radius=K.r+8;if(!osbF.intersectsSphere(osbS))continue}
   let l=0;while(l<K.d.length&&d>=K.d[l])l++;l=Math.min(l,K.ims.length-1);
   for(const im of K.ims[l])im.setMatrixAt(n[l],K.M[i]);n[l]++}
  K.ims.forEach((L,l)=>{for(const im of L){im.count=n[l];im.visible=n[l]>0;im.instanceMatrix.needsUpdate=true}})}}
function osbSolids(ins,on){for(let i=blds.length-1;i>=0;i--)if(blds[i].osb)blds.splice(i,1);if(!on)return;
 for(const [k,r,h] of [['bedbase',1.5,.6],['bench',.6,.9],['planter',.85,1.3]])for(const s of (ins[k]&&ins[k].s)||[]){const p=[];for(let i=0;i<8;i++){const a=i/8*Math.PI*2;p.push([s[0]+Math.cos(a)*r,s[2]+Math.sin(a)*r])}
  blds.push({r:p,bb:[s[0]-r,s[2]-r,s[0]+r,s[2]+r],h,osb:1})}}
function osbTick(){if(!OSB.root||FNP.root!==OSB.root)return;osbLod();
 if(!((OSB.f=(OSB.f||0)+1)%45))for(const c of cityGroup.children)if(c.visible&&c!==OSB.root&&osbHide(c)&&!(typeof MS!=='undefined'&&MS&&MS.objs&&MS.objs.includes&&MS.objs.includes(c))){c.visible=false;FNP.hidden.push(c)}
 const n=night?1:0;if(n===OSB.night)return;OSB.night=n;
 for(const mt of OSB.mats){const g=OSB_GLOW[mt.name];if(g)mt.emissiveIntensity=g[n];const k=OSB_NIGHTDIM[mt.name];
  if(k){if(!mt.userData.cday)mt.userData.cday=mt.color.clone();mt.color.copy(mt.userData.cday);if(n)mt.color.multiplyScalar(k);
   if(mt.userData.env0===undefined)mt.userData.env0=mt.envMapIntensity;mt.envMapIntensity=mt.userData.env0*(n?.35:1)}}}
function osbUndo(){osbSolids(null,false);
 try{if(OSB.root)OSB.root.traverse(o=>{if(o.isInstancedMesh&&/^osB_/.test(o.name)){o.geometry.dispose();o.dispose()}})}catch(e){dbgNote('oasis B',e)}
 OSB.root=null;OSB.kinds={};OSB.mats=[];setTimeout(()=>{try{skyApply()}catch(e){}},0)}
fnPlace('dubai_oasis',{url:'models/oasis_B.glb',hide:osbHide,put:osbPut,undo:osbUndo});
{const _sa=skyApply;let was=false;skyApply=function(){const on=!!(OSB.root&&FNP.root===OSB.root&&LOC==='dubai_oasis');
  if(on!==was){was=on;SKY.envKey=''}
  if(!on)return _sa.apply(this,arguments);
  const p=SKYPRE[skyRegion()];const keep=p.az,kel=p.el;p.az=OSB.az;p.el=OSB.el;try{return _sa.apply(this,arguments)}finally{p.az=keep;p.el=kel}}}
{const _lt=lookTick;lookTick=function(){_lt();if(OSB.root)try{osbTick()}catch(e){dbgNote('oasis B',e)}}}
