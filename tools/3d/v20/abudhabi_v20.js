// ---------- v20: the Abu Dhabi places in the Cartoon look (Menu → Look = Cartoon) ----------
// Each place swaps the game's generated ground, buildings and street furniture for a Blender-built model in game
// coordinates (tools/3d/kit/style_abudhabi_<place>_fn.py -> models/abudhabi_<place>_fn.glb). The street furniture the
// game scattered (palms, benches, bins, lamps, planters, shrubs, bollards) is swapped one for one for the cartoon kit
// (tools/3d/kit/style_abudhabi_kit_fn.py -> models/abudhabi_kit_fn.glb) at the game's own matrices, so every solid stays
// exactly where its collision box is. Collision (blds), groundAt, lands, missions, people, cars and hearts are untouched.
// The sea stays the game's own water, re-toned to a bright glossy turquoise while the place is in.
const ADF={kit:null,kitLoading:false,kitWait:[],water:null,night:null,mats:null};
function adfKit(cb){if(ADF.kit)return cb(ADF.kit);ADF.kitWait.push(cb);if(ADF.kitLoading)return;ADF.kitLoading=true;
 gl.load(AS.adk||'models/abudhabi_kit_fn.glb',g=>{const K={};g.scene.updateMatrixWorld(true);
   for(const c of g.scene.children){if(!c.name||!c.name.startsWith('kit_'))continue;const inv=c.matrixWorld.clone().invert(),parts=[];
    c.traverse(o=>{if(o.isMesh){o.geometry.userData.keep=1;parts.push({geo:o.geometry,mat:o.material,name:o.material.name||'',local:new THREE.Matrix4().multiplyMatrices(inv,o.matrixWorld)})}});K[c.name.slice(4)]=parts}
   ADF.kit=K;ADF.kitLoading=false;for(const f of ADF.kitWait.splice(0))try{f(K)}catch(e){dbgNote('cartoon kit',e)}},undefined,e=>{ADF.kitLoading=false;console.warn('cartoon kit',e);dbgNote('cartoon kit',e)})}
// the game's street furniture: category -> list of world matrices (taken from the LOD sets, which keep every instance)
function adfCat(objs){if(!MATS||!STV)return{};const C=new Map(),add=(g,k)=>{if(g)C.set(g,k)},KG=(typeof KIT!=='undefined'&&KIT.g)||{};
 add(MATS.palm&&MATS.palm.trunk,'palm');add(MATS.tree&&MATS.tree.trunk,'palm');add(KG.bench_0,'bench');add(STV.benchW,'bench');add(KG.bin_0,'bin');add(STV.bin,'bin');
 add(KG.bollard_steel_0,'bollard');add(KG.bollard_iron_0,'bollard');add(STV.bollard,'bollard');add(STV.planter,'planter');add(STV.rplanter,'rplanter');add(STV.shrubGeo,'shrub');add(STV.hedgeGeo,'shrub');
 let lampG=null,lampInv=null;if(ASSET.lamp){ASSET.lamp.updateMatrixWorld(true);const inv=ASSET.lamp.matrixWorld.clone().invert();ASSET.lamp.traverse(o=>{if(o.isMesh&&!lampG){lampG=o.geometry;lampInv=new THREE.Matrix4().multiplyMatrices(inv,o.matrixWorld).invert()}});if(lampG)C.set(lampG,'lamp')}
 const out={},m=new THREE.Matrix4();
 for(const c of objs){if(!c.isInstancedMesh)continue;const k=C.get(c.geometry);if(!k)continue;const S=LODM.sets.find(s=>s.im===c),M=S?S.M:c.instanceMatrix.array,n=S?S.n:c.count;
  const L=out[k]||(out[k]=[]);for(let i=0;i<n;i++){m.fromArray(M,i*16);if(k==='lamp')m.multiply(lampInv);L.push(m.clone())}}
 return out}
// cartoon props at those matrices; palms get a lighter far version, everything is culled by distance (the game's LOD manager)
const ADF_FAR={palm:[50,230],bench:[110],bin:[80],lamp:[160],planter:[130],rplanter:[140],shrub:[90],bollard:[70]};
function adfProps(root,list){adfKit(K=>{if(FNP.root!==root)return;for(const k in list){const parts=K[k],ms=list[k];if(!parts||!ms.length)continue;const lo=k==='palm'?K.palm_lo:null,far=ADF_FAR[k]||[120];
  for(const p of parts){const n=ms.length,im=new THREE.InstancedMesh(p.geo,p.mat,n),t=new THREE.Matrix4();for(let i=0;i<n;i++)im.setMatrixAt(i,t.multiplyMatrices(ms[i],p.local));
   adfMat(p.mat);im.castShadow=k!=='shrub'&&k!=='bollard';im.receiveShadow=true;im.userData.keepGeo=true;im.userData.adf=1;root.add(im);
   if(lo){const q=lo.find(x=>x.name===p.name);if(q&&q.local.equals(p.local))lodManage(im,[q.geo],far,{cast1:1});else lodManage(im,[],[far[0]])}else lodManage(im,[],far)}}})}
