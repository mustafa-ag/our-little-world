// ---------- v20 (europe): Westminster, West End, Amman, Frankfurt and Oadby in the Cartoon look ----------
// With Look = Cartoon each of these places swaps in its own Blender-built model (tools/3d/kit/style_<place>_fn.py ->
// models/<place>_fn.glb, game coordinates, added at the origin). The cartoon buildings stand on exactly the footprints the
// game uses for collision (blds), so walking, driving, Moomoo's pathing and the missions are unchanged.
// Repeated parts (windows, doors, chimneys, pinnacles, balusters, lamps) come in as GPU instances (EXT_mesh_gpu_instancing).
// What gets hidden: the textured building shells (MATS.facades/shop/roof), and whatever the old dressing functions added
// (tagged here as they run: cornices, roof details, slate roofs, each place's crafted set). Ground, roads, the Thames,
// street lamps, benches, cars, people, hearts and mission things stay.
const EU={tag:null,mats:null};
// tag what each dressing function adds to cityGroup, so hide() can pick exactly those
function euWrap(f,tag){if(typeof f!=='function')return f;
 return function(){const n0=cityGroup.children.length;const r=f.apply(this,arguments);
  for(let i=n0;i<cityGroup.children.length;i++){const c=cityGroup.children[i];if(!c.userData.euTag)c.userData.euTag=tag}return r}}
oldPost=euWrap(oldPost,'oldPost');roofDetail=euWrap(roofDetail,'roofDetail');ukRoofs=euWrap(ukRoofs,'ukRoofs');
placeLondon=euWrap(placeLondon,'placeLondon');placeAmman=euWrap(placeAmman,'placeAmman');placeFra=euWrap(placeFra,'placeFra');
placeOadby=euWrap(placeOadby,'placeOadby');placesV16=euWrap(placesV16,'placesV16');
function euShell(c){if(!MATS||!c.isMesh||c.isInstancedMesh)return false;const m=c.material;
 return MATS.facades.includes(m)||m===MATS.shop||m===MATS.roof||(Array.isArray(m)&&m.some(x=>MATS.facades.includes(x)))}
// night: lit windows, clock dials, lamp globes glow; by day only a hint
function euNight(){const r=FNP.root;if(!r||!['london_westminster','london_westend','amman','germany','leicester'].includes(FNP.loc))return;const on=!!night;
 r.traverse(o=>{if(!o.isMesh)return;const m=o.material,n=m&&m.name||'';
  if(/glassLit$/.test(n)){m.emissive.setRGB(1,.78,.45);m.emissiveIntensity=on?1.25:0}
  else if(/_dial$/.test(n)){m.emissive.setRGB(1,.95,.8);m.emissiveIntensity=on?1.6:.12}
  else if(/_lampG$/.test(n)){m.emissive.setRGB(1,.9,.65);m.emissiveIntensity=on?3:.35}
  else if(/_pod$/.test(n)){m.emissive.setRGB(.55,.8,1);m.emissiveIntensity=on?.8:0}
  else if(/^amman_(fBlack|fWhite|fGreen|fRed)$/.test(n)){}
  else if(/_(goth|gothL|gothD)$/.test(n)){m.emissive.setRGB(1,.72,.38);m.emissiveIntensity=on?.16:0}})}// the Palace floodlit at night
{const _sn=setNight;setNight=function(on){_sn(on);try{euNight()}catch(e){dbgNote('cartoon night',e)}}}
// shared put(): no shadows from the small instanced parts (cheap on a phone), glass a little glossier, night state
// detail tiles: windows, frames, merlons… come in 200 m tiles ('P_win@i_j'); tiles far from the camera are hidden (the
// glass panes stay, so far buildings still read as windowed). Keeps a phone's triangle count sane.
const EU_TILE=200,EU_FAR=170;
function euTiles(m){EU.tiles=[];m.traverse(o=>{const k=/@(-?\d+)_(-?\d+)$/.exec(o.name||'');if(k&&o.isInstancedMesh)EU.tiles.push({o,x0:+k[1]*EU_TILE,z0:+k[2]*EU_TILE})});EU.tk=0}
function euTilesTick(){if(!EU.tiles||!EU.tiles.length||!FNP.root)return;if((EU.tk++)%8)return;const c=camera.position;
 for(const t of EU.tiles){const dx=Math.max(t.x0-c.x,0,c.x-t.x0-EU_TILE),dz=Math.max(t.z0-c.z,0,c.z-t.z0-EU_TILE);t.o.visible=Math.hypot(dx,dz)<EU_FAR}}
{const _lt=lookTick;lookTick=function(){_lt();try{euTilesTick()}catch(e){}}}
function euPut(m){euTiles(m);m.traverse(o=>{if(!o.isMesh)return;const n=o.material&&o.material.name||'';
  if(o.isInstancedMesh&&!/(chim|lamp|rail|butt|pinn)/.test((o.name||'')+' '+(o.geometry.name||'')))o.castShadow=false;
  if(/glass|_pod$/.test(n)){o.material.envMapIntensity=.8}});
 euNight()}

