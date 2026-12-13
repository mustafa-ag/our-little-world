// ---------- v20 kitdev: ALL of Silicon Oasis built from CC0 modular kits (Look = Cartoon only) ----------
// tools/3d/kit/style_kit_oasis.py -> models/oasis_kit.glb (game coordinates): every tower and block on its game
// footprint/height (Quaternius Downtown City MegaKit window bays, shopfronts, cornices; own balconies and awnings),
// the 118 villas (render walls, Medieval Village MegaKit windows, shutters, doors, own hip roofs in its round tiles, garden
// walls), the SO2 tower + forecourt + canopy, the Saddle café and terrace, the bus shelter, the ground (sandy paving,
// asphalt, grass, bevelled kerbs, markings) and Stylized Nature MegaKit trees / bushes / flowers; palms are ours, at the
// game's own palm spots. Gameplay is untouched: blds, groundAt, the forecourt heights, missions, people and cars.
// PHONE-FIRST:
//  - the GLB holds one prototype mesh per (module, material) and the instance list (packed in the 'kit_inst' node's
//    extras). We draw each (module, scheme, material) with ONE InstancedMesh.
//  - LOD: every facade (edge x 4 floors), villa facade and 40 m cell is a group with a 3D box (and the facade's outward
//    normal). A group's modules are drawn only when the camera is near the box, IN FRONT of the facade and the box is in
//    view; otherwise only the baked shell is drawn (a prism 0.3 m behind the module wall mapped with the far facade
//    atlas rendered from the same modules). Trees switch to a sparse-card version, small plants just stop.
//    Phones / tablets / Graphics = Fast: 0.6 x the distances, no normal maps, the plain bay instead of the inset window,
//    and the building modules cast no shadow (the baked shell 0.3 m behind them casts the building's shadow).
//  - one shared texture set (models/tex/kit/, <= 1024 px, built by tools/3d/kit/kit_tex.py) that every place can use:
//    materials are built here from the spec table in the GLB extras (name -> texture / tint / roughness / ...).
// kitSet(false) or ?kit=0: the plain cartoon model again.
const KITS={on:!/[?&]kit=0/.test(location.search),orig:null,url:'models/oasis_kit.glb',root:null,info:null,mats:{},tex:{},
 G:null,subs:[],cam:new THREE.Vector3(1e9,0,1e9),fwd:new THREE.Vector3(),dirty:true,frus:new THREE.Frustum(),pm:new THREE.Matrix4(),
 night:-1,stats:null};
const KIT_TEXDIR=()=>(typeof AS!=='undefined'&&AS.base||'')+'models/tex/kit/';
function kitsPhone(){return /[?&]kitphone=1/.test(location.search)||(typeof SKY!=='undefined'&&SKY.tier!=='desktop')||(typeof high!=='undefined'&&!high)}
// ---- the shared texture set
function kitsTex(name,color){const k=name+(color?'':'#d');if(KITS.tex[k])return KITS.tex[k];
 const png=/^(nk_(leaves|bushleaves|flowers|grass|plants|pine)|kp_frond)$/.test(name);
 const t=new THREE.TextureLoader().load(KIT_TEXDIR()+name+(png?'.png':'.jpg'),undefined,undefined,e=>dbgNote('kit tex '+name,e));
 t.flipY=false;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=color?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=kitsPhone()?2:6;
 if(name==='kt_far'||name==='kt_villa'){t.wrapS=t.wrapT=THREE.ClampToEdgeWrapping}
 return KITS.tex[k]=t}
