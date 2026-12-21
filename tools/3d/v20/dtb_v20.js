// ---------- v20: Downtown Dubai, style B (21 Dec 2026) ----------
// With Look = Cartoon, dubai_downtown now loads models/downtown_B.glb (Blender scene downtown_B, kit/downtown_B/p*.py,
// exported by p9_export.py) instead of downtown_fn.glb. Loaded after downtown_v20.js and reuses its lake, water and
// night-reflection code (dtfnTick). In the GLB, in GAME coordinates:
//   dtB_static        the town, one primitive per material (ground, quays, mall, entrance, kiosk, souk, west arm, city)
//   dtB_burj_near/far the Burj, switched by distance
//   P_<kind>_<lod>    one prototype per repeated prop and LOD (palms, planters, bushes, beds, pots, rails, benches, bins,
//                     lamps); the spots are in the extras of node dtB_inst: {kind:{d:[lod distances],s:[[x,y,z,a,sx,sy,sz]]}}
// Props are instanced here with a LOD per instance (from the camera, refreshed as it moves).
// Hidden while it is in: the old city (dtfnHide), the old street and roof palms, the old café sets and pots by the kiosk,
// the dt set (entrance, kiosk, rails, benches). Kept: road lamps, parked cars, traffic, people, hearts, the fountain, lights,
// every mission thing. Collision: the palms' old 0.7 m solids are swapped for solids at the new spots, plus the planters,
// flower beds and pots (all restored when the look changes back). Sun: from the west-south-west while it is in, so the mall
// entrance and the souk's lake front are in sunlight. Night: facade window maps, LEDs, lamps, the mall letters,
// the roof domes and skylights; the Burj beacon blinks.
const DTB={root:null,kinds:{},cam:new THREE.Vector3(1e9,0,1e9),k:0,near:null,far:null,mats:[],night:-1,palm0:null,az:[-.93,.37],el:28};
const DTB_GLOW={// material -> [day, night] emissive strength
 dtB_towerglass:[0,1.25],dtB_towerstone:[0,1.2],dtB_midwall:[0,1.2],dtB_oldtown:[0,1.1],dtB_shopfront:[.06,1.35],dtB_shopwin:[.06,1.35],
 dtB_soukshop:[.12,1.3],dtB_mallglass:[0,.75],dtB_burjglass:[0,.45],
 dtB_lampglow:[.15,3.2],dtB_signgold:[0,1.8],dtB_domeglass:[0,.38],dtB_led:[.35,3],dtB_burjled:[0,3],dtB_litpanel:[.35,1.6],dtB_lobby:[.1,1.1]};
