// ---------- v20: Damac Lagoons (outside), style B (Dec 2026) ----------
// With Look = Cartoon, dubai_damac loads models/damac_B.glb (Blender scene damac_B, tools/3d/kit/damac_B/p*.py) instead of
// dubai_damac_fn.glb (kept). Loaded after neighbourhoods_v20.js, whose fnPlace('dubai_damac') this one replaces; that file is unchanged.
// In the GLB, in GAME coordinates: dmB_g_<cell> the ground, dmB_mama_near/far Mama's house, P_<kind>_<lod> prototypes and
// dmB_inst (extras: {kind:[[x,z,rot,scale]]}). Everything repeated is instanced here with a LOD and a view-cone test per instance.
// Hidden while it is in: the old land, roads, street details, townhouses, umbrellas, bushes, Mama's old house, kit palms and lamps.
// Kept: the lagoon water, Mama's porch light, parked cars, traffic, people, mission things and all collision (blds is not touched).
const DMB={root:null,K:[],mats:[],night:-1,cam:new THREE.Vector3(1e9,0,1e9),dir:new THREE.Vector3(),near:null,far:null,foam:null,f:0,az:[-.93,-.37],el:36};
const DMB_LOD={// switch distances, then the distance where it stops being drawn
 housea:[19,62],houseb:[19,62],housec:[19,62],housed:[19,62],palm:[20,46,115],lamp:[20],parasol:[18],boug:[16],bush:[12,38],bushf:[12,38]};