// which of the game's own objects the cartoon model replaces: everything in the place except people, cars, hearts,
// quest markers and pickups, mission things (fnPlaceHide keeps those), the soft contact shadows and the grass tufts
function adfHide(c){if(hearts.includes(c)||traffic.includes(c)||pickups.includes(c)||markers.includes(c))return false;
 const mt=c.material;if(mt&&typeof KC!=='undefined'&&(mt===KC.pm||mt===KC.kmp||mt===KC.sh))return false;
 if(mt&&(mt===MATS.aoBlob||(GRD&&(mt===GRD.tuftMat||mt===GRD.flowerMat))))return false;
 if(c.isGroup||c.type==='Object3D'){let car=false;c.traverse(o=>{if(o.material&&typeof KC!=='undefined'&&(o.material===KC.pm||o.material===KC.kmp))car=true});if(car)return false}
 return true}
// ground layers lie a few cm apart: push them apart in depth too, so they never flicker in the distance
const ADF_LAYER={ad_lawn:0,ad_lawnS:1,ad_lawnD:1,ad_sand:2,ad_sandW:2,ad_paving:3,ad_pavingB:4,ad_pavingC:5,ad_asphalt:5,ad_pool:6,ad_track:6,ad_line:8,ad_trackR:7};
// plain toy materials: no sheen glow, only a little sky reflection (more on glass and water)
// the game lights a scene much harder than Blender's preview does: deepen the Blender colours (a power curve on the
// linear colour keeps them saturated instead of washing out to pastel under the Cartoon grade)
const ADF_K=1.6,ADF_KM={ad_sand:1.3,ad_sandW:1.3,ad_paving:1.35,ad_pavingB:1.35,ad_pavingC:1.35,ad_lawn:1.45,ad_lawnS:1.45,ad_lawnD:1.45,ad_pool:1.0};
function adfMat(mt){if(mt.userData.adf)return;mt.userData.adf=1;if('sheen' in mt)mt.sheen=0;
 if(mt.color&&!/lampglow|bulb/.test(mt.name)){const c=mt.color,k=ADF_KM[mt.name]||ADF_K;c.setRGB(c.r**k,c.g**k,c.b**k)}mt.envMapIntensity=/glass|pool|louvre_rib|gold|steel/.test(mt.name)?1:.3}
// a higher, whiter sun and a clear blue sky while an Abu Dhabi cartoon place is in (the gulf preset is a hazy golden hour)
const ADF_SKY={el:46,hor:[.62,.78,.96],zen:[.14,.38,.92],glow:[1.1,1.,.88],aer:.04,hk:.004,dens:.55,sunI:3.7,hemi:[0xcfe6ff,0xe0c49a,.85]};
function adfSky(on){const p=SKYPRE.gulf;if(on){if(!ADF.sky0){ADF.sky0={};for(const k in ADF_SKY)ADF.sky0[k]=p[k]}Object.assign(p,ADF_SKY)}else if(ADF.sky0){Object.assign(p,ADF.sky0);ADF.sky0=null}}
function adfPut(m,opt){const mats=new Set();adfSky(true);try{skyApply()}catch(e){}
 m.traverse(o=>{if(!o.isMesh)return;adfMat(o.material);const mt=o.material,L=ADF_LAYER[mt.name];if(L!=null){mt.polygonOffset=true;mt.polygonOffsetFactor=-L;mt.polygonOffsetUnits=-L*2;o.castShadow=false}
  if(/glass|lamp|bulb/.test(mt.name))mats.add(mt)});
 ADF.mats=[...mats];ADF.night=null;adfNight();
 // the sea: bright glossy turquoise, deeper blue further out
 if(typeof WSH!=='undefined'&&WSH.u&&!ADF.water){const u=WSH.u;ADF.water={deep:u.uDeep.value.clone(),shal:u.uShal.value.clone(),rough:water.material.roughness,env:water.material.envMapIntensity,col:water.material.color.clone()}}
 adfWater();
 adfProps(m,adfCat(FNP.hidden));
 if(opt&&opt.put)opt.put(m)}
function adfWater(){if(typeof WSH==='undefined'||!WSH.u||!ADF.water)return;const u=WSH.u,n=!!night;
 u.uDeep.value.set(n?0x0a2f5a:0x1584d6).convertSRGBToLinear();u.uShal.value.set(n?0x1d6a8a:0x3fe0e0).convertSRGBToLinear();water.material.roughness=.05;water.material.envMapIntensity=n?.6:1.15}
