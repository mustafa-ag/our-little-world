// ---------- v20: Edinburgh Old Town in the Cartoon look ----------
// With Look = Cartoon, edinburgh_oldtown swaps the generic city for the Blender-built Old Town
// (tools/3d/kit/style_edioldtown_fn.py -> models/edioldtown_fn.glb, in game coordinates): every building keeps its
// footprint and height (crow-stepped gables, slate roofs, chimney pots, sash windows, painted doors and shopfronts),
// the castle rock follows ediGround exactly, the castle gets curtain walls, round towers and a gatehouse, the Ross
// Fountain is rebuilt at the same size (the game's animated water veils stay). Trees, lamps and bushes are one
// prototype each in the GLB and are instanced here at the places the game already puts them (same collision).
// Collision (blds), groundAt, lands, people, cars, hearts, markers and mission things are untouched.
// At night the lit windows and the lamps glow and a few warm lights follow her round.
const EO_LAMPS=[[192,197.2],[185.9,186.4],[234.2,174.5],[228.3,163.5],[256.8,148.6],[-302.9,347.1],[-319.9,350.5],[-276.7,207.2],[-272.7,197.6],[-247.2,219.5],[-243.2,210],[-279.7,82.4],[-272,89.4],[-301,106.4],[-305.3,125.1],[-220.4,204.3],[-228.8,198.2],[-201.7,178.3],[-210.1,172.2],[-183,152.3],[-191.4,146.3],[-158.8,354.9],[-206.3,368.9],[-199.9,379.5],[-369.9,121],[-377.1,107.4],[-274.4,324.3],[-274.6,311.9],[-258.7,311.6],[-226.5,323.7],[-226.5,311.3],[189.6,347.9],[179.2,348.2],[189.2,324.1],[187.8,313.8],[-323.5,-376.6],[-319.9,-364.8],[-354.1,-367.3],[-350.5,-355.5],[-354.8,-172.1],[-18.7,281.2],[-24.1,270],[-9.1,263.5],[5.8,257.4],[21.2,252],[52.1,242.1],[68.2,238.6],[119.3,241.4],[112.7,230.9],[-144,322.4],[-352.2,-208.1],[-344.3,-246.9],[-360.9,-241.8],[-203.9,234.5],[-199.5,225.1],[-175.1,248.1],[-170.4,238.8],[-162.1,256.2],[-156.3,247.6],[-50.7,299.1],[-57.6,288.8],[-37.4,290.9],[-43.6,280.1],[-329.6,184.3],[-321.1,233],[-353.9,191.8],[-356.2,174.8],[-310.9,300.1],[-327.9,303.6],[-317.2,268.8],[-334.2,272.2],[-308.2,322.7],[-299.6,331.6],[-377.3,-359.6],[-371.3,-348.7],[-354.6,-280.1],[-371.2,-275],[-136.1,327.1],[-145.9,-153.9],[-177.8,-139.2],[-374.9,-98.7],[-379.4,206.8],[-375,-359.9],[-374.8,-343.9],[-281.9,-374.4],[261.9,-66.0]];
const EO_BUSHES=[[-65.9,-126.2,0.93],[-56.3,-123.8,0.99],[-39.5,-121.4,0.76],[-34.7,-116.6,0.94],[-39.5,-114.2,0.94],[-32.3,-114.2,0.72],[-13.1,-109.4,0.72],[-10.7,-107,0.98],[-65.9,-104.6,0.76],[-15.5,-104.6,1.01],[-77.9,-102.2,0.93],[1.3,-95,0.89],[3.7,-85.4,0.93],[18.1,-78.2,0.79],[-94.7,-75.8,0.73],[-97.1,-71,0.81],[63.7,-68.6,0.93],[66.1,-66.2,0.84],[-111.5,-56.6,0.76],[94.9,-51.8,0.97],[78.1,-47,0.76],[82.9,-42.2,0.71],[116.5,-23,0.88],[-118.7,-20.6,0.88],[176.5,-20.6,0.96],[198.1,-20.6,0.77],[-116.3,-18.2,0.74],[157.3,-18.2,0.75],[188.5,-8.6,0.73],[190.9,-6.2,0.91],[164.5,-3.8,0.75],[159.7,-1.4,0.87],[186.1,3.4,0.77],[-121.1,5.8,0.91],[217.3,5.8,0.98],[186.1,17.8,0.75],[202.9,20.2,0.86],[154.9,29.8,0.83],[157.3,32.2,0.72],[-109.1,39.4,0.72],[121.3,68.2,0.89],[111.7,73,0.88],[140.5,73,0.72],[109.3,77.8,0.77],[-61.1,80.2,0.98],[97.3,80.2,1],[-58.7,82.6,0.83],[-39.5,94.6,0.92],[-32.3,94.6,0.88],[20.5,97,0.71],[34.9,97,0.71],[37.3,99.4,0.85],[58.9,99.4,0.93],[73.3,99.4,0.74],[34.9,104.2,1.01]];
const EO_TREES2=[[56.1,12.96,106.2,1.06],[-107.2,10.45,-77.0,0.92],[-63.6,12.62,95.8,1.16],[-122.6,14.18,-3.9,0.91],[10.1,13.72,-103.1,1.02],[-115.9,14.94,27.8,1.04],[123.2,9.41,-38.0,0.87],[-83.3,13.61,-105.9,0.88],[111.9,3.72,-41.1,1.16],[71.4,13.38,107.6,0.86],[90.5,14.51,102.1,1.17],[-76.0,11.88,-117.3,0.89],[151.0,11.0,62.8,1.01],[142.8,9.58,71.8,0.9],[-34.6,15.16,-125.5,1.01],[128.1,7.08,-28.6,0.86],[-12.9,9.91,-118.4,1.06],[129.9,12.72,74.2,1.06],[8.0,4.44,110.2,1.12],[-48.5,12.24,97.8,1.09],[162.5,4.23,54.8,0.95],[-11.9,5.32,108.9,0.86],[65.5,12.16,-71.4,0.93],[-122.4,10.65,-35.6,1.02],[-92.3,10.23,76.7,1.08],[-119.3,4.83,16.9,1.17],[-6.0,13.61,-110.0,0.89],[26.4,6.74,-92.0,1.07],[1.7,2.61,114.1,1.1],[-112.9,7.35,-64.5,1.19],[89.0,12.85,-53.6,1.15],[99.5,8.98,-47.2,0.99],[-21.7,9.33,107.3,0.96],[-120.6,2.6,-57.3,1.11],[78.8,2.84,-57.8,1.14],[-124.7,7.15,-46.0,1.12],[-122.0,13.88,7.7,1.16],[163.8,4.11,40.0,1.1],[47.8,6.0,-80.6,1.02],[-35.9,8.55,106.4,1.17],[56.0,8.17,-72.5,1.0],[-58.3,9.49,-131.8,0.92],[-98.3,15.03,61.4,0.99],[-98.8,14.46,-86.3,0.9],[63.9,13.26,106.6,0.87]];// [x,y,z,scale] on the rock slopes (no collision: nobody walks up there)
const EO_LANT=[[139.3,3.54,315.56],[127.36,3.54,317.39],[110.86,3.54,320.89],[92.71,3.54,327.94],[173.44,3.54,321.23],[352.63,3.54,31.82],[330.68,3.54,41.38],[338.97,3.54,86.81],[327.67,3.54,93.19],[300.67,3.54,107.36],[282.9,3.54,112.74],[276.48,3.54,116.47],[267.31,3.54,115.87],[174.81,3.54,137.93],[170.06,3.54,124.43],[170.37,3.54,139.97],[184.93,3.54,153.77],[204.52,3.54,144.75],[216.32,3.54,139.6],[240.01,3.54,129.76],[309.53,3.54,-5.36],[299.86,3.54,-16.5],[262.21,3.54,8.41],[283.0,3.54,22.73],[262.15,3.54,8.04],[227.56,3.54,-39.3],[232.73,3.54,-60.26],[288.63,3.54,-93.33],[360.46,3.54,-74.35],[348.93,3.54,-40.27],[337.69,3.54,-35.18],[-275.09,3.54,-94.69],[-300.84,3.54,-82.84],[183.71,3.54,202.41],[212.24,3.54,240.75],[162.18,3.54,222.14],[167.01,3.54,212.18],[107.5,3.54,169.17],[135.1,3.54,219.06],[127.45,3.54,215.99],[162.37,3.54,194.26],[157.33,3.54,205.12],[35.21,3.54,258.59],[49.26,3.54,254.17],[28.2,3.54,261.24],[67.2,3.54,174.15],[52.2,3.54,174.15],[121.68,3.54,227.85],[113.94,3.54,227.26],[127.77,3.54,219.66],[129.02,3.54,234.93],[105.48,3.54,199.74],[90.62,3.54,194.09],[102.27,3.54,187.16],[117.01,3.54,191.18],[146.14,3.54,240.76],[82.2,3.54,248.3],[-19.33,3.54,283.68],[-5.3,3.54,275.52],[7.75,3.54,269.57],[321.24,3.54,38.25],[306.18,3.54,-1.58],[268.78,3.54,33.42],[255.06,3.54,-3.55],[262.38,3.54,-11.4],[272.03,3.54,-55.49],[282.39,3.54,-48.82],[285.89,3.54,-32.62],[278.06,3.54,-22.83],[259.86,3.54,-20.78],[252.72,3.54,-50.73],[291.63,3.54,110.93],[252.58,3.54,118.31],[248.77,3.54,126.05],[265.98,3.54,62.56],[336.22,3.54,37.32],[323.36,3.54,34.99],[203.46,3.54,192.6],[204.05,3.54,211.24],[211.48,3.54,215.67],[217.2,3.54,216.84],[202.93,3.54,237.87],[309.0,3.54,103.69],[212.43,3.54,210.74],[193.9,3.54,197.31],[353.93,3.54,33.73],[270.07,3.54,-83.82],[263.86,3.54,-75.32],[286.5,3.54,-53.59],[283.82,3.54,-61.01],[305.63,3.54,-25.96],[289.77,3.54,-41.74],[318.37,3.54,-28.68],[326.19,3.54,-31.17],[319.32,3.54,-43.14],[302.93,3.54,-1.31],[219.09,3.54,251.25],[98.41,3.54,247.45],[275.06,3.54,-4.25],[290.84,3.54,18.64],[277.16,3.54,11.55],[274.93,3.54,14.43],[-180.89,3.54,-255.77],[-265.36,3.54,-277.03],[-251.94,3.54,-233.87],[-264.79,3.54,-229.88],[-251.47,3.54,-281.25],[-239.34,3.54,-237.77],[-213.29,3.54,-245.77],[-236.49,3.54,-285.8],[-221.54,3.54,-290.35],[-197.89,3.54,-250.47],[-166.87,3.54,-291.46],[-160.77,3.54,-270.86],[-169.09,3.54,-259.37],[-207.36,3.54,-294.0],[-227.03,3.54,-241.59],[121.45,3.54,197.9],[97.79,3.54,204.98],[112.74,3.54,202.63],[122.88,3.54,209.66],[116.72,3.54,214.65],[105.25,3.54,211.65],[97.85,3.54,221.04],[100.5,3.54,228.85],[104.55,3.54,232.03],[97.92,3.54,236.45],[90.15,3.54,228.76],[89.95,3.54,214.06],[141.85,3.54,214.72],[-284.4,3.54,-158.58],[-292.37,3.54,-155.21],[-291.29,3.54,-161.62],[115.14,3.54,182.05],[109.63,3.54,167.43],[172.28,3.54,145.73],[172.65,3.54,155.59],[-164.72,3.54,-282.86],[-187.03,3.54,-253.88],[47.51,3.54,189.45],[63.14,3.54,189.25],[78.78,3.54,189.05],[87.25,3.54,194.79],[78.99,3.54,200.75],[63.36,3.54,200.95],[47.72,3.54,201.15],[-22.86,3.54,187.55],[-16.2,3.54,183.01],[-22.94,3.54,178.65],[-30.85,3.54,169.56],[-21.88,3.54,160.3],[-4.83,3.54,160.2],[4.32,3.54,170.42],[4.47,3.54,189.87],[32.71,3.54,201.35],[18.31,3.54,201.55],[10.5,3.54,196.61],[14.31,3.54,177.0],[8.55,3.54,170.26],[39.06,3.54,176.61],[36.6,3.54,182.25],[100.73,3.54,180.96],[252.86,3.54,-71.92],[246.96,3.54,-68.12],[238.73,3.54,-78.03],[228.37,3.54,-70.88],[304.54,3.54,-67.53],[322.1,3.54,-124.28],[351.23,3.54,-119.55],[50.12,3.54,242.17],[38.05,3.54,246.23],[37.81,3.54,204.95],[57.93,3.54,203.8],[74.2,3.54,203.3],[86.6,3.54,207.64],[87.15,3.54,231.14],[78.4,3.54,236.9],[66.31,3.54,238.15],[58.34,3.54,238.38]];// the wall lanterns [x,y,z]
const EO_LAMPS2=[[121.86,38,29.12],[145.29,28.52,23.88],[168.71,21.72,18.64],[192.13,14.93,13.4],[215.55,8.13,8.16],[116.28,38,4.14],[139.7,28.52,-1.1],[163.12,21.72,-6.34],[186.54,14.93,-11.58],[209.96,8.13,-16.82]];// lamps along the esplanade [x,y,z]
const EO={hid:[],lights:[],mats:{},night:null,root:null};
function eoKeep(o){if(o.isLight)return true;const u=o.userData||{};if(u.id||u.r||u.ppl||u.npc||u.gem)return true;
 if(typeof markers!=='undefined'&&markers.includes(o))return true;if(typeof pickups!=='undefined'&&pickups.includes(o))return true;
 if(typeof hearts!=='undefined'&&hearts.includes(o))return true;if(typeof traffic!=='undefined'&&traffic.includes(o))return true;
 if(EDC&&o===EDC.fGroup)return true;// the fountain: only its solid parts go (in eoPut), its water veils stay
 // the shared street kit (trees, lamps, parked cars) stays: people_v20.js swaps it for its cartoon kit everywhere
 let kit=false;const T=typeof MATS!=='undefined'&&MATS.tree;
 o.traverse(c=>{if(kit||!c.isMesh)return;if(c.userData&&c.userData.fn0){kit=true;return}const g=typeof fnkOrigGeo==='function'?fnkOrigGeo(c):c.geometry;
  if(T&&(g===T.trunk||g===T.crown))kit=true;else if(c.material&&/^(CV_|KitMat)/.test(c.material.name||''))kit=true});return kit}