const DMB_CULL={lamp:190,boug:170,bush:130,bushf:130,parasol:260,palm:520};
const DMB_GLOW={dmB_pane:[0,1.15],dmB_far:[0,1.1],dmB_glow:[.12,2.6]};
const DMB_WALL=['#fffaf0','#ffefe4','#fff5dc','#ffffff','#ffe8da','#ecf6f2','#fff1ec','#fff7e6','#fff1dc'];
const DMB_SHUT=['#1d7f8c','#2f6f9f','#4f8f5a','#1f5f86','#c9724a'];
// the shutters' marker colour (magenta) is replaced by the instance colour; every other vertex colour stays as painted
function dmbPaint(mt){mt.onBeforeCompile=sh=>{sh.vertexShader=sh.vertexShader.replace('#include <color_vertex>',`#include <color_vertex>
#if defined(USE_INSTANCING_COLOR) && defined(USE_COLOR_ALPHA)
 vColor.rgb=(color.r>.9&&color.g<.05&&color.b>.9)?instanceColor.rgb:color.rgb;
#elif defined(USE_INSTANCING_COLOR) && defined(USE_COLOR)
 vColor=(color.r>.9&&color.g<.05&&color.b>.9)?instanceColor.rgb:color.rgb;
#endif`)};mt.customProgramCacheKey=()=>'dmbPaint';mt.needsUpdate=true}
// large soft tone patches on the sand, so the tile does not repeat visibly across the desert
function dmbSand(mt){mt.onBeforeCompile=sh=>{
 sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vDmP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvDmP=(modelMatrix*vec4(transformed,1.)).xyz;');
 sh.fragmentShader=sh.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vDmP;
float dmH(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float dmN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(dmH(i),dmH(i+vec2(1,0)),f.x),mix(dmH(i+vec2(0,1)),dmH(i+vec2(1,1)),f.x),f.y);}`)
 .replace('#include <map_fragment>',`#include <map_fragment>
{vec2 q=vDmP.xz;float n=dmN(q/34.)*.5+dmN(q/9.)*.3+dmN(q/2.3)*.2;diffuseColor.rgb*=.80+.36*n;diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.04,.93,.82),smoothstep(.45,.8,dmN(q/17.+9.)));}`)};
 mt.customProgramCacheKey=()=>'dmbSand';mt.needsUpdate=true}
// wet sand: darker near the water, fading out over a wavy metre or two. aOff = metres from the shoreline, from DMC.rad
function dmbWet(mt){dmbSand(mt);const f=mt.onBeforeCompile;mt.onBeforeCompile=sh=>{f(sh);sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nattribute float aOff;varying float vOff;').replace('#include <begin_vertex>','#include <begin_vertex>\nvOff=aOff;');
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying float vOff;').replace('vec2 q=vDmP.xz;','vec2 q=vDmP.xz;float wet=1.-smoothstep(.2,2.3,vOff+(dmN(q*.55)-.5)*1.5+(dmN(q*2.1)-.5)*.4);diffuseColor.rgb*=mix(vec3(1.),vec3(.66,.60,.56),wet);')};
 mt.customProgramCacheKey=()=>'dmbWet'}
function dmbOff(c){const g=c.geometry;if(g.attributes.aOff||!DMC||!DMC.rad)return;const p=g.attributes.position,a=new Float32Array(p.count),v=new THREE.Vector3(),C=DMC.c;c.updateWorldMatrix(true,false);
 for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(c.matrixWorld);const x=v.x-C[0],z=v.z-C[1];a[i]=Math.hypot(x,z)-DMC.rad(Math.atan2(z,x))}g.setAttribute('aOff',new THREE.BufferAttribute(a,1))}
// foam: lacy bubbles that thin out, not a flat white ribbon
function dmbFoam(mt){dmbSand(mt);const f=mt.onBeforeCompile;mt.onBeforeCompile=sh=>{f(sh);sh.fragmentShader=sh.fragmentShader.replace(/\{vec2 q=vDmP\.xz;float n=[\s\S]*?\)\)\);\}/,
 '{vec2 q=vDmP.xz;float a=1.-abs(dmN(q*2.6)-.5)*2.,b=1.-abs(dmN(q*7.3+5.)-.5)*2.;diffuseColor.a*=clamp(smoothstep(.62,.95,a)*.9+smoothstep(.70,.98,b)*.8,0.,1.)*(.55+.45*dmN(q*.35));}')};
 mt.customProgramCacheKey=()=>'dmbFoam'}
function dmbHide(c){const t=c.userData.nbT;if(c.isLight||(typeof DMC!=='undefined'&&DMC&&c===DMC.wmesh))return false;
 if(nbPalm(c)||nbIsLamp(c)||c.name==='style_dubai_damac')return true;
 if(t==='placeDamac')return c.isMesh||c.name==='mama_house';
 return t==='after_start'||t==='after_roofDetail'||t==='streetV15'||t==='groundV16'}
function dmbPut(m){nbClear();NB.mats=[];DMB.root=m;DMB.K=[];DMB.mats=[];DMB.near=DMB.far=DMB.foam=null;const seen=new Set(),P={};let ins={};
 m.traverse(o=>{if(o.userData&&o.userData.inst)ins=JSON.parse(o.userData.inst)});
 const parts=o=>{const L=[];o.traverse(c=>{if(c.isMesh){L.push(c);if(!seen.has(c.material)){seen.add(c.material);DMB.mats.push(c.material)}}});return L};
 for(const o of m.children.slice()){const p=/^P_([a-z]+)_(\d)$/.exec(o.name);if(p){(P[p[1]]=P[p[1]]||[])[+p[2]]=parts(o);m.remove(o);continue}
  for(const c of parts(o)){if(/^dmB_g_/.test(o.name)){c.castShadow=false;if(c.material.name==='dmB_foam')DMB.foam=c;if(/_(wet)?sand$/.test(c.material.name)){dmbOff(c);c.userData.dmSand=1}}}
  if(o.name==='dmB_mama_near')DMB.near=o;if(o.name==='dmB_mama_far')DMB.far=o}
{const s=DMB.mats.find(x=>x.name==='dmB_sand');if(s)m.traverse(o=>{if(o.isMesh&&o.userData.dmSand)o.material=s})}// one sand: the shader does the wet part
 for(const mt of DMB.mats){const n=mt.name;if(!mt.userData.dmbTone){mt.userData.dmbTone=1;// colours were set under Blender's view transform: the game's sun is stronger
   mt.color.multiplyScalar(n==='dmB_paint'||n==='dmB_leaf'?.85:n==='dmB_foam'?.9:n==='dmB_far'?.78:n==='dmB_lawn'?1.12:n==='dmB_asphalt'?1.7:n==='dmB_plaster'||n==='dmB_hplaster'?.80:.74);
   if(/desert|sand/.test(n)){mt.color.multiply(new THREE.Color(.90,.98,1.16))}// less orange under the warm sun
   if(n==='dmB_pane'){mt.envMapIntensity=.6;mt.roughness=.2}
   if(n==='dmB_lawn')dtbLawn(mt);if(n==='dmB_paint')dmbPaint(mt);if(n==='dmB_desert')dmbSand(mt);if(n==='dmB_sand')dmbWet(mt);
   if(n==='dmB_foam'){mt.depthWrite=false;mt.polygonOffset=true;mt.polygonOffsetFactor=-9;dmbFoam(mt)}
   if(n==='dmB_asphalt')mt.color.multiply(new THREE.Color(2.3,1.72,1.0));
   if(mt.emissiveMap)mt.emissive.setRGB(1,.92,.8)}
  const g=DMB_GLOW[n];if(g)mt.emissiveIntensity=g[0]}
 if(P.boug&&P.bushf&&P.bushf[1])P.boug[1]=P.bushf[1].map(c=>{const o=new THREE.Mesh(c.geometry,c.material);o.scale.set(1.55,1.35,1.55);return o});// its own far shape looked like shards
 const q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0),wall=DMB_WALL.map(c=>new THREE.Color(c)),shut=DMB_SHUT.map(c=>new THREE.Color(c));
 for(const k in ins){const pr=P[k],S=ins[k];if(!pr)continue;const house=/^house/.test(k);
  const K={k,d:DMB_LOD[k]||[],cull:DMB_CULL[k]||1e9,r:house?9:k==='palm'?6:3,S,M:S.map(s=>new THREE.Matrix4().compose(new THREE.Vector3(s[0],0,s[1]),q.setFromAxisAngle(Y,s[2]),new THREE.Vector3(s[3],s[3],s[3]))),L:[]};
  if(house){const h=(s,a)=>Math.abs(Math.sin(s[0]*a+s[1]*78.233)*43758.5453)%1;K.w=S.map(s=>wall[Math.floor(h(s,12.9898)*wall.length)]);K.s=S.map(s=>shut[Math.floor(h(s,39.425)*shut.length)])}
  K.L=pr.map((ps,l)=>ps.map(c=>{c.updateWorldMatrix(true,false);const g=c.geometry.clone();g.applyMatrix4(c.matrixWorld);const im=new THREE.InstancedMesh(g,c.material,S.length);
   im.count=0;im.frustumCulled=false;im.receiveShadow=true;im.castShadow=l<(house?2:k==='palm'?3:1);im.userData.keepGeo=im.userData.phSkip=true;/* culled here, not by phone_v20.js */im.name='dmB_'+k+'_'+l;
   const n=c.material.name;im.userData.col=house?(n==='dmB_hplaster'||n==='dmB_far'?K.w:n==='dmB_paint'?K.s:null):null;
   if(im.userData.col)im.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(S.length*3).fill(1),3);m.add(im);return im}));
  DMB.K.push(K)}
 scene.onBeforeRender=(r,s,cam)=>{if(cam===camera&&DMB.root)dmbLod(false)};// also right when a cutscene cuts to another camera spot
 DMB.cam.set(1e9,0,1e9);DMB.night=-1;dmbTick();try{skyApply()}catch(e){}}
// which shape each instance gets, from the camera: refreshed when it has moved 1.5 m or turned a little (the cone has a margin for that)
const _dmV=new THREE.Vector3();
function dmbLod(force){const c=camera.position;camera.getWorldDirection(_dmV);
 const dx=c.x-DMB.cam.x,dz=c.z-DMB.cam.z;if(!force&&dx*dx+dz*dz+Math.abs(c.y-DMB.cam.y)<2.2&&_dmV.dot(DMB.dir)>.995)return;DMB.cam.copy(c);DMB.dir.copy(_dmV);
 const hv=camera.fov*Math.PI/360,half=Math.atan(Math.tan(hv)*Math.hypot(1,camera.aspect))+.14,fl=Math.hypot(_dmV.x,_dmV.z);
 const cone=fl>.35&&half<1.35,cs=Math.cos(Math.min(1.5,half/Math.max(fl,.6))),ux=_dmV.x/(fl||1),uz=_dmV.z/(fl||1),up=Math.max(0,c.y-12);
 for(const K of DMB.K){const n=K.L.map(()=>0),col=K.w;
  for(let i=0;i<K.S.length;i++){const s=K.S[i],x=s[0]-c.x,z=s[1]-c.z,d=Math.hypot(x,z,up);if(d>K.cull)continue;
   if(cone&&d>28+K.r){const h=Math.hypot(x,z);if(x*ux+z*uz<cs*h-K.r)continue}
   let l=0;while(l<K.d.length&&d>=K.d[l])l++;l=Math.min(l,K.L.length-1);
   for(const im of K.L[l]){im.setMatrixAt(n[l],K.M[i]);if(im.userData.col)im.setColorAt(n[l],im.userData.col[i])}n[l]++}
  K.L.forEach((L,l)=>{for(const im of L){im.count=n[l];im.visible=n[l]>0;im.instanceMatrix.clearUpdateRanges();im.instanceMatrix.addUpdateRange(0,n[l]*16);im.instanceMatrix.needsUpdate=true;if(im.instanceColor)im.instanceColor.needsUpdate=true}})}
 if(DMB.near&&DMB.far&&DMC&&DMC.mama){const b=Math.hypot(c.x-DMC.mama.x,c.z-DMC.mama.z,up)<55;DMB.near.visible=b;DMB.far.visible=!b}}
function dmbTick(){if(!DMB.root||FNP.root!==DMB.root)return;dmbLod(false);
 if(!((++DMB.f)%45))for(const c of cityGroup.children)if(c.visible&&c!==DMB.root&&(c.isInstancedMesh||c.name==='style_dubai_damac')&&dmbHide(c)){c.visible=false;FNP.hidden.push(c)}// kit sets that arrive late
 if(DMB.foam)DMB.foam.material.opacity=.50+.14*Math.sin(performance.now()/1000*.9);
 const n=night?1:0;if(n===DMB.night)return;DMB.night=n;
 dmbWater(n?.24:.05);// a mirror-smooth lagoon turned Mama's porch light into one blinding spot (a square after the bloom)
 for(const mt of DMB.mats){const g=DMB_GLOW[mt.name];if(g)mt.emissiveIntensity=g[n]}}
function dmbWater(r){if(typeof DMC!=='undefined'&&DMC&&DMC.wmesh)DMC.wmesh.material.roughness=r}
function dmbUndo(){dmbWater(.05);scene.onBeforeRender=()=>{};try{if(DMB.root)DMB.root.traverse(o=>{if(o.isInstancedMesh&&/^dmB_/.test(o.name)){o.geometry.dispose();o.dispose()}})}catch(e){dbgNote('damac B',e)}
 DMB.root=null;DMB.K=[];DMB.mats=[];DMB.near=DMB.far=DMB.foam=null;nbClear();setTimeout(()=>{try{skyApply()}catch(e){}},0)}
fnPlace('dubai_damac',{url:(typeof AS!=='undefined'&&AS.dmb)||'models/damac_B.glb',hide:dmbHide,put:dmbPut,undo:dmbUndo});
// Damac's own sun while it is in: over the lagoon, 36 degrees up, on the front of Mama's house
{const _sa=skyApply;let was=false;skyApply=function(){const on=!!(DMB.root&&FNP.root===DMB.root&&LOC==='dubai_damac');
  if(on!==was){was=on;SKY.envKey=''}if(!on)return _sa.apply(this,arguments);
  const p=SKYPRE[skyRegion()],a=p.az,e=p.el;p.az=DMB.az;p.el=DMB.el;try{return _sa.apply(this,arguments)}finally{p.az=a;p.el=e}}}
{const _lt=lookTick;lookTick=function(){_lt();if(DMB.root)try{dmbTick()}catch(e){dbgNote('damac B',e)}}}