function adfUndo(m,opt){adfSky(false);try{skyApply()}catch(e){}if(ADF.water&&typeof WSH!=='undefined'&&WSH.u){WSH.u.uDeep.value.copy(ADF.water.deep);WSH.u.uShal.value.copy(ADF.water.shal);water.material.roughness=ADF.water.rough;water.material.envMapIntensity=ADF.water.env}
 ADF.water=null;ADF.mats=null;if(opt&&opt.undo)opt.undo(m)}
// night: windows and lanterns glow
function adfNight(){if(!ADF.mats)return;const n=!!night;if(ADF.night===n)return;ADF.night=n;
 for(const mt of ADF.mats){if(!mt.userData.e0){mt.userData.e0=mt.emissive?mt.emissive.clone():new THREE.Color(0);mt.userData.ei0=mt.emissiveIntensity}
  if(/glassA/.test(mt.name)){mt.emissive.set(n?0xffc878:0x000000);mt.emissiveIntensity=n?1.1:0}
  else if(/glassB/.test(mt.name)){mt.emissive.set(n?0x203050:0x000000);mt.emissiveIntensity=n?.6:0}
  else{mt.emissiveIntensity=(mt.userData.ei0||1)*(n?2.2:1)}}}
{const _lt=lookTick;lookTick=function(){_lt();if(FNP.root&&ADF.mats){adfNight();adfWater()}}}
function adfPlace(loc,url,opt){fnPlace(loc,{url,hide:adfHide,put:m=>adfPut(m,opt),undo:m=>adfUndo(m,opt)})}
// ---- Hudayriyat: the food-truck court and cycle track follow the mission's runtime plan; cartoon food trucks ----
const ADH={court:null,track:null,trk:null,key:''};
const ADH_DEF={c:[-92.07,-108.97],tc:[-127.54,-120.79],a:[-.3162,.9487]};// where TK.plan usually lands on this map
function adhPut(m){const g={court:new THREE.Group(),track:new THREE.Group()},T={};
 for(const c of m.children.slice()){const pre=(c.name||'').split('_')[0];
  if(pre==='court'||pre==='track')g[pre].add(c);
  else if(pre==='truck'||pre==='twheel'||/^ttop\d$/.test(pre)){(T[pre]||(T[pre]=[])).push(c);m.remove(c)}}
 m.add(g.court,g.track);ADH.court=g.court;ADH.track=g.track;ADH.trk=T;ADH.key='';adhPlace();for(const t of TK.trucks||[])adhTruck(t.g,t.i)}
function adhUndo(){ADH.court=ADH.track=null;ADH.key=''}
function adhPlace(){if(!ADH.court)return;const p=TK.live&&TK.plan&&LOC===TK_LOC?TK.plan:null,c=p?p.c:ADH_DEF.c,tc=p?p.track.c:ADH_DEF.tc,a=p?p.a:ADH_DEF.a,k=c.join()+tc.join()+a.join();if(k===ADH.key)return;ADH.key=k;
 ADH.court.position.set(c[0],0,c[1]);ADH.track.position.set(tc[0],0,tc[1]);ADH.track.rotation.y=Math.atan2(a[0],a[1])}
{const _lt=lookTick;lookTick=function(){_lt();if(ADH.court&&FNP.loc===TK_LOC)adhPlace()}}
// the mission's trucks: the box bodies step aside for the Blender truck (the name sign, the cook and the serving zone stay)
function adhTruck(g,i){const T=ADH.trk;if(!T||!T.truck||!FN.on||FNP.loc!==TK_LOC||g.userData.adh)return;g.userData.adh=1;const u=g.userData,[,c1,c2]=TK_TRUCKS[i],keep=new Set([u.cook,u.zone]);
 for(const c of g.children){if(keep.has(c))continue;if(c.isMesh&&c.material&&c.material.map)continue;c.visible=false}
 const mats={};const cl=o=>{const k=o.clone(true);k.traverse(q=>{if(!q.isMesh)return;q.castShadow=true;q.receiveShadow=true;q.userData.keepGeo=true;const n=q.material.name;
   if(n==='ad_trk_c1'||n==='ad_trk_c2'){q.material=mats[n]||(mats[n]=q.material.clone());q.material.color.set(n==='ad_trk_c1'?c1:c2)}});return k};
 for(const o of T.truck)g.add(cl(o));for(const o of(T['ttop'+i]||[]))g.add(cl(o));
 u.wheels=[];for(const sx of[-1,1])for(const sz of[-1.55,1.95]){const w=new THREE.Group();w.position.set(sx*.95,.42,sz);for(const o of T.twheel)w.add(cl(o));g.add(w);u.wheels.push(w)}}
{const _tt=tkTruck;tkTruck=function(i){const g=_tt(i);try{adhTruck(g,i)}catch(e){dbgNote('cartoon truck',e)}return g}}
adfPlace('abudhabi_hudayriyat','models/abudhabi_hudayriyat_fn.glb',{put:adhPut,undo:adhUndo});