// ---- materials from the spec table (name -> {tex,nrm,tint,rgb,rough,metal,emit,clip,glass,nstr})
const KIT_GLOW={kt_glass:[0xffc27a,0,1.25],kt_glassW:[0xffc27a,.15,1.4],kt_sign:[0xfff6e2,1.3,2.8],kt_lobby:[0xffd6a0,.6,2.2],kt_bulb:[0xffe2aa,.4,3.2]};
function kitsMat(name){if(KITS.mats[name])return KITS.mats[name];const S=(KITS.info&&KITS.info.mats[name])||{},ph=kitsPhone();
 const m=new THREE.MeshStandardMaterial({name,color:new THREE.Color(S.tint||S.rgb||'#ffffff'),roughness:S.rough!=null?S.rough:.7,metalness:S.metal||0});
 if(S.tex)m.map=kitsTex(S.tex,true);if(S.nrm&&!ph){m.normalMap=kitsTex(S.nrm,false);const k=S.nstr!=null?S.nstr:1;m.normalScale.set(k,k)}
 if(S.clip){m.alphaTest=.5;m.side=THREE.DoubleSide}
 if(S.glass)m.envMapIntensity=1.7;
 if(S.emit){m.emissive=new THREE.Color(S.rgb||'#ffffff');m.emissiveIntensity=S.emit}
 const g=KIT_GLOW[name];if(g){m.emissive=new THREE.Color(g[0]);m.emissiveIntensity=g[1]}
 // lit windows: only instances with aLit = 1 glow (the per-instance flag); everything else keeps its emissive
 if(name==='kt_glass'){m.onBeforeCompile=sh=>{sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nattribute float aLit;varying float vLit;')
   .replace('#include <begin_vertex>','#include <begin_vertex>\nvLit=aLit;');
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying float vLit;')
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance*=vLit;')};m.customProgramCacheKey=()=>'kitlit'}
 m.userData.kit=1;return KITS.mats[name]=m}
// role materials ('role_wall' ...) resolve per scheme
const kitsMatFor=(name,scheme)=>{if(/^role_/.test(name)){const S=KITS.info.schemes[scheme]||KITS.info.schemes[0];return kitsMat(S[name.slice(5)]||'kt_plaster')}return kitsMat(name)};
function kitsNight(){const n=night?1:0;if(n===KITS.night)return;KITS.night=n;for(const k in KIT_GLOW){const m=KITS.mats[k],g=KIT_GLOW[k];if(m)m.emissiveIntensity=g[1+n]}
 const gl=KITS.mats.kt_glass;if(gl){if(gl.userData.c0==null)gl.userData.c0=gl.color.getHex();gl.color.setHex(n?0x8a7656:gl.userData.c0)}}
// ---- the instance table
function kitsB64(s,T){const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new T(u.buffer)}
function kitsFloat(g){const o=new THREE.BufferGeometry();for(const k in g.attributes){const a=g.attributes[k],n=a.itemSize,f=new Float32Array(a.count*n);
  for(let i=0;i<a.count;i++)for(let c=0;c<n;c++)f[i*n+c]=a.getComponent(i,c);o.setAttribute(k,new THREE.BufferAttribute(f,n))}if(g.index)o.setIndex(g.index);o.computeBoundingSphere();return o}
// sub-set = one (proto, scheme): its matrices sorted by group, the groups' ranges, the lit flags, one InstancedMesh per part
function kitsBuildSubs(root){const I=KITS.info,ph=kitsPhone(),protos={},subs=[];
 root.traverse(o=>{if(!o.isMesh)return;const m=/^proto_(.+?)__(.+)$/.exec(o.name);if(!m)return;(protos[m[1]]=protos[m[1]]||[]).push({o,mat:o.material.name||m[2]})});
 for(const k in protos)for(const p of protos[k]){p.o.parent&&p.o.parent.remove(p.o);p.geo=kitsFloat(p.o.geometry)}
 KITS.protos=protos;
 const mk=(pn,recs)=>{// recs: [{M:Float32Array16, g, sc, lit}] sorted by group
  const D=I.protos[pn]||{near:78};let use=pn;if(ph&&D.lo&&protos[D.lo])use=D.lo;if(!protos[use])return;
  const bySc={};for(const r of recs)(bySc[r.sc]=bySc[r.sc]||[]).push(r);
  for(const sc in bySc){const L=bySc[sc],n=L.length,M=new Float32Array(n*16),G=new Int32Array(n),lit=new Float32Array(n);let anyLit=false;
   L.forEach((r,i)=>{M.set(r.M,i*16);G[i]=r.g;lit[i]=r.lit;if(r.lit)anyLit=true});
   const ranges=[];for(let i=0;i<n;){let j=i;while(j<n&&G[j]===G[i])j++;ranges.push([G[i],i,j-i]);i=j}
   const mkParts=name=>(protos[name]||[]).map(p=>{const mat=kitsMatFor(p.mat,+sc);let geo=p.geo;
     if(mat.name==='kt_glass'){geo=new THREE.BufferGeometry();for(const a in p.geo.attributes)geo.setAttribute(a,p.geo.attributes[a]);if(p.geo.index)geo.setIndex(p.geo.index);
      geo.boundingSphere=p.geo.boundingSphere;geo.setAttribute('aLit',new THREE.InstancedBufferAttribute(new Float32Array(n),1))}
     const im=new THREE.InstancedMesh(geo,mat,n);im.count=0;im.frustumCulled=false;im.castShadow=D.shadow!==false&&!(ph&&/^(tw_|v_|band|balc|awning)/.test(name));im.receiveShadow=true;
     im.userData.keepGeo=true;im.userData.kitOwn=1;im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);im.name='kit_'+name+'_'+sc;root.add(im);return im});
   subs.push({pn,D,sc:+sc,n,M,G,lit,ranges,anyLit,near:mkParts(use),far:D.far?mkParts(D.far):[]})}};
 const qx=I.qx,qy=I.qy,T=new THREE.Matrix4(),q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0),pv=new THREE.Vector3(),sv=new THREE.Vector3();
 for(const pn in I.inst){const P=I.inst[pn],Q=kitsB64(P.q,Uint16Array),S=kitsB64(P.s,Int16Array),recs=[];
  for(let i=0;i<P.n;i++){pv.set(Q[i*3]/65535*2*qx-qx,Q[i*3+1]/65535*qy-5,Q[i*3+2]/65535*2*qx-qx);q.setFromAxisAngle(Y,S[i*7]/1e4);sv.set(S[i*7+1]/1e3,S[i*7+2]/1e3,S[i*7+3]/1e3);
   T.compose(pv,q,sv);recs.push({M:T.elements.slice(),g:S[i*7+4],sc:S[i*7+5],lit:S[i*7+6]})}
  mk(pn,recs)}
 // palms: our own date palm at the game's palm spots (their solids stay the game's)
 try{const pl=typeof nbGeoPlaces==='function'&&MATS&&MATS.palm?nbGeoPlaces(MATS.palm.trunk):[];const recs=[];
  for(const m of pl){const e=m.elements;if(e[13]>1)continue;const x=e[12],z=e[14];const g=kitsCell(x,z);const s=new THREE.Vector3().setFromMatrixScale(m).x;
   T.compose(new THREE.Vector3(x,0,z),q.setFromAxisAngle(Y,Math.atan2(e[8],e[10])),new THREE.Vector3(s,s*(.9+((x*7.1)%1+1)%1*.25),s));recs.push({M:T.elements.slice(),g,sc:0,lit:0})}
  recs.sort((a,b)=>a.g-b.g);if(recs.length)mk('palm',recs);KITS.palmN=recs.length}catch(e){dbgNote('kit palms',e)}
 KITS.subs=subs}