// glossy cartoon water (the Thames, the Main, the Oadby brook): colours and shine while the place is in, restored after
function euWater(on,deep,shal){if(typeof WSH==='undefined'||!WSH.u||!water)return;const u=WSH.u,m=water.material;
 if(on){if(!EU.w0)EU.w0={d:u.uDeep.value.clone(),s:u.uShal.value.clone(),r:m.roughness,e:m.envMapIntensity};EU.wOn=[deep,shal];
  u.uDeep.value.set(deep).convertSRGBToLinear();u.uShal.value.set(shal).convertSRGBToLinear();if(night){u.uDeep.value.multiplyScalar(.3);u.uShal.value.multiplyScalar(.3)}
  m.roughness=.05;m.envMapIntensity=1.15}
 else if(EU.w0){u.uDeep.value.copy(EU.w0.d);u.uShal.value.copy(EU.w0.s);m.roughness=EU.w0.r;m.envMapIntensity=EU.w0.e;EU.w0=null;EU.wOn=null}}
{const _wa=waterApply;waterApply=function(p,N){if(EU.w0){EU.w0=null}_wa(p,N);if(EU.wOn)try{euWater(true,...EU.wOn)}catch(e){}}}
// cartoon grass tufts: fat bright blades instead of the photographic ones (the tuft system itself is unchanged)
function euTufts(on){if(typeof GRD==='undefined'||!GRD.tuftMat)return;const m=GRD.tuftMat;
 if(on){if(!EU.tuft){const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');
   for(let i=0;i<9;i++){const x0=14+i*12.5+(i%2)*3,h=70+((i*37)%5)*11,lean=((i*53)%7-3)*5,wd=7;const g=x.createLinearGradient(0,128,0,128-h);
    g.addColorStop(0,'#2f8a2e');g.addColorStop(.55,'#5cc443');g.addColorStop(1,'#b6ec6a');x.fillStyle=g;x.beginPath();x.moveTo(x0-wd,128);
    x.quadraticCurveTo(x0-wd*.6+lean*.4,128-h*.6,x0+lean,128-h);x.quadraticCurveTo(x0+wd*.6+lean*.4,128-h*.6,x0+wd,128);x.closePath();x.fill()}
   EU.tuft=new THREE.CanvasTexture(c);EU.tuft.colorSpace=THREE.SRGBColorSpace}
  if(!EU.tuft0)EU.tuft0=m.map;m.map=EU.tuft;m.needsUpdate=true}
 else if(EU.tuft0){m.map=EU.tuft0;EU.tuft0=null;m.needsUpdate=true}}
function euUndo(){euWater(false);euTufts(false);EU.tiles=null}

// ---- Westminster: Big Ben, the Palace, Victoria Tower, the Eye, the bridge, phone boxes, London buildings ----
fnPlace('london_westminster',{url:'models/westminster_fn.glb',
 hide(c){return euShell(c)||['oldPost','roofDetail','ukRoofs','placeLondon'].includes(c.userData.euTag)},
 put(m){euPut(m);euWater(true,'#2f9bbf','#7fd3e3');euTufts(true)},undo(){euUndo()}});

