// ---------- v20 kitdev: LOOK TEST. One street of Silicon Oasis built from CC0 modular kits (Cartoon look only) ----------
// The SO2 tower with its forecourt, the Saddle café and Binghatti Diamonds are rebuilt from the Quaternius Downtown City
// MegaKit pieces and Stylized Nature MegaKit plants, with the kits' own textures (tools/3d/kit/style_kit_so2.py ->
// models/so2_kit_test.glb, game coordinates, on the game's own footprints and heights, so collision is unchanged).
// Everywhere else the existing cartoon model (models/dubai_oasis_fn.glb, neighbourhoods_v20.js) stays: we load it too
// and drop its triangles inside the kit area. Switch at runtime: kitSet(false) = the plain cartoon model again.
const KITS={on:!/[?&]kit=0/.test(location.search),orig:null,cart:null,mats:[]};
const KIT_GLOW={kt_glassW:[0,1.1,0xffc27a],kt_sign:[1.3,2.8],kt_lobby:[.6,2.2]};
// the kit area: oriented boxes in the SO2 / café frames ([x0,x1,z0,z1,y0,y1] local) and Diamonds' footprint (+1.2 m)
function kitRegions(){const R=[];if(!CR)return R;
 const box=(o,b)=>{const c=Math.cos(o.rot),s=Math.sin(o.rot);R.push({o,c,s,b})};
 box(CR,[-19.6,19.6,-14.6,23.4,-2,80]);                // tower, forecourt, planters, canopy, ramp
 if(CR.cafe){box(CR.cafe,[-6.9,6.9,-4.9,4.45,-2,20]);  // the café itself (its deck, tables and parasols stay)
  box(CR.cafe,[-6.7,6.7,4.4,7.3,2.6,20])}               // its awning and sign
 const bd=CITY&&CITY.buildings&&CITY.buildings.find(b=>b.n==='Binghatti Diamonds');
 if(bd){const r=bd.p[0];let cx=0,cz=0;for(const p of r){cx+=p[0];cz+=p[1]}cx/=r.length;cz/=r.length;
  R.push({poly:r.map(p=>{const dx=p[0]-cx,dz=p[1]-cz,L=Math.hypot(dx,dz)||1;return[p[0]+dx/L*1.2,p[1]+dz/L*1.2]}),y1:80})}
 return R}
function kitInside(R,x,y,z){for(const g of R){
  if(g.poly){if(y>g.y1)continue;let ins=false;const P=g.poly;for(let i=0,j=P.length-1;i<P.length;j=i++){const a=P[i],b=P[j];
    if(((a[1]>z)!==(b[1]>z))&&(x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]))ins=!ins}if(ins)return true;continue}
  // world -> local of toWorld(o,lx,lz): lx = dx*c - dz*s, lz = dx*s + dz*c
  const dx=x-g.o.x,dz=z-g.o.z,lx=dx*g.c-dz*g.s,lz=dx*g.s+dz*g.c,b=g.b;
  if(lx>b[0]&&lx<b[1]&&lz>b[2]&&lz<b[3]&&y>b[4]&&y<b[5])return true}return false}
// a copy of the cartoon model without the triangles in the kit area (geometry is copied: the cached one stays whole)
function kitCut(src){const m=src.clone(true),R=kitRegions(),v=new THREE.Vector3(),w=new THREE.Vector3(),q=new THREE.Vector3();let cut=0;
 m.updateMatrixWorld(true);
 m.traverse(o=>{if(!o.isMesh||o.isInstancedMesh)return;const g=o.geometry,pos=g.attributes.position;if(!pos)return;
  const idx=g.index?g.index.array:null,n=idx?idx.length:pos.count,keep=[];
  for(let i=0;i<n;i+=3){const a=idx?idx[i]:i,b=idx?idx[i+1]:i+1,c=idx?idx[i+2]:i+2;
   v.fromBufferAttribute(pos,a);w.fromBufferAttribute(pos,b);q.fromBufferAttribute(pos,c);v.add(w).add(q).multiplyScalar(1/3).applyMatrix4(o.matrixWorld);
   if(kitInside(R,v.x,v.y,v.z)){cut++;continue}keep.push(a,b,c)}
  if(keep.length===n)return;const g2=g.clone();g2.setIndex(keep);o.geometry=g2;o.userData.kitCut=1});
 KITS.cutN=cut;return m}
