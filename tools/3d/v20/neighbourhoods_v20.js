// ---------- v20: the neighbourhoods in the Cartoon look (Silicon Oasis, Damac Lagoons, Yas Acres, Noya Plaza) ----------
// With Look = Cartoon each of these places swaps its generic OSM buildings, palms, lamps and crafted set for a Blender-built
// model (tools/3d/kit/style_<place>_fn.py -> models/<place>_fn.glb, in GAME coordinates, so it goes in at the origin).
// The cartoon buildings stand on the very same footprints the game uses for collision (blds), so walking, pathing,
// driving and the missions are untouched. Nothing is removed: hidden objects come back when the look is switched.
// Which objects to hide is decided by the build step that made them: every cityGroup child gets userData.nbT, the name
// of the builder function that added it ('after_X' = added by buildCity itself right after X returned).
const NB={mats:[],tagged:false};
// the cartoon GLBs are Draco-compressed (10x smaller): give the shared loader a decoder, and hold loads until it is ready
const NB_DRACO=import('three/addons/loaders/DRACOLoader.js').then(m=>{const d=new m.DRACOLoader();
  d.setDecoderPath('https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/libs/draco/gltf/');gl.setDRACOLoader(d)}).catch(e=>dbgNote('draco',e));
{const _l=gl.load.bind(gl);gl.load=function(){const a=arguments;NB_DRACO.then(()=>_l(...a))}}
{const st={last:'start'};const mark=t=>{for(const c of cityGroup.children)if(c.userData.nbT==null)c.userData.nbT=t};
 const W=(get,set,name)=>{const fn=get();if(typeof fn!=='function')return;set(function(){mark('after_'+st.last);const r=fn.apply(this,arguments);mark(name);st.last=name;return r})};
 W(()=>roofPrep,f=>roofPrep=f,'roofPrep');W(()=>placesPreV16,f=>placesPreV16=f,'placesPreV16');W(()=>oldPost,f=>oldPost=f,'oldPost');
 W(()=>roofDetail,f=>roofDetail=f,'roofDetail');W(()=>placeSO2,f=>placeSO2=f,'placeSO2');W(()=>placeDamac,f=>placeDamac=f,'placeDamac');
 W(()=>placeYas,f=>placeYas=f,'placeYas');W(()=>placesV16,f=>placesV16=f,'placesV16');W(()=>parkedCarsV16,f=>parkedCarsV16=f,'parkedCarsV16');
 W(()=>streetV15,f=>streetV15=f,'streetV15');W(()=>groundV16,f=>groundV16=f,'groundV16');
 const _b=buildCity;buildCity=function(){st.last='start';return _b.apply(this,arguments)};NB.tagged=true}
const nbGeo=(c,...gs)=>gs.some(g=>g&&c.geometry===g);
const nbPalm=c=>{try{return nbGeo(c,MATS.palm.trunk,MATS.palm.crown,MATS.tree.trunk,MATS.tree.crown)}catch(e){return false}};
const nbLampGeo=new Set();function nbIsLamp(c){if(!nbLampGeo.size&&ASSET.lamp)ASSET.lamp.traverse(o=>{if(o.isMesh)nbLampGeo.add(o.geometry)});return c.isMesh&&nbLampGeo.has(c.geometry)}
// night: windows glow warm, lamps and signs brighter (materials are found by name in the cartoon model)
const NB_GLOW={nb_glassW:[0,.9,0xffc678],nb_lamp:[.8,3.2],nb_sign:[1.2,2.6],nb_lobby:[.25,2.0],nb_cafeWarm:[.3,2.0]};
function nbNight(){for(const m of NB.mats){const g=NB_GLOW[m.name];if(!g)continue;if(g[2]!=null&&!m.userData.nbE){m.emissive.set(g[2]);m.userData.nbE=1}
  m.emissiveIntensity=night?g[1]:g[0];if(m.name==='nb_glassW'&&night)m.color.set(0xffe0a8)}}
function nbPut(m){NB.mats=[];const seen=new Set();m.traverse(o=>{if(!o.isMesh)return;const ms=Array.isArray(o.material)?o.material:[o.material];
  for(const x of ms){if(seen.has(x))continue;seen.add(x);if(x.name==='nb_glassW'&&!x.userData.nbC){x.userData.nbC=x.color.getHex()}NB.mats.push(x)}
  // glass and water: a little more mirror-like under the game's sky; transparent rails don't cast shadows
  for(const x of ms){if(/nb_(glass|water|pool)/.test(x.name)){x.envMapIntensity=1.4}if(x.name==='nb_rail'){o.castShadow=false}}});
 nbNight()}
{const _sn=setNight;setNight=function(on){_sn(on);try{if(FNP.root&&NB.mats.length)nbNight()}catch(e){dbgNote('cartoon night',e)}}}
// make sure glassW keeps its own colour by day after a night (we tint it warm at night)
{const _nn=nbNight;nbNight=function(){_nn();for(const m of NB.mats)if(m.name==='nb_glassW'&&m.userData.nbC!=null&&!night)m.color.setHex(m.userData.nbC)}}