// ---- West End · Soho: shopfronts, theatre marquees, bunting, the Soho Square hut; the game's phone boxes get the cartoon one
// copy kit parts (K_<name>…, at the origin in the model) onto every instance of a hidden game object
function euKitCopy(m,src,re){const parts=[];m.updateMatrixWorld(true);const inv=m.matrixWorld.clone().invert();
 m.traverse(o=>{if(o.isMesh&&re.test(o.name)){parts.push(o);o.visible=false}});if(!src||!parts.length)return 0;const a=new THREE.Matrix4();
 for(const p of parts){const rel=inv.clone().multiply(p.matrixWorld);const im=new THREE.InstancedMesh(p.geometry,p.material,src.count);
  for(let i=0;i<src.count;i++){src.getMatrixAt(i,a);im.setMatrixAt(i,a.clone().multiply(rel))}im.castShadow=im.receiveShadow=true;im.userData.keepGeo=true;im.computeBoundingSphere();m.add(im)}
 return parts.length}
function euLnPhone(c){return c.isInstancedMesh&&c.material&&/^LN_(Red|GlassDark|White)$/.test(c.material.name)}
fnPlace('london_westend',{url:'models/westend_fn.glb',
 hide(c){return euShell(c)||['oldPost','roofDetail','ukRoofs'].includes(c.userData.euTag)||(c.userData.euTag==='placeLondon'&&(c.name==='hut'||euLnPhone(c)))},
 put(m){euPut(m);try{euKitCopy(m,FNP.hidden.find(c=>c.isInstancedMesh&&c.material&&c.material.name==='LN_Red'),/^K_phone/)}catch(e){dbgNote('cartoon phones',e)}euTufts(true)},
 undo(){euUndo()}});

// ---- Amman · the Citadel: temple, Umayyad Palace, church, theatres and the flag in the cartoon model; limestone houses ----
// the crafted ruins come from ammanCl / ammanTheatre (tag them as they are made); the flag is the 18 x 9 waving plane
{const _cl=ammanCl;ammanCl=function(name){const m=_cl.apply(this,arguments);if(m)m.userData.euAm=name;return m}}
{const _th=ammanTheatre;ammanTheatre=function(){const g=_th.apply(this,arguments);if(g)g.userData.euAm='theatre';return g}}
function euAmFlag(c){const p=c.isMesh&&c.geometry&&c.geometry.parameters;return!!(p&&p.width===18&&p.height===9)}
// the far jabals' and terraces' houses keep their boxes; in the Cartoon look their plaster photo texture goes (clean paint)
function euAmHouses(on){if(typeof AMU==='undefined'||!AMU.hm)return;const m=AMU.hm;if(on){if(EU.amMap===undefined){EU.amMap=m.map;m.map=null;m.needsUpdate=true}}
 else if(EU.amMap!==undefined){m.map=EU.amMap;EU.amMap=undefined;m.needsUpdate=true}}
fnPlace('amman',{url:'models/amman_fn.glb',
 hide(c){return euShell(c)||['oldPost','roofDetail'].includes(c.userData.euTag)||/^am_(temple|umayyad|church|flagpole)$/.test(c.userData.euAm||'')||c.userData.euAm==='theatre'||euAmFlag(c)},
 put(m){euPut(m);euAmHouses(true)},undo(){euUndo();euAmHouses(false)}});

// ---- Frankfurt · Römerberg: the market's houses, stalls, fountain, tree and the Dom tower ----
// placeFra works out the houses and stalls at runtime; remember its lists (house matrix + colour) and tag what it makes
EU.fra={};
{const _fi=fraInst;fraInst=function(name,list){const n0=cityGroup.children.length;const r=_fi.apply(this,arguments);EU.fra[name]=list;
  for(let i=n0;i<cityGroup.children.length;i++)cityGroup.children[i].userData.euFra=name;return r}}
{const _fc=fraClone;fraClone=function(name){const m=_fc.apply(this,arguments);if(m)m.userData.euFra=name;return m}}
// the cartoon house kits (K_fw_*, K_sg_*, K_stall_*) go onto the same matrices; the plaster takes each house's own colour
function euFraKits(m){const kits={fw:'fachwerk',sg:'stepgable',stall:'stall'},parts={};
 m.traverse(o=>{const k=/^K_(fw|sg|stall)_/.exec(o.name||'');if(k&&o.isMesh){(parts[k[1]]=parts[k[1]]||[]).push(o);o.visible=false}});
 m.updateMatrixWorld(true);const inv=m.matrixWorld.clone().invert();
 for(const k in kits){const list=EU.fra[kits[k]];if(!list||!list.length||!parts[k])continue;
  for(const p of parts[k]){const rel=inv.clone().multiply(p.matrixWorld);const im=new THREE.InstancedMesh(p.geometry,p.material,list.length);
   const tint=/_plasterT$/.test(p.material.name);list.forEach((it,i)=>{im.setMatrixAt(i,it.m.clone().multiply(rel));if(tint&&it.c)im.setColorAt(i,it.c)});
   im.castShadow=im.receiveShadow=true;im.userData.keepGeo=true;im.computeBoundingSphere();m.add(im)}}}
