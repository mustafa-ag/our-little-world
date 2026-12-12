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
function euPut(m){m.traverse(o=>{if(!o.isMesh)return;const n=o.material&&o.material.name||'';
  if(o.isInstancedMesh&&!/(chim|lamp|rail|butt|pinn)/.test((o.name||'')+' '+(o.geometry.name||'')))o.castShadow=false;
  if(/glass|_pod$/.test(n)){o.material.envMapIntensity=1.6;o.material.roughness=Math.min(o.material.roughness,.12)}});euNight()}

// ---- Westminster: Big Ben, the Palace, Victoria Tower, the Eye, the bridge, phone boxes, London buildings ----
fnPlace('london_westminster',{url:'models/westminster_fn.glb',
 hide(c){return euShell(c)||['oldPost','roofDetail','ukRoofs','placeLondon'].includes(c.userData.euTag)},
 put(m){euPut(m)},undo(){}});