function kitsCell(x,z){const G=KITS.G,k=Math.floor(x/40)+','+Math.floor(z/40);KITS.cells=KITS.cells||{};if(KITS.cells[k]!=null)return KITS.cells[k];
 const cx=Math.floor(x/40)*40,cz=Math.floor(z/40)*40;G.push([cx,cz,cx+40,cz+40,0,12,0,0]);KITS.gd=new Float32Array(G.length);KITS.gf=new Uint8Array(G.length);return KITS.cells[k]=G.length-1}
// ---- LOD: which groups are near / in front / in view; then each InstancedMesh gets the matrices of its drawn groups
const _kb=new THREE.Box3();
function kitsLayout(force){if(!KITS.subs.length)return;const c=camera.position;camera.getWorldDirection(KITS._f=KITS._f||new THREE.Vector3());
 if(!force&&c.distanceTo(KITS.cam)<3&&KITS._f.dot(KITS.fwd)>.985)return;KITS.cam.copy(c);KITS.fwd.copy(KITS._f);
 camera.updateMatrixWorld();KITS.pm.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);KITS.frus.setFromProjectionMatrix(KITS.pm);
 const G=KITS.G,gd=KITS.gd,gf=KITS.gf;
 for(let i=0;i<G.length;i++){const g=G[i],dx=Math.max(g[0]-c.x,0,c.x-g[2]),dy=Math.max(g[4]-c.y,0,c.y-g[5]),dz=Math.max(g[1]-c.z,0,c.z-g[3]);gd[i]=Math.hypot(dx,dy,dz);
  let ok=1;if(g[6]||g[7]){if(g[6]*(c.x-(g[0]+g[2])/2)+g[7]*(c.z-(g[1]+g[3])/2)<-2)ok=0}
  if(ok&&gd[i]>6){_kb.min.set(g[0]-4,g[4]-4,g[1]-4);_kb.max.set(g[2]+4,g[5]+12,g[3]+4);if(!KITS.frus.intersectsBox(_kb))ok=0}gf[i]=ok}
 const k=kitsPhone()?.6:1;let tris=0;
 for(const S of KITS.subs){const Rn=S.D.near*k,Rf=(S.D.Rf||0)*k;let nN=0,nF=0;
  const fill=(list,cnt0,which)=>{let cnt=0;for(const [g,a,n] of S.ranges){if(!gf[g])continue;const d=gd[g];const want=d<Rn?1:(S.far.length&&d<Rf?2:0);if(want!==which)continue;
    for(const im of list){im.instanceMatrix.array.set(S.M.subarray(a*16,(a+n)*16),cnt*16);const al=im.geometry.attributes.aLit;if(al)al.array.set(S.lit.subarray(a,a+n),cnt)}cnt+=n}return cnt};
  nN=fill(S.near,0,1);nF=S.far.length?fill(S.far,0,2):0;
  for(const [list,n] of[[S.near,nN],[S.far,nF]])for(const im of list){im.count=n;im.instanceMatrix.clearUpdateRanges();im.instanceMatrix.addUpdateRange(0,n*16);im.instanceMatrix.needsUpdate=true;
   const al=im.geometry.attributes.aLit;if(al){al.clearUpdateRanges();al.addUpdateRange(0,n);al.needsUpdate=true}
   const ix=im.geometry.index;tris+=n*((ix?ix.count:im.geometry.attributes.position.count)/3)}}
 KITS.instTris=tris}
{const _lt=lookTick;lookTick=function(){_lt();if(!KITS.root)return;if(FNP.root!==KITS.root){KITS.root=null;KITS.subs=[];return}
  try{kitsLayout(false);kitsNight()}catch(e){dbgNote('kit lod',e);KITS.subs=[]}}}