// glass facades keep their bright day colour under the night sky (a blue and white checkerboard): darker at night
const DTB_NIGHTDIM={dtB_towerglass:.35,dtB_burjglass:.3,dtB_mallglass:.45,dtB_shopwin:.6};
// night window maps span K x K day tiles (kit/downtown_B/p10_night.py) so the lit pattern does not repeat every tile
const DTB_NIGHTK={dtB_towerglass:4,dtB_towerstone:4,dtB_midwall:4,dtB_burjglass:8};
// lawns: the 512 px grass tile is almost one flat colour and the sun clipped it; add world-space patches, dry spots,
// 2.5 m mowing stripes and fine detail near the camera
function dtbLawn(mt){mt.onBeforeCompile=sh=>{
 sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vLwP;')
  .replace('#include <begin_vertex>','#include <begin_vertex>\nvLwP=(modelMatrix*vec4(transformed,1.)).xyz;');
 sh.fragmentShader=sh.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vLwP;
float lwH(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}// no sin(): phones lose precision
float lwN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(lwH(i),lwH(i+vec2(1,0)),f.x),mix(lwH(i+vec2(0,1)),lwH(i+vec2(1,1)),f.x),f.y);}`)
  .replace('#include <map_fragment>',`#include <map_fragment>
{vec2 q=vLwP.xz;float n=lwN(q/22.)*.55+lwN(q/6.)*.3+lwN(q/1.6)*.15;
 float st=smoothstep(-.12,.12,sin((q.x*.866+q.y*.5)*1.2566));
 float fw=length(fwidth(q));// fine detail fades out with distance (no shimmer)
 float d=(lwN(q/.45)-.5)*.30*(1.-smoothstep(.04,.25,fw))+(lwN(q*vec2(9.,2.6))-.5)*.22*(1.-smoothstep(.02,.12,fw));
 vec3 c=diffuseColor.rgb*(.36+.52*n)*(.86+.22*st)*(1.+d);// darker base: the sun clipped the old green flat
 c=mix(c,c*vec3(1.55,1.22,.45),smoothstep(.5,.8,lwN(q/10.+17.))*.8);
 diffuseColor.rgb=c;}`)};
 mt.customProgramCacheKey=()=>'dtbLawn';mt.needsUpdate=true}
function dtbIsPalm(g){const P=MATS&&MATS.palm;return !!P&&(g===P.trunk||g===P.crown)}
// an old kit tree or pole set (instanced) whose copies stand where the B town has its own palm or lamp: drawn twice.
// Checked once per mesh, only after the B props are known (a 21 Dec count: 330 palms and 95 poles, ~45k triangles).
function dtbDupKit(c){const u=c.userData;if(u.dtbDup!==undefined)return u.dtbDup;
 const mn=Array.isArray(c.material)?'':(c.material&&c.material.name)||'';if(!/^Kit(Leaf|Mat)$/.test(mn))return false;
 const P=DTB.kinds&&DTB.kinds.palm,L=DTB.kinds&&DTB.kinds.lamp;if(!P||!c.count)return false;
 const g=c.geometry;if(!g.boundingBox)g.computeBoundingBox();if(g.boundingBox.max.y-g.boundingBox.min.y<3)return u.dtbDup=false;// cars stay
 const M=new THREE.Matrix4(),v=new THREE.Vector3(),pts=[];for(const K of [P,L])if(K)for(let i=0;i<K.x.length;i++)pts.push(K.x[i],K.z[i]);
 c.updateWorldMatrix(true,false);let hit=0;
 for(let i=0;i<c.count;i++){c.getMatrixAt(i,M);v.setFromMatrixPosition(M).applyMatrix4(c.matrixWorld);
  for(let j=0;j<pts.length;j+=2){const dx=pts[j]-v.x,dz=pts[j+1]-v.z;if(dx*dx+dz*dz<16){hit++;break}}}
 return u.dtbDup=hit>=.8*c.count}
function dtbHide(c){const u=c.userData||{},g0=u.fn0?u.fn0.g:c.geometry,m0=u.fn0?u.fn0.m:c.material;
 if(c.isMesh&&dtbIsPalm(g0))return true;// street palms and roof palms: ours are at the same spots
 const mn=Array.isArray(m0)?m0.map(x=>x&&x.name||'').join(' '):(m0&&m0.name||'');
 if(/outdoor_table_chair|potted_plant/.test(mn))return true;// café sets and kiosk pots: modelled in the GLB
 if(u.euTag==='roofDetail')return true;
 if(c.isInstancedMesh&&dtbDupKit(c))return true;// old kit palms and poles standing on our own palms and lamps
 return dtfnHide(c)}
function dtbParts(o){const L=[];o.traverse(c=>{if(c.isMesh)L.push(c)});return L}
function dtbPut(m){DTB.root=m;DTB.kinds={};DTB.mats=[];const seen=new Set(),protos={};let ins={};
 m.traverse(o=>{if(o.userData&&o.userData.inst)try{ins=JSON.parse(o.userData.inst)}catch(e){dbgNote('downtown B',e)}});
 for(const k of ['bush','bushf'])if(ins[k])ins[k].d=[25,120];// the 15-tri far bush popped in at 60 m; bushes are cheap
 for(const o of m.children.slice()){const p=/^P_([a-z]+)_(\d)$/.exec(o.name);if(p){(protos[p[1]]=protos[p[1]]||[])[+p[2]]=o;m.remove(o)}
  if(o.name==='dtB_burj_near')DTB.near=o;if(o.name==='dtB_burj_far')DTB.far=o}
 m.traverse(o=>{if(!o.isMesh)return;const mt=o.material;if(!seen.has(mt)){seen.add(mt);DTB.mats.push(mt)}
  if(/paving|promenade|asphalt|lawn|roadpaint|kerb|quay|coping|marble|poolwater/.test(mt.name))o.castShadow=false});
 for(const k in protos)for(const p of protos[k])if(p)for(const c of dtbParts(p))if(!seen.has(c.material)){seen.add(c.material);DTB.mats.push(c.material)}
 for(const mt of DTB.mats){const n=mt.name;
  // the colours were set under Blender's view transform; the game's tone mapping and stronger sun blow pale stone out:
  // image tiles x.72, plain colours down to a luminance of .5 at most, metals and vertex colours (palms, bushes) kept near
  if(mt.color&&!mt.userData.dtbTone){mt.userData.dtbTone=1;const c=mt.color,l=Math.max(.2126*c.r+.7152*c.g+.0722*c.b,1e-3);
   c.multiplyScalar(mt.metalness>.5?1:mt.vertexColors?.85:mt.map?.72:Math.min(1,.5/l))}
  if(mt.clearcoat>0)mt.clearcoatRoughness=Math.max(mt.clearcoatRoughness||0,.35);
  if(mt.transparent){mt.depthWrite=false}
  if(/glass|shopwin|poolwater/.test(n))mt.envMapIntensity=.8;
  if(mt.emissiveMap)mt.emissive.setRGB(1,1,1);
  const nk=DTB_NIGHTK[n];if(nk&&mt.emissiveMap){const t=mt.emissiveMap;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(1/nk,1/nk);t.needsUpdate=true}
  if(n==='dtB_lawn')dtbLawn(mt);
  const g=DTB_GLOW[n];if(g)mt.emissiveIntensity=g[0]}
 // instanced props: one InstancedMesh per kind, LOD and part; counts set by dtbLod()
 const q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0);
 for(const k in ins){const P=protos[k];if(!P)continue;const S=ins[k].s,K={d:ins[k].d,M:[],x:[],z:[],ims:[]};
  for(const s of S){K.M.push(new THREE.Matrix4().compose(new THREE.Vector3(s[0],s[1],s[2]),q.setFromAxisAngle(Y,s[3]),new THREE.Vector3(s[4],s[5],s[6])));K.x.push(s[0]);K.z.push(s[2])}
  for(let l=0;l<P.length;l++){const parts=P[l]?dtbParts(P[l]):[];K.ims[l]=parts.map(c=>{c.updateWorldMatrix(true,false);const g=c.geometry.clone();g.applyMatrix4(c.matrixWorld);
    const im=new THREE.InstancedMesh(g,c.material,S.length);im.count=0;im.frustumCulled=false;im.castShadow=l<2&&!c.material.transparent;im.receiveShadow=true;
    im.userData.keepGeo=true;im.name='dtB_'+k+'_'+l;m.add(im);return im})}
  DTB.kinds[k]=K}
 DTB.cam.set(1e9,0,1e9);dtbLod(true);
 // lake, water colour, fountain glow and night reflections: the same as the earlier Cartoon Downtown
 DTFN.root=m;DTFN.mats=[];DTFN.protos={};DTFN.railsDone=true;
 try{if(water&&water.material){const wm=water.material;DTFN.water={c:wm.color.getHex(),e:wm.envMapIntensity,n:wm.normalScale?wm.normalScale.clone():null}}}catch(e){}
 dtfnLake(m);
 dtbSolids(ins,true);
 DTB.night=-1;dtbTick();try{skyApply()}catch(e){}}
// per-instance LOD from the camera; refreshed when the camera has moved 2 m (or every 30 frames)
function dtbLod(force){const c=camera.position,dx=c.x-DTB.cam.x,dz=c.z-DTB.cam.z;if(!force&&dx*dx+dz*dz<4&&(DTB.k++%30))return;DTB.cam.copy(c);
 for(const k in DTB.kinds){const K=DTB.kinds[k],n=K.ims.map(()=>0);
  for(let i=0;i<K.M.length;i++){const d=Math.hypot(K.x[i]-c.x,K.z[i]-c.z);let l=0;while(l<K.d.length&&d>=K.d[l])l++;l=Math.min(l,K.ims.length-1);
   for(const im of K.ims[l])im.setMatrixAt(n[l],K.M[i]);n[l]++}
  K.ims.forEach((L,l)=>{for(const im of L){im.count=n[l];im.visible=n[l]>0;im.instanceMatrix.needsUpdate=true}})}
 if(DTB.near&&DTB.far&&typeof DTC!=='undefined'&&DTC&&DTC.burj){const b=Math.hypot(c.x-DTC.burj[0],c.z-DTC.burj[1])<650;DTB.near.visible=b;DTB.far.visible=!b}}
// solids: planters (r .9), flower beds (r 1.5), pots (.35), palms not in a planter (.35, as before); the old palm solids go
function dtbSolids(ins,on){for(let i=blds.length-1;i>=0;i--)if(blds[i].dtb)blds.splice(i,1);
 if(!on){if(DTB.palm0){for(const b of DTB.palm0)blds.push(b);DTB.palm0=null}return}
 if(!DTB.palm0){DTB.palm0=[];for(let i=blds.length-1;i>=0;i--){const b=blds[i],q=b.bb;if(b.h===8&&q&&Math.abs(q[2]-q[0]-.7)<.01&&Math.abs(q[3]-q[1]-.7)<.01){DTB.palm0.push(b);blds.splice(i,1)}}}
 const add=(x,z,r,n,h)=>{const p=[];if(n)for(let i=0;i<n;i++){const a=i/n*Math.PI*2;p.push([x+Math.cos(a)*r,z+Math.sin(a)*r])}else p.push([x-r,z-r],[x+r,z-r],[x+r,z+r],[x-r,z+r]);
  blds.push({r:p,bb:[x-r,z-r,x+r,z+r],h,dtb:1})};
 const S=k=>(ins[k]&&ins[k].s)||[],pl=S('planter');
 for(const s of pl)add(s[0],s[2],.9,8,1);for(const s of S('bedbase'))add(s[0],s[2],1.5,10,.6);for(const s of S('potbase'))add(s[0],s[2],.35,0,1);
 for(const s of S('palm'))if(!pl.some(p=>Math.hypot(p[0]-s[0],p[2]-s[2])<.6))add(s[0],s[2],.35,0,8)}
function dtbTick(){if(!DTB.root||FNP.root!==DTB.root)return;dtbLod(false);
 // the dt set and the café can arrive after the city: hide them when they do
 if(!((DTB.f=(DTB.f||0)+1)%45))scene.traverse(o=>{if(o.isInstancedMesh&&o.visible&&o.userData.dtbDup!==false&&dtbDupKit(o)){o.visible=false;FNP.hidden.push(o)}});// kit sets sit deeper than cityGroup's children
 if(!(DTB.f%45))for(const c of cityGroup.children){if(!c.visible||c===DTB.root)continue;const mn=c.material&&c.material.name||'';
  if((c.isInstancedMesh&&/^DT_/.test(mn))||/^dt_/.test(c.name||'')||dtbHide(c)&&!(DTFN.built&&DTFN.built.has(c))){c.visible=false;FNP.hidden.push(c)}}
 const n=night?1:0,t=performance.now()/1000;
 for(const mt of DTB.mats)if(mt.name==='dtB_beacon')mt.emissiveIntensity=(n?4:2)*(Math.sin(t*3.2)>.55?1:.08);
 if(n===DTB.night)return;DTB.night=n;
 for(const mt of DTB.mats){const g=DTB_GLOW[mt.name];if(g)mt.emissiveIntensity=g[n];const k=DTB_NIGHTDIM[mt.name];
  if(k){if(!mt.userData.cday)mt.userData.cday=mt.color.clone();mt.color.copy(mt.userData.cday);if(n)mt.color.multiplyScalar(k);
   if(mt.userData.env0===undefined)mt.userData.env0=mt.envMapIntensity;mt.envMapIntensity=mt.userData.env0*(n?.35:1)}}}
function dtbUndo(){dtbSolids(null,false);
 // dtbPut clones prop geometry into InstancedMeshes and dtfnLake builds glow/reflection planes on every put: free them
 // (keepGeo keeps clearCity off them), or each Look toggle / return trip leaks a full set of GPU buffers
 try{if(DTB.root)DTB.root.traverse(o=>{if(o.isInstancedMesh&&/^dtB_/.test(o.name)){o.geometry.dispose();o.dispose()}});
  for(const im of [DTFN.glow,DTFN.refl])if(im){im.geometry.dispose();im.material.dispose();im.dispose&&im.dispose()}}catch(e){dbgNote('downtown B',e)}
 dtfnUndo();DTB.root=null;DTB.kinds={};DTB.mats=[];DTB.near=DTB.far=null;setTimeout(()=>{try{skyApply()}catch(e){}},0)}
// the lake part of dtfnPut, shared
function dtfnLake(m){
 try{if(LOC==='dubai_downtown'&&typeof DTF!=='undefined'&&DTF&&DTF.J){const J=DTF.J.filter((j,i)=>i%2===0);
   const gm=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{uA:{value:0}},
    vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}',
    fragmentShader:'uniform float uA;varying vec2 vUv;void main(){float d=length(vUv-.5)*2.;float a=pow(max(0.,1.-d),2.)*uA;gl_FragColor=vec4(vec3(.55,.85,1.)*a,a);}'});
   const im=new THREE.InstancedMesh(new THREE.PlaneGeometry(1,1).rotateX(-Math.PI/2),gm,J.length);const M=new THREE.Matrix4();
   J.forEach((j,i)=>{const s=j.big?16:10;M.makeScale(s,1,s);M.setPosition(j.x,-.66,j.z);im.setMatrixAt(i,M)});im.frustumCulled=false;im.renderOrder=2;im.userData.keepGeo=true;
   m.add(im);DTFN.glow=im}}catch(e){dbgNote('cartoon lake',e)}
 try{const pts=((typeof DTC!=='undefined'&&DTC&&DTC.shore)||[]).filter((p,i)=>i%3===0);if(pts.length){
   const U={uA:{value:0},uT:{value:0}};
   const rm=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:U,
    vertexShader:'varying vec2 vUv;varying float vS;void main(){vUv=uv;vS=instanceMatrix[3][0]*.37+instanceMatrix[3][2]*.71;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}',
    fragmentShader:'uniform float uA;uniform float uT;varying vec2 vUv;varying float vS;void main(){float along=1.-vUv.y;float across=abs(vUv.x-.5)*2.;'+
     'float w=.5+.5*sin(along*38.+uT*3.+vS)*sin(along*13.-uT*2.1+vS*1.7);float a=uA*(1.-along)*(1.-along)*(1.-across*across)*(.35+.65*w);gl_FragColor=vec4(vec3(1.,.78,.45)*a,a);}'});
   const g=new THREE.PlaneGeometry(1,1).rotateX(-Math.PI/2).translate(0,0,.5);const im=new THREE.InstancedMesh(g,rm,pts.length),M=new THREE.Matrix4(),q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0);
   pts.forEach((p,i)=>{q.setFromAxisAngle(Y,Math.atan2(p.nx,p.nz));M.compose(new THREE.Vector3(p.x+p.nx*.6,-.64,p.z+p.nz*.6),q,new THREE.Vector3(3.2,1,11));im.setMatrixAt(i,M)});
   im.frustumCulled=false;im.renderOrder=2;im.userData.keepGeo=true;m.add(im);DTFN.refl=im}}catch(e){dbgNote('cartoon lake',e)}}
fnPlace('dubai_downtown',{url:(typeof AS!=='undefined'&&AS.dtb)||'models/downtown_B.glb',hide:dtbHide,put:dtbPut,undo:dtbUndo});
// Downtown's own sun while the B town is in: west-south-west, 28 degrees up (at the gulf's 17 the opening view, which
// looks west over the lake, had the sun and its glare on the water in the middle of the frame)
{const _sa=skyApply;let was=false;skyApply=function(){const on=!!(DTB.root&&FNP.root===DTB.root&&LOC==='dubai_downtown');
  if(on!==was){was=on;SKY.envKey=''}// reflections are cached per region: rebuild them when the Downtown sun comes or goes
  if(!on)return _sa.apply(this,arguments);
  const p=SKYPRE[skyRegion()];const keep=p.az,kel=p.el;p.az=DTB.az;p.el=DTB.el;try{return _sa.apply(this,arguments)}finally{p.az=keep;p.el=kel}}}
{const _lt=lookTick;lookTick=function(){_lt();if(DTB.root)try{dtbTick()}catch(e){dbgNote('downtown B',e)}}}