function eoInst(m,name,list,more){const p=m.getObjectByName(name);if(!p)return;if(!more)p.visible=false;const meshes=[];p.traverse(c=>{if(c.isMesh)meshes.push(c)});
 const M=new THREE.Matrix4(),q=new THREE.Quaternion(),s=new THREE.Vector3(),v=new THREE.Vector3();
 for(const c of meshes){const im=new THREE.InstancedMesh(c.geometry,c.material,list.length);list.forEach((t,i)=>{q.setFromAxisAngle(UP,t[3]||0);s.setScalar(t[4]||1);v.set(t[0],t[1],t[2]);M.compose(v,q,s);im.setMatrixAt(i,M)});
  im.instanceMatrix.needsUpdate=true;im.castShadow=true;im.receiveShadow=true;im.frustumCulled=false;im.userData.keepGeo=true;m.add(im)}}
function eoNight(){const n=!!night;if(EO.night===n)return;EO.night=n;const M=EO.mats,each=(k,f)=>{for(const m of M[k]||[])f(m)};
 each('glassL',m=>{m.emissive.setHex(0xffb860);m.emissiveIntensity=n?1.35:0});
 each('lampG',m=>{m.emissive.setHex(0xffd88a);m.emissiveIntensity=n?2.6:.15});
 each('water',m=>{m.envMapIntensity=n?.5:1.4});
 for(const l of EO.lights)l.intensity=n?l.userData.i:(l.userData.d||0)}