fnPlace('germany',{url:'models/germany_fn.glb',
 hide(c){return euShell(c)||['oldPost','roofDetail','ukRoofs'].includes(c.userData.euTag)||['fachwerk','stepgable','stall','dom','justitia','xtree'].includes(c.userData.euFra)},
 put(m){euPut(m);try{euFraKits(m)}catch(e){dbgNote('cartoon market',e)}euWater(true,'#2f9bbf','#7fd3e3');euTufts(true)},undo(){euUndo()}});

// ---- Oadby: the street houses (semis, detached, terraces), Chloe's house and St Peter's spire become the cartoon kits ----
EU.oad={};
{const _oi=oadInst;oadInst=function(name,list,tints){const n0=cityGroup.children.length;const r=_oi.apply(this,arguments);EU.oad[name]=list;
  for(let i=n0;i<cityGroup.children.length;i++)cityGroup.children[i].userData.euOad=name;return r}}
const EU_OADK=n=>/^semi/.test(n)?'semi':n==='det'||n==='terr'?n:null;
function euOadKits(m){const parts={};m.traverse(o=>{const k=/^K_(semi|det|terr|spire)_/.exec(o.name||'');if(k&&o.isMesh){(parts[k[1]]=parts[k[1]]||[]).push(o);o.visible=false}});
 m.updateMatrixWorld(true);const inv=m.matrixWorld.clone().invert();
 const tintOf=(p,t)=>{const n=p.material.name;return!t?null:/_brickT$/.test(n)?t.OD_Brick:/_renderT$/.test(n)?t.OD_Render:/_doorT$/.test(n)?t.OD_Door:null};
 const copy=(kit,items)=>{if(!parts[kit]||!items.length)return;for(const p of parts[kit]){const rel=inv.clone().multiply(p.matrixWorld);const im=new THREE.InstancedMesh(p.geometry,p.material,items.length);
   items.forEach((it,i)=>{im.setMatrixAt(i,it.m.clone().multiply(rel));const c=tintOf(p,it.t);if(c)im.setColorAt(i,c);else if(/_(brickT|renderT|doorT)$/.test(p.material.name))im.setColorAt(i,new THREE.Color(1,1,1))});
   im.castShadow=im.receiveShadow=true;im.userData.keepGeo=true;im.computeBoundingSphere();m.add(im)}};
 const by={};for(const n in EU.oad){const k=EU_OADK(n);if(k)(by[k]=by[k]||[]).push(...EU.oad[n])}
 // Chloe's house (a semi with her own colours) and the spire: from the hidden crafted clones' own matrices
 for(const c of FNP.hidden){if(c.name==='chloe_house'){c.updateMatrix();(by.semi=by.semi||[]).push({m:c.matrix.clone(),t:{OD_Brick:new THREE.Color('#a85a40'),OD_Render:new THREE.Color('#f3e6c8'),OD_Door:new THREE.Color(0x7a1f24)}})}
  if(c.name==='spire'){c.updateMatrix();by.spire=[{m:c.matrix.clone()}]}}
 for(const k in by)copy(k,by[k])}
fnPlace('leicester',{url:'models/leicester_fn.glb',
 hide(c){return euShell(c)||['oldPost','roofDetail','ukRoofs'].includes(c.userData.euTag)||!!EU_OADK(c.userData.euOad||'')||c.name==='chloe_house'||c.name==='spire'},
 put(m){euPut(m);try{euOadKits(m)}catch(e){dbgNote('cartoon houses',e)}euTufts(true)},undo(){euUndo()}});
