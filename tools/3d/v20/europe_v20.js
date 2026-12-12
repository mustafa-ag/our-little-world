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
  else if(/_pod$/.test(n)){m.emissive.setRGB(.55,.8,1);m.emissiveIntensity=on?.8:0}})}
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
 try{euVegSwap(m)}catch(e){dbgNote('cartoon greenery',e)}euNight()}

// greenery: the game's own shrubs, hedges and street trees are swapped for the cartoon kit in the model (K_* meshes),
// copying their instance matrices, so every bush stays exactly where it was (and every tree keeps its collision)
function euVegKind(c){if(!c.isInstancedMesh||!MATS)return null;const mt=c.material;
 if(mt===MATS.shrubG)return typeof STV!=='undefined'&&c.geometry===STV.hedgeGeo?['K_hedge']:['K_shrub'];
 if(mt===MATS.shrubF)return['K_shrubF','K_shrubF_fl'];
 if(MATS.tree&&mt===MATS.tree.trunkMat)return['K_trunk'];if(MATS.tree&&mt===MATS.tree.crownMat)return['K_crown'];return null}
function euVegSwap(m){const K={};m.traverse(o=>{if(o.isMesh&&/^K_/.test(o.name)){K[o.name]=o;o.visible=false}});if(!K.K_shrub)return;
 for(const c of FNP.hidden){const ks=euVegKind(c);if(!ks)continue;for(const k of ks){const p=K[k];if(!p)continue;
  const im=new THREE.InstancedMesh(p.geometry,p.material,c.count);im.instanceMatrix.copy(c.instanceMatrix);im.castShadow=true;im.receiveShadow=true;
  im.userData.keepGeo=true;im.computeBoundingSphere();m.add(im)}}}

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
 hide(c){return euShell(c)||!!euVegKind(c)||['oldPost','roofDetail','ukRoofs','placeLondon'].includes(c.userData.euTag)},
 put(m){euPut(m);euWater(true,'#2f9bbf','#7fd3e3');euTufts(true)},undo(){euUndo()}});