fnPlace('edinburgh_oldtown',{url:'models/edioldtown_fn.glb',
 hide(o){return !eoKeep(o)},
 put(m){EO.root=m;EO.mats={};EO.night=null;
  m.traverse(o=>{if(!o.isMesh)return;const mt=o.material,n=(mt.name||'').replace(/^eo_/,'');(EO.mats[n]=EO.mats[n]||[]).push(mt);
   if(/^(pave|setts|grass|path|court|soil)$/.test(n)){mt.polygonOffset=true;mt.polygonOffsetFactor=n==='pave'?3:n==='setts'?2:n==='grass'?1:0;mt.polygonOffsetUnits=mt.polygonOffsetFactor*2;o.castShadow=false}
   if(n==='water'){mt.envMapIntensity=1.4;o.castShadow=false}
   if(/^(glass|glassL|lampG|frame|trim|pot|gold|kerb|plinth|leafD|fl[A-Z]|door[A-Z]|shop[A-Z])$/.test(n))o.castShadow=false});
  // the street trees and lamps are the shared cartoon kit (people_v20.js); only the place's own ones are instanced here
  eoInst(m,'proto_lamp',EO_LAMPS2.map(t=>[t[0],t[1],t[2],0,1]));
  eoInst(m,'proto_tree_b',EO_TREES2.map(t=>[t[0],t[1],t[2],t[0]*2.3,t[3]]));
  eoInst(m,'proto_bush',EO_BUSHES.map(t=>[t[0],(EDC?ediGround(t[0],t[1]):0)-.2,t[1],t[0],t[2]*1.3]));
  // the Ross Fountain: hide the game's solid parts and its dark water, keep the animated veils
  EO.hid=[];if(EDC&&EDC.fGroup)for(const c of EDC.fGroup.children){if(c.visible&&c.material!==EDC.fMat){c.visible=false;EO.hid.push(c)}}
  // at night: warm light by the fountain, three on the lamps and lanterns nearest to her, a soft blue-and-amber fill
  // (made once, dark by day, so switching day and night never recompiles the shaders)
  EO.lights=[];for(const [i,d] of[[6,20],[5,15],[5,15],[4,14]]){const l=new THREE.PointLight(0xffc27a,0,d,1.5);l.userData.i=i;cityGroup.add(l);EO.lights.push(l)}
  if(EDC&&EDC.fountain)EO.lights[0].position.set(EDC.fountain[0],4.5,EDC.fountain[1]);
  {const h=new THREE.HemisphereLight(0x9cc4ff,0x8a6a48,0);h.userData.i=.9;h.userData.d=.75;cityGroup.add(h);EO.lights.push(h)}// by day it lifts the deep shade of the closes
  eoNight();eoLamps(true)},
 undo(m){for(const c of EO.hid)c.visible=true;EO.hid=[];for(const l of EO.lights)l.parent&&l.parent.remove(l);EO.lights=[];EO.root=null;EO.mats={}}});