function kitNight(){for(const m of KITS.mats){const g=KIT_GLOW[m.name];if(!g)continue;if(g[2]!=null){m.emissive.set(g[2])}
  m.emissiveIntensity=night?g[1]:g[0];if(m.name==='kt_glassW'){if(m.userData.kitC==null)m.userData.kitC=m.color.getHex();m.color.setHex(night?0x6a5a40:m.userData.kitC)}}}
{const _sn=setNight;setNight=function(on){_sn(on);try{if(FNP.root&&KITS.mats.length&&FNP.reg[FNP.loc]===KITS.place)kitNight()}catch(e){dbgNote('kit night',e)}}}
// the painted-detail shader (lookpro) must not paint over the kits' own textures
{const _c=lookproCat;lookproCat=function(n,d){if(/^(kt|nk)_/.test(n||''))return null;return _c(n,d)}}
KITS.place={kit:1,url:'models/so2_kit_test.glb',
 hide(c){if(c.userData.kitOwn)return false;return KITS.orig&&KITS.orig.hide?KITS.orig.hide(c):false},
 put(m){KITS.mats=[];const seen=new Set();
  m.traverse(o=>{if(!o.isMesh)return;o.userData.kitOwn=1;for(const x of[].concat(o.material)){if(seen.has(x))continue;seen.add(x);KITS.mats.push(x);
    if(/^kt_glass/.test(x.name)){x.envMapIntensity=1.6;x.roughness=.06;x.metalness=.45}
    if(/^nk_/.test(x.name)){x.side=THREE.DoubleSide;x.alphaTest=.5;o.castShadow=true}
}});
  kitNight();
  // the rest of Silicon Oasis: the existing cartoon model with the kit area cut out
  const url=KITS.orig&&KITS.orig.url,add=g=>{if(FNP.root!==m)return;const c=kitCut(g);c.traverse(o=>{o.userData.keepGeo=true;o.userData.kitOwn=1;if(o.isMesh){o.castShadow=true;o.receiveShadow=true}});
   c.name='kit_cartoon_rest';m.add(c);KITS.cart=c;try{KITS.orig.put&&KITS.orig.put(c)}catch(e){dbgNote('kit cartoon put',e)}};
  if(!url)return;if(FNP.cache[url])add(FNP.cache[url]);
  else gl.load(url,g=>{FNP.cache[url]=g.scene;add(g.scene)},undefined,e=>dbgNote('kit cartoon',e))},
 undo(m){if(KITS.cart){KITS.cart.traverse(o=>{if(o.isMesh&&o.userData.kitCut)o.geometry.dispose()});KITS.cart=null}
  try{KITS.orig&&KITS.orig.undo&&KITS.orig.undo(m)}catch(e){}KITS.mats=[]}};
// take over Silicon Oasis' registration (neighbourhoods_v20.js registers after this file)
{const _fp=fnPlace;fnPlace=function(loc,o){if(loc==='dubai_oasis'&&!o.kit){KITS.orig=o;_fp(loc,KITS.on?KITS.place:o);return}_fp(loc,o)}}
function kitSet(on){KITS.on=!!on;if(!KITS.orig)return;FNP.reg.dubai_oasis=on?KITS.place:KITS.orig;if(LOC==='dubai_oasis'){try{fnPlaceApply()}catch(e){dbgNote('kit',e)}}}
window.kitSet=kitSet;window.KITS=KITS;