// ---- Silicon Oasis: where the game starts ----
fnPlace('dubai_oasis',{url:'models/dubai_oasis_fn.glb',
 hide(c){const t=c.userData.nbT;if(c.isLight)return false;
  return t==='after_oldPost'||t==='roofDetail'||t==='after_roofDetail'||t==='placeSO2'},
 put(m){nbPut(m)},undo(m){}});

// ---- instanced places (Damac, Yas): the game's own instance lists, drawn with the cartoon shapes ----
// The old instanced meshes keep their full matrix list in the v17 LOD system (LODM.sets: S.M, S.n, S.C); read from there.
function nbOldList(im){const S=typeof LODM!=='undefined'&&LODM.sets.find(S=>S.im===im);
 if(S)return{M:S.M,n:S.n,C:S.C};const n=im.instanceMatrix.count;return{M:im.instanceMatrix.array.slice(0,n*16),n,C:im.instanceColor?im.instanceColor.array.slice(0,n*3):null}}
// the old set object's mesh-in-root matrix, so  place = instance * inverse(local)
function nbLocalOf(setRoot,geo){let L=null;setRoot.updateMatrixWorld(true);const inv=setRoot.matrixWorld.clone().invert();
 setRoot.traverse(o=>{if(!L&&o.isMesh&&o.geometry===geo)L=new THREE.Matrix4().multiplyMatrices(inv,o.matrixWorld)});return L||new THREE.Matrix4()}
// places (array of Matrix4) for every instance of an old set object (picks its mesh with the most instances)
function nbPlaces(setRoot,pred){if(!setRoot)return[];const geos=new Set();setRoot.traverse(o=>{if(o.isMesh)geos.add(o.geometry)});
 let best=null;for(const c of cityGroup.children){if(!c.isInstancedMesh||!geos.has(c.geometry)||(pred&&!pred(c)))continue;const l=nbOldList(c);if(!best||l.n>best.l.n)best={c,l}}
 if(!best)return[];const inv=nbLocalOf(setRoot,best.c.geometry).invert(),out=[];
 for(let i=0;i<best.l.n;i++){const m=new THREE.Matrix4().fromArray(best.l.M,i*16).multiply(inv);if(m.elements[13]>-100)out.push(m)}return out}
// matrices of an old instanced geometry (palms: MATS.palm.trunk), straight
function nbGeoPlaces(geo,pred){const out=[];for(const c of cityGroup.children){if(!c.isInstancedMesh||c.geometry!==geo||(pred&&!pred(c)))continue;const l=nbOldList(c);
  for(let i=0;i<l.n;i++){const m=new THREE.Matrix4().fromArray(l.M,i*16);if(m.elements[13]>-100)out.push(m)}}return out}
// draw a node of the cartoon model at every place; with a far node the near one is used within R metres of the camera
const NBI={sets:[],t:0,cam:new THREE.Vector3(1e9,0,1e9)};
function nbInstance(root,nearName,farName,places,o={}){const near=root.getObjectByName(nearName),far=farName&&root.getObjectByName(farName);if(!near||!places.length)return null;
 const mk=src=>{if(!src)return[];src.updateMatrixWorld(true);const inv=src.matrixWorld.clone().invert(),out=[];
   src.traverse(q=>{if(!q.isMesh)return;const im=new THREE.InstancedMesh(q.geometry,q.material,places.length);im.userData.local=new THREE.Matrix4().multiplyMatrices(inv,q.matrixWorld);
    im.castShadow=o.shadow!==false;im.receiveShadow=true;im.frustumCulled=false;im.userData.keepGeo=true;im.count=0;
    if(o.tint&&/thwall|ywall/.test(q.material.name))im.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(places.length*3),3);root.add(im);out.push(im)});src.visible=false;return out};
 const S={near:mk(near),far:mk(far),places,R:o.R||85,tint:o.tint,cur:null,pos:places.map(m=>new THREE.Vector3().setFromMatrixPosition(m))};
 S.cols=places.map((m,i)=>{const p=S.pos[i],h=Math.abs(Math.sin(p.x*12.9898+p.z*78.233)*43758.5453)%1;return new THREE.Color(o.tint?o.tint[Math.floor(h*o.tint.length)]:0xffffff)});
 NBI.sets.push(S);nbLayout(S,true);return S}
function nbLayout(S,force){const c=camera.position,R=S.far.length?S.R:1e9,_m=new THREE.Matrix4();const want=S.pos.map(p=>Math.hypot(p.x-c.x,p.z-c.z)<R);
 if(!force&&S.cur&&want.every((w,i)=>w===S.cur[i]))return;S.cur=want;
 for(const [list,flag] of [[S.near,true],[S.far,false]])for(const im of list){let k=0;for(let i=0;i<S.places.length;i++){if(want[i]!==flag)continue;
   _m.multiplyMatrices(S.places[i],im.userData.local);im.setMatrixAt(k,_m);if(im.instanceColor)im.setColorAt(k,S.cols[i]);k++}
  im.count=k;im.instanceMatrix.needsUpdate=true;if(im.instanceColor)im.instanceColor.needsUpdate=true}}
{const _lt=lookTick;lookTick=function(){_lt();if(!NBI.sets.length)return;if(!FNP.root){NBI.sets=[];return}
  const c=camera.position;if(Math.abs(c.x-NBI.cam.x)+Math.abs(c.z-NBI.cam.z)<6)return;NBI.cam.copy(c);for(const S of NBI.sets)try{nbLayout(S)}catch(e){dbgNote('cartoon lod',e);NBI.sets=[]}}}