// the two following lights sit on the street lamps nearest to her (checked twice a second)
const EO_SRC=EO_LAMPS.map(l=>[l[0],4.7,l[1]]).concat(EO_LAMPS2.map(l=>[l[0],l[1]+4.7,l[2]]),EO_LANT);
function eoLamps(force){if(!EO.lights.length)return;const t=performance.now();if(!force&&t-(EO.lt||0)<500)return;EO.lt=t;const P=her.position;
 const near=EO_SRC.map(l=>[l,Math.hypot(l[0]-P.x,l[2]-P.z)]).sort((a,b)=>a[1]-b[1]);
 for(let i=1;i<4;i++){const l=near[i-1]&&near[i-1][0];if(l)EO.lights[i].position.set(l[0],l[1]+.2,l[2])}}
{const _lt=lookTick;lookTick=function(){_lt();if(EO.root&&FNP.root===EO.root&&LOC==='edinburgh_oldtown'){eoNight();eoLamps(false)}}}
// ---------- v20: Fadwa's flat (the Jewel Heist) in the Cartoon look ----------
// tools/3d/kit/style_fadwaflat_fn.py -> models/fadwaflat_fn.glb (game coordinates). The box room hides; the mission's
// own things stay: the six play-mat squares, Grandma's safe, Mr Whiskers napping on it, the Zzz, and everything the
// mission adds (wires, creaky boards, the hoover, yarn). The collision solids are the game's (mallSolid), unchanged.
const EF={lights:[]};
function efKeep(o){if(typeof HST==='undefined')return false;if(HST.tiles&&HST.tiles.some(T=>T.m===o))return true;
 if(HST.safe&&o===HST.safe.g)return true;if(o===HST.nap||o===HST.zzz)return true;return false}
