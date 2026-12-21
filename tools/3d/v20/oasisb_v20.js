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
const OSB_GLOW=Object.assign({},typeof DTB_GLOW!=='undefined'?DTB_GLOW:{},{osB_shops:[.10,.85],osB_villa0:[0,1.15],osB_villa1:[0,1.15],osB_villa2:[0,1.15],osB_sign:[.35,1.25],
 dtB_shopfront:[.06,.62],dtB_shopwin:[.06,.62],dtB_towerglass:[0,.95],dtB_lobby:[.22,1.0],dtB_led:[.6,3],dtB_lampglow:[.3,3.2],osB_windowlit:[0,1.3]});
const OSB_NIGHTDIM={dtB_towerglass:.35,osB_window:.5,dtB_shopwin:.6};
const OSB_FAR={lamp:230,bush:210,bushf:210,ring:230,balc:170,table:90,tableb:90,chair:70,bin:120,bench:140,pot:120,potbase:120};
// The plaza floor (dtB_promenade): slab tones, a grid of dark bands with small teal diamonds, a cream walk to SO2's door,
// a star rosette where Juju starts, a frame round the cafe deck. Drawn in the shader from the ground position, so no triangles.
const OSB_PZ={c:[-67.092,-40.517,.78729],cafe:[-60.636,8.261,-3.01]};
function osbPlaza(mt){const L=a=>`vec2(${Math.cos(a).toFixed(6)},${Math.sin(a).toFixed(6)})`,v=a=>`vec2(${a[0].toFixed(3)},${a[1].toFixed(3)})`;
 mt.onBeforeCompile=sh=>{sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vOsP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvOsP=(modelMatrix*vec4(transformed,1.)).xyz;');
 sh.fragmentShader=sh.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vOsP;
float osH(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float osN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(osH(i),osH(i+vec2(1,0)),f.x),mix(osH(i+vec2(0,1)),osH(i+vec2(1,1)),f.x),f.y);}
vec2 osL(vec2 p,vec2 o,vec2 a){p-=o;return vec2(p.x*a.x-p.y*a.y,p.x*a.y+p.y*a.x);}
float osB(float d,float w,float e){return 1.-smoothstep(w-e,w+e,abs(d));}// a line of half width w`).replace('#include <map_fragment>',`#include <map_fragment>
if(vOsP.y<.1){vec2 q=osL(vOsP.xz,${v(OSB_PZ.c)},${L(OSB_PZ.c[2])}),k=osL(vOsP.xz,${v(OSB_PZ.cafe)},${L(OSB_PZ.cafe[2])});float e=max(length(fwidth(vOsP.xz))*.7,.006);
 vec3 c=diffuseColor.rgb*(.80+.34*osN(q/7.))*(.93+.14*osH(floor(q/1.5)));
 vec3 dk=vec3(.215,.125,.075),tl=vec3(.05,.17,.165),cr=vec3(.60,.49,.34),tc=vec3(.36,.155,.075);float far=1.-smoothstep(.25,1.2,e);
 vec2 g=mod(q+vec2(3.,.4),6.)-3.;float ln=max(osB(g.x,.17,e),osB(g.y,.17,e))*far;c=mix(c,dk*1.5,ln*.85);
 float dm=1.-smoothstep(.62-e,.62+e,abs(g.x)+abs(g.y));float d2=1.-smoothstep(.40-e,.40+e,abs(g.x)+abs(g.y));c=mix(c,dk,dm*far);c=mix(c,tl,d2*far);
 float wk=(1.-smoothstep(2.6-e,2.6+e,abs(q.x)))*step(29.,q.y)*(1.-smoothstep(53.,53.1,q.y));vec2 h=mod(q,vec2(1.3,.65));float jt=max(osB(h.x-.65,.012,e),osB(h.y-.325,.012,e))*(1.-smoothstep(.01,.06,e));
 c=mix(c,cr*(.86+.24*osH(floor(q/vec2(1.3,.65))))*(1.-.35*jt),wk);c=mix(c,dk,osB(abs(q.x)-2.75,.15,e)*step(29.,q.y)*step(q.y,53.1)*far);
 vec2 r=q-vec2(0.,33.6);float R=length(r);if(R<4.4){vec2 a=abs(r),b=abs(vec2(r.x+r.y,r.x-r.y)*.70711);float s1=min(max(a.x,a.y),max(b.x,b.y));// two squares = an eight point star
  c=mix(c,dk,1.-smoothstep(4.2-e,4.2+e,R));c=mix(c,cr*(.92+.16*osH(floor(vec2(atan(r.y,r.x)*3.82,R*1.6)))),1.-smoothstep(3.95-e,3.95+e,R));
  c=mix(c,dk,1.-smoothstep(2.72-e,2.72+e,s1));c=mix(c,tl,1.-smoothstep(2.60-e,2.60+e,s1));c=mix(c,cr,1.-smoothstep(1.94-e,1.94+e,s1));c=mix(c,tc,1.-smoothstep(1.80-e,1.80+e,s1));c=mix(c,cr,1.-smoothstep(1.02-e,1.02+e,s1));c=mix(c,tl,1.-smoothstep(.62-e,.62+e,R));
  vec2 t=mod(r,.42);float tj=max(osB(t.x-.21,.008,e),osB(t.y-.21,.008,e))*(1.-smoothstep(.008,.05,e));// laid from 42 cm stones
  if(R<4.2)c*=(.74+.46*osH(floor(r/.42)+7.))*(.88+.24*osN(r*9.))*(1.-.4*tj);}
 vec2 bx=abs(k-vec2(0.,8.1))-vec2(5.84,4.04);float cd=length(max(bx,0.))+min(max(bx.x,bx.y),0.);
 c=mix(c,cr*(.88+.2*osH(floor(k/.8))),1.-smoothstep(1.35-e,1.35+e,cd));c=mix(c,dk,osB(cd-1.35,.13,e));c=mix(c,tl,osB(cd-.30,.12,e));
 diffuseColor.rgb=c;}`)};
 mt.customProgramCacheKey=()=>'osbPlaza';mt.needsUpdate=true}
// the cafe's point light sat 30 cm under the awning and burned a spot into it: lower and further out while the B cafe is in
function osbCafeLight(on){if(!on){const L=OSB.cl;if(L){L.l.position.copy(L.p);OSB.cl=null}return}
 if(OSB.cl)return;const [x,z]=toWorld({x:OSB_PZ.cafe[0],z:OSB_PZ.cafe[1],rot:OSB_PZ.cafe[2]},0,8);const l=cityGroup.children.find(c=>c.isPointLight&&Math.hypot(c.position.x-x,c.position.z-z)<3.5);
 if(l){OSB.cl={l,p:l.position.clone()};l.position.set(x,2.2,z)}}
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
  if(n==='dtB_promenade')osbPlaza(mt);
  if(n==='dtB_asphalt'){mt.roughness=1;mt.envMapIntensity=.25}// one grey from every side: no sky blue, no sun sheen
  if(n==='osB_flat')mt.roughness=.85;
  const g=OSB_GLOW[n];if(g)mt.emissiveIntensity=g[0]}
 const q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0);
 for(const k in ins){const P=protos[k];if(!P)continue;const S=ins[k].s,K={d:ins[k].d,far:OSB_FAR[k]||1e9,M:[],x:[],y:[],z:[],ims:[],r:k==='palm'?9:k==='lamp'?6:2};
  for(const s of S){K.M.push(new THREE.Matrix4().compose(new THREE.Vector3(s[0],s[1],s[2]),q.setFromAxisAngle(Y,s[3]),new THREE.Vector3(s[4],s[5],s[6])));K.x.push(s[0]);K.y.push(s[1]);K.z.push(s[2])}
  for(let l=0;l<P.length;l++){const parts=P[l]?dtbParts(P[l]):[];K.ims[l]=parts.map(c=>{c.updateWorldMatrix(true,false);const g=c.geometry.clone();g.applyMatrix4(c.matrixWorld);
    const im=new THREE.InstancedMesh(g,c.material,S.length);im.count=0;im.frustumCulled=false;im.castShadow=l<2&&!c.material.transparent;im.receiveShadow=true;
    im.userData.keepGeo=true;im.userData.phSkip=1;/*culled here, phone_v20 leaves it alone*/im.name='osB_'+k+'_'+l;m.add(im);return im})}
  OSB.kinds[k]=K}
 osbSolids(ins,true);osbCafeLight(true);OSB.night=-1;OSB.cam.set(1e9,0,1e9);osbTick();try{skyApply()}catch(e){}}
// per-instance LOD, distance and view cull from the camera; refreshed when it has moved 1.5 m or turned ~3 degrees.
// The view test is widened by 8 m plus the prop's size, so nothing pops at the edges and near shadows stay.
const osbF=new THREE.Frustum(),osbPM=new THREE.Matrix4(),osbS=new THREE.Sphere(),osbD=new THREE.Vector3();
function osbLod(){const c=camera.position;camera.getWorldDirection(osbD);
 const hq=high?1.7:1,fa=camera.fov*camera.aspect;if(c.distanceToSquared(OSB.cam)<2.2&&osbD.dot(OSB.dir)>.9986&&hq===OSB.hq&&fa===OSB.fa)return;OSB.hq=hq;OSB.fa=fa;OSB.cam.copy(c);OSB.dir.copy(osbD);
 camera.updateMatrixWorld();osbF.setFromProjectionMatrix(osbPM.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
 for(const k in OSB.kinds){const K=OSB.kinds[k],n=K.ims.map(()=>0);
  for(let i=0;i<K.M.length;i++){const d=Math.hypot(K.x[i]-c.x,K.z[i]-c.z);if(d>K.far*hq)continue;
   if(d>16){osbS.center.set(K.x[i],K.y[i]+K.r*.5,K.z[i]);osbS.radius=K.r+8;if(!osbF.intersectsSphere(osbS))continue}
   let l=0;while(l<K.d.length&&d>=K.d[l]*hq)l++;l=Math.min(l,K.ims.length-1);
   for(const im of K.ims[l])im.setMatrixAt(n[l],K.M[i]);n[l]++}
  K.ims.forEach((L,l)=>{for(const im of L){im.count=n[l];im.visible=n[l]>0;im.instanceMatrix.needsUpdate=true}})}}
function osbSolids(ins,on){for(let i=blds.length-1;i>=0;i--)if(blds[i].osb)blds.splice(i,1);if(!on)return;
 for(const [k,r,h] of [['bedbase',1.5,.6],['bench',.6,.9],['planter',.85,1.3]])for(const s of (ins[k]&&ins[k].s)||[]){const p=[];for(let i=0;i<8;i++){const a=i/8*Math.PI*2;p.push([s[0]+Math.cos(a)*r,s[2]+Math.sin(a)*r])}
  blds.push({r:p,bb:[s[0]-r,s[2]-r,s[0]+r,s[2]+r],h,osb:1})}}
function osbTick(){if(!OSB.root||FNP.root!==OSB.root)return;
 if(!((OSB.f=(OSB.f||0)+1)%45))for(const c of cityGroup.children)if(c.visible&&c!==OSB.root&&osbHide(c)&&!(typeof MS!=='undefined'&&MS&&MS.objs&&MS.objs.includes&&MS.objs.includes(c))){c.visible=false;FNP.hidden.push(c)}
 const n=night?1:0;if(n===OSB.night)return;OSB.night=n;
 for(const mt of OSB.mats){const g=OSB_GLOW[mt.name];if(g)mt.emissiveIntensity=g[n];const k=OSB_NIGHTDIM[mt.name];
  if(k){if(!mt.userData.cday)mt.userData.cday=mt.color.clone();mt.color.copy(mt.userData.cday);if(n)mt.color.multiplyScalar(k);
   if(mt.userData.env0===undefined)mt.userData.env0=mt.envMapIntensity;mt.envMapIntensity=mt.userData.env0*(n?.35:1)}}}
function osbUndo(){osbSolids(null,false);osbCafeLight(false);
 try{if(OSB.root)OSB.root.traverse(o=>{if(o.isInstancedMesh&&/^osB_/.test(o.name)){o.geometry.dispose();o.dispose()}})}catch(e){dbgNote('oasis B',e)}
 OSB.root=null;OSB.kinds={};OSB.mats=[];setTimeout(()=>{try{skyApply()}catch(e){}},0)}
fnPlace('dubai_oasis',{url:'models/oasis_B.glb',hide:osbHide,put:osbPut,undo:osbUndo});
{const _sa=skyApply;let was=false;skyApply=function(){const on=!!(OSB.root&&FNP.root===OSB.root&&LOC==='dubai_oasis');
  if(on!==was){was=on;SKY.envKey=''}
  if(!on)return _sa.apply(this,arguments);
  const p=SKYPRE[skyRegion()];const keep=p.az,kel=p.el;p.az=OSB.az;p.el=OSB.el;try{return _sa.apply(this,arguments)}finally{p.az=keep;p.el=kel}}}
{const _lt=lookTick;lookTick=function(){_lt();if(OSB.root)try{osbTick()}catch(e){dbgNote('oasis B',e)}}}
// props placed right before every picture (after the camera is final), so camera cuts and fast turns never miss any
{const _r=composer.render;composer.render=function(){if(OSB.root&&FNP.root===OSB.root)try{osbLod()}catch(e){dbgNote('oasis B',e)}return _r.apply(composer,arguments)}}