// ---- what the kit town replaces: the cartoon/generic buildings and the crafted SO2 set (as the cartoon place did), the
// game's palms (ours stand at their spots) and the game's drawn ground (land paving, road asphalt, grass, dashes, kerbs,
// edge lines and zebras). Never: lights, people, cars, lamps, the pool, water, hearts, mission things.
function kitsHide(c){if(c.userData.kitOwn)return false;if(c.isLight)return false;
 try{if(typeof nbPalm==='function'&&nbPalm(c))return true}catch(e){}
 const gm=[MATS.paving,MATS.quay,MATS.asphalt,MATS.grass,MATS.dash,MATS.kerb,MATS.lineW];
 if(c.isMesh){const ms=Array.isArray(c.material)?c.material:[c.material];if(ms.length&&ms.every(m=>gm.includes(m)))return true}
 return KITS.orig&&KITS.orig.hide?KITS.orig.hide(c):false}
// the painted-detail shader (lookpro) must not paint over the kits' own textures
{const _c=lookproCat;lookproCat=function(n,d){if(/^(kt|nk|kp)_/.test(n||''))return null;return _c(n,d)}}
KITS.place={kit:1,url:KITS.url,hide:kitsHide,
 put(m){KITS.root=m;KITS.night=-1;let ie=null;m.traverse(o=>{if(o.userData&&o.userData.kitinst)ie=o});
  if(!ie){dbgNote('kit','no instance table');return}
  if(!KITS.info){KITS.info=JSON.parse(ie.userData.kitinst)}KITS.G=KITS.info.groups.map(g=>g.slice());KITS.cells={};
  KITS.gd=new Float32Array(KITS.G.length);KITS.gf=new Uint8Array(KITS.G.length);
  kitsBuildSubs(m);KITS.gd=new Float32Array(KITS.G.length);KITS.gf=new Uint8Array(KITS.G.length);
  m.traverse(o=>{if(!o.isMesh||o.isInstancedMesh)return;o.userData.kitOwn=1;const n=o.material&&o.material.name||'';o.material=kitsMat(n);
   if(/^kt_(paving|asphalt|grass|paint|paintY|kerb)$/.test(n)){o.castShadow=false}o.frustumCulled=true});
  m.traverse(o=>o.userData.kitOwn=1);
  kitsNight();kitsLayout(true)},
 undo(m){KITS.root=null;KITS.subs=[];KITS.cam.set(1e9,0,1e9)}};
// take over Silicon Oasis' registration (neighbourhoods_v20.js registers after this file)
{const _fp=fnPlace;fnPlace=function(loc,o){if(loc==='dubai_oasis'&&!o.kit){KITS.orig=o;_fp(loc,KITS.on?KITS.place:o);return}_fp(loc,o)}}
function kitSet(on){KITS.on=!!on;if(!KITS.orig)return;FNP.reg.dubai_oasis=on?KITS.place:KITS.orig;if(LOC==='dubai_oasis'){try{fnPlaceApply()}catch(e){dbgNote('kit',e)}}}
// numbers for testing: triangles of the instanced modules now, the draw calls / triangles of the last frame
function kitsStats(){const r=renderer.info.render;return{inst:KITS.instTris,subs:KITS.subs.length,calls:r.calls,tris:r.triangles,palms:KITS.palmN}}
window.kitSet=kitSet;window.KITS=KITS;window.kitStats=kitsStats;