fnPlace('fadwa_flat_in',{url:'models/fadwaflat_fn.glb',
 hide(o){return !efKeep(o)},
 put(m){m.traverse(o=>{if(!o.isMesh)return;const n=(o.material.name||'').replace(/^ff_/,'');
   if(/^(night|moon|star|rockN|castN|winN|lamp|fairy|fire|fireY|glass|mirror)$/.test(n))o.castShadow=false;
   if(/^(hallW|roomW|upper|hallD|roomD|skirt)$/.test(n))o.material.side=THREE.FrontSide});
  // warm lamp light in the hall and the room, the bedside lamp, the fire, and a cool moonbeam from the window
  EF.lights=[];for(const [c,i,d,x,y,z] of[[0xffd9a8,6,20,0,2.8,12],[0xffd9a8,4,14,0,2.8,3],[0xffd2a0,8,20,0,3.2,31],[0xffb070,3,6,-6.6,1.2,34.9],[0xff9040,3,6,6.4,.6,33.7],[0xa8c0ff,3,9,-1,2.4,36.6]]){
   const l=new THREE.PointLight(c,i,d,1.6);l.position.set(x,y,z);cityGroup.add(l);EF.lights.push(l)}},
 undo(m){for(const l of EF.lights)l.parent&&l.parent.remove(l);EF.lights=[]}});