function nbClear(){NBI.sets=[];NBI.cam.set(1e9,0,1e9)}

// ---- Damac Lagoons: Mama's lagoon. Townhouses, umbrellas, bougainvillea, palms and lamps where the game put them ----
const NB_THCOL=['#fff3dc','#ffe0cf','#ffeec4','#fff9f0','#ffd8b8','#e3f4ee','#ffe6dc','#fff0d0','#ffe9c8'];
fnPlace('dubai_damac',{url:'models/dubai_damac_fn.glb',
 hide(c){const t=c.userData.nbT;if(c.isLight)return false;if(t==='after_roofDetail')return true;
  if(t==='placeDamac'){if(c===(DMC&&DMC.wmesh))return false;if(c.isMesh&&!c.isInstancedMesh&&c.name!=='mama_house')return false;return true}return false},
 put(m){nbClear();nbPut(m);if(!DAM_SET||!DMC)return;
  for(const k of['th_a','th_b','th_c'])nbInstance(m,'nb'+k,'nb'+k+'_far',nbPlaces(DAM_SET.scene.getObjectByName(k)),{tint:NB_THCOL,R:80});
  nbInstance(m,'nbumb',null,nbPlaces(DAM_SET.scene.getObjectByName('umbrella')));
  nbInstance(m,'nbbush',null,nbPlaces(DAM_SET.scene.getObjectByName('bush')),{shadow:false});
  nbInstance(m,'nbpalm',null,nbGeoPlaces(MATS.palm.trunk));
  if(ASSET.lamp){const g=new Set();ASSET.lamp.traverse(o=>{if(o.isMesh)g.add(o.geometry)});let best=null;for(const c of cityGroup.children)if(c.isInstancedMesh&&g.has(c.geometry)){const l=nbOldList(c);if(!best||l.n>best.n)best={c,n:l.n}}
   if(best)nbInstance(m,'nblamp',null,nbPlaces(ASSET.lamp))}
  const mh=m.getObjectByName('nbmama');if(mh&&DMC.mama){mh.position.set(DMC.mama.x,0,DMC.mama.z);mh.rotation.y=DMC.mama.rot}nbPut(m)},
 undo(m){nbClear()}});

// ---- Yas Acres: Baba's street. Modern villas where the game put them, Baba's own villa, the few other buildings ----
const NB_YCOL=['#ffffff','#fff7ec','#f4f8ff','#fff3e6','#f6fff8','#fffaf0'];
function nbGeosOf(root){const s=new Set();if(root)root.traverse(o=>{if(o.isMesh)s.add(o.geometry)});return s}
fnPlace('abudhabi_yas',{url:'models/abudhabi_yas_fn.glb',
 hide(c){const t=c.userData.nbT;if(c.isLight)return false;if(t==='after_oldPost'||t==='after_roofDetail')return true;
  if(t==='placeYas'){if(c.name==='baba_villa')return true;if(!c.isInstancedMesh)return false;
   const g=nbGeosOf(BABA_SET&&BABA_SET.scene.getObjectByName('villa'));if(ASSET.table)ASSET.table.traverse(o=>{if(o.isMesh)g.add(o.geometry)});return g.has(c.geometry)}return false},
 put(m){nbClear();if(!BABA_SET||!YSC||!YSC.villa){nbPut(m);return}
  nbInstance(m,'nbyvilla','nbyvilla_far',nbPlaces(BABA_SET.scene.getObjectByName('villa')),{tint:NB_YCOL,R:90});
  nbInstance(m,'nbpalm',null,nbGeoPlaces(MATS.palm.trunk));
  if(ASSET.lamp)nbInstance(m,'nblamp',null,nbPlaces(ASSET.lamp));
  const b=m.getObjectByName('nbbaba');if(b){b.position.set(YSC.villa.x,0,YSC.villa.z);b.rotation.y=YSC.villa.rot}nbPut(m)},
 undo(m){nbClear()}});

// ---- Noya Plaza: family houses and low apartment blocks, all baked on the game's footprints ----
fnPlace('abudhabi_noya',{url:'models/abudhabi_noya_fn.glb',
 hide(c){const t=c.userData.nbT;if(c.isLight)return false;if(t==='after_oldPost'||t==='roofDetail'||t==='after_roofDetail')return true;
  if(t==='streetV15')return nbPalm(c)||nbIsLamp(c);return false},
 put(m){nbClear();nbPut(m)},undo(m){nbClear()}});
