// ---------- v20: Edinburgh Old Town in the Cartoon look ----------
// With Look = Cartoon, edinburgh_oldtown swaps the generic city for the Blender-built Old Town
// (tools/3d/kit/style_edioldtown_fn.py -> models/edioldtown_fn.glb, in game coordinates): every building keeps its
// footprint and height (crow-stepped gables, slate roofs, chimney pots, sash windows, painted doors and shopfronts),
// the castle rock follows ediGround exactly, the castle gets curtain walls, round towers and a gatehouse, the Ross
// Fountain is rebuilt at the same size (the game's animated water veils stay). Trees, lamps and bushes are one
// prototype each in the GLB and are instanced here at the places the game already puts them (same collision).
// Collision (blds), groundAt, lands, people, cars, hearts, markers and mission things are untouched.
// At night the lit windows and the lamps glow and a few warm lights follow her round.
const EO_TREES=[[185.2,185,1.17],[199.4,177.3,0.92],[213.5,169.7,1.04],[227.6,162.1,1.11],[241.6,154.5,1.04],[256.1,147.2,1.07],[-362.4,-364.3,0.97],[-297.9,362.1,0.93],[-318,366.7,0.9],[-301.3,346.8,1.06],[-272.1,196.1,1.17],[-270.3,69.4,0.95],[-280.9,81.4,0.94],[-291.6,93.3,0.85],[-281.4,102.4,0.93],[-302.2,105.3,1.02],[-304.4,126.4,0.93],[-219.1,205.2,0.93],[-209.8,192.2,1.16],[-200.4,179.2,1.02],[-191,166.3,1.17],[-172.3,140.3,1.17],[-183.4,132.4,1.17],[-185.4,372.6,1.19],[-378.4,108.4,1.09],[178.1,364.2,0.93],[177.6,348.2,1.05],[177.1,332.2,1.12],[189.4,325.7,1.1],[187.6,312.2,0.86],[203.9,310.9,1.17],[220,309.9,1.09],[-324,-378.2,1.15],[-339.3,-373.5,1.18],[-354.6,-368.8,1],[-354.3,-170.6,1.1],[-369.7,-166.1,0.99],[-24.8,268.6,0.92],[-9.7,262,0.9],[5.2,256,1.05],[20.8,250.4,1.18],[120.2,242.8,0.92],[111.9,229.6,0.91],[166.4,196,1.03],[-342.7,-247.4,1.03],[-379.9,-306.1,0.98],[-365,-310.8,0.86],[-345.6,-369.3,1.04],[-219.1,229.2,1.1],[-204.6,236,0.93],[-190.1,242.8,1],[-175.8,249.5,1.12],[-163,257.5,1.17],[-155.4,246.3,1.09],[-36.6,292.3,0.86],[-333.3,167.1,1.06],[-328,183.9,1.16],[-339.8,249.4,0.9],[-319.2,249,0.89],[-344.4,240.2,0.85],[-355.4,192.1,1.18],[-357.8,174.9,0.9],[-338.3,157.6,1.09],[-358.8,158.9,1.01],[-315.6,268.5,1],[-318.7,252.8,1.12],[-341.7,138.2,1],[-361.9,142.2,0.93],[-378.1,-361,1.19],[-348.3,-265.3,1.17],[-368,-259.2,0.89],[-353.1,-280.6,1.06],[-372.7,-274.5,0.88],[-357.7,-295.9,1.08],[-136.9,325.7,1.02],[-176,-161.9,1.19],[-161.1,-169.8,1.16],[-146.3,-139.9,0.93],[-174.3,-139.2,0.97],[-377.2,-45.3,1],[-375.9,206.8,1.16],[-372.1,-278.9,0.92],[-374.4,-281.8,0.99],[-371.3,-343.9,0.99]];
const EO_LAMPS=[[192,197.2],[185.9,186.4],[234.2,174.5],[228.3,163.5],[256.8,148.6],[-302.9,347.1],[-319.9,350.5],[-276.7,207.2],[-272.7,197.6],[-247.2,219.5],[-243.2,210],[-279.7,82.4],[-272,89.4],[-301,106.4],[-305.3,125.1],[-220.4,204.3],[-228.8,198.2],[-201.7,178.3],[-210.1,172.2],[-183,152.3],[-191.4,146.3],[-158.8,354.9],[-206.3,368.9],[-199.9,379.5],[-369.9,121],[-377.1,107.4],[-274.4,324.3],[-274.6,311.9],[-258.7,311.6],[-226.5,323.7],[-226.5,311.3],[189.6,347.9],[179.2,348.2],[189.2,324.1],[187.8,313.8],[-323.5,-376.6],[-319.9,-364.8],[-354.1,-367.3],[-350.5,-355.5],[-354.8,-172.1],[-18.7,281.2],[-24.1,270],[-9.1,263.5],[5.8,257.4],[21.2,252],[52.1,242.1],[68.2,238.6],[119.3,241.4],[112.7,230.9],[-144,322.4],[-352.2,-208.1],[-344.3,-246.9],[-360.9,-241.8],[-203.9,234.5],[-199.5,225.1],[-175.1,248.1],[-170.4,238.8],[-162.1,256.2],[-156.3,247.6],[-50.7,299.1],[-57.6,288.8],[-37.4,290.9],[-43.6,280.1],[-329.6,184.3],[-321.1,233],[-353.9,191.8],[-356.2,174.8],[-310.9,300.1],[-327.9,303.6],[-317.2,268.8],[-334.2,272.2],[-308.2,322.7],[-299.6,331.6],[-377.3,-359.6],[-371.3,-348.7],[-354.6,-280.1],[-371.2,-275],[-136.1,327.1],[-145.9,-153.9],[-177.8,-139.2],[-374.9,-98.7],[-379.4,206.8],[-375,-359.9],[-374.8,-343.9],[-281.9,-374.4],[261.9,-66.0]];
const EO_BUSHES=[[-65.9,-126.2,0.93],[-56.3,-123.8,0.99],[-39.5,-121.4,0.76],[-34.7,-116.6,0.94],[-39.5,-114.2,0.94],[-32.3,-114.2,0.72],[-13.1,-109.4,0.72],[-10.7,-107,0.98],[-65.9,-104.6,0.76],[-15.5,-104.6,1.01],[-77.9,-102.2,0.93],[1.3,-95,0.89],[3.7,-85.4,0.93],[18.1,-78.2,0.79],[-94.7,-75.8,0.73],[-97.1,-71,0.81],[63.7,-68.6,0.93],[66.1,-66.2,0.84],[-111.5,-56.6,0.76],[94.9,-51.8,0.97],[78.1,-47,0.76],[82.9,-42.2,0.71],[116.5,-23,0.88],[-118.7,-20.6,0.88],[176.5,-20.6,0.96],[198.1,-20.6,0.77],[-116.3,-18.2,0.74],[157.3,-18.2,0.75],[188.5,-8.6,0.73],[190.9,-6.2,0.91],[164.5,-3.8,0.75],[159.7,-1.4,0.87],[186.1,3.4,0.77],[-121.1,5.8,0.91],[217.3,5.8,0.98],[186.1,17.8,0.75],[202.9,20.2,0.86],[154.9,29.8,0.83],[157.3,32.2,0.72],[-109.1,39.4,0.72],[121.3,68.2,0.89],[111.7,73,0.88],[140.5,73,0.72],[109.3,77.8,0.77],[-61.1,80.2,0.98],[97.3,80.2,1],[-58.7,82.6,0.83],[-39.5,94.6,0.92],[-32.3,94.6,0.88],[20.5,97,0.71],[34.9,97,0.71],[37.3,99.4,0.85],[58.9,99.4,0.93],[73.3,99.4,0.74],[34.9,104.2,1.01]];
const EO={hid:[],lights:[],mats:{},night:null,root:null};
function eoKeep(o){if(o.isLight)return true;const u=o.userData||{};if(u.id||u.r||u.ppl||u.npc||u.gem)return true;
 if(typeof markers!=='undefined'&&markers.includes(o))return true;if(typeof pickups!=='undefined'&&pickups.includes(o))return true;
 if(typeof hearts!=='undefined'&&hearts.includes(o))return true;if(typeof traffic!=='undefined'&&traffic.includes(o))return true;
 if(EDC&&o===EDC.fGroup)return true;// the fountain: only its solid parts go (in eoPut), its water veils stay
 // parked cars (kit car meshes) stay; the street lamps (same kit material, but tall) go
 if(o.isMesh&&o.material&&/^(CV_|KitMat)/.test(o.material.name||'')){if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();const b=o.geometry.boundingBox;return b.max.y-b.min.y<2.6}
 let car=false;o.traverse(c=>{if(c.material&&/^CV_/.test(c.material.name||''))car=true});return car}
function eoInst(m,name,list){const p=m.getObjectByName(name);if(!p)return;p.visible=false;const meshes=[];p.traverse(c=>{if(c.isMesh)meshes.push(c)});
 const M=new THREE.Matrix4(),q=new THREE.Quaternion(),s=new THREE.Vector3(),v=new THREE.Vector3();
 for(const c of meshes){const im=new THREE.InstancedMesh(c.geometry,c.material,list.length);list.forEach((t,i)=>{q.setFromAxisAngle(UP,t[3]||0);s.setScalar(t[4]||1);v.set(t[0],t[1],t[2]);M.compose(v,q,s);im.setMatrixAt(i,M)});
  im.instanceMatrix.needsUpdate=true;im.castShadow=true;im.receiveShadow=true;im.frustumCulled=false;im.userData.keepGeo=true;m.add(im)}}
function eoNight(){const n=!!night;if(EO.night===n)return;EO.night=n;const M=EO.mats,each=(k,f)=>{for(const m of M[k]||[])f(m)};
 each('glassL',m=>{m.emissive.setHex(0xffb860);m.emissiveIntensity=n?1.35:0});
 each('lampG',m=>{m.emissive.setHex(0xffd88a);m.emissiveIntensity=n?2.6:.15});
 each('water',m=>{m.envMapIntensity=n?.5:1.4});
 for(const l of EO.lights)l.intensity=n?l.userData.i:0}
fnPlace('edinburgh_oldtown',{url:'models/edioldtown_fn.glb',
 hide(o){return !eoKeep(o)},
 put(m){EO.root=m;EO.mats={};EO.night=null;
  m.traverse(o=>{if(!o.isMesh)return;const mt=o.material,n=(mt.name||'').replace(/^eo_/,'');(EO.mats[n]=EO.mats[n]||[]).push(mt);
   if(/^(pave|setts|grass|path|court|soil)$/.test(n)){mt.polygonOffset=true;mt.polygonOffsetFactor=n==='pave'?3:n==='setts'?2:n==='grass'?1:0;mt.polygonOffsetUnits=mt.polygonOffsetFactor*2;o.castShadow=false}
   if(n==='water'){mt.envMapIntensity=1.4;o.castShadow=false}
   if(/^(glass|glassL|lampG|frame|trim|pot|gold|kerb|plinth|leafD|fl[A-Z]|door[A-Z]|shop[A-Z])$/.test(n))o.castShadow=false});
  eoInst(m,'proto_tree_a',EO_TREES.filter(t=>Math.floor(t[0]*7)%3).map(t=>[t[0],0,t[1],t[0]*1.7,t[2]]));
  eoInst(m,'proto_tree_b',EO_TREES.filter(t=>!(Math.floor(t[0]*7)%3)).map(t=>[t[0],0,t[1],t[0]*1.7,t[2]]));
  eoInst(m,'proto_lamp',EO_LAMPS.map(t=>[t[0],0,t[1],0,1]));
  eoInst(m,'proto_bush',EO_BUSHES.map(t=>[t[0],(EDC?ediGround(t[0],t[1]):0)-.2,t[1],t[0],t[2]*1.3]));
  // the Ross Fountain: hide the game's solid parts and its dark water, keep the animated veils
  EO.hid=[];if(EDC&&EDC.fGroup)for(const c of EDC.fGroup.children){if(c.visible&&c.material!==EDC.fMat){c.visible=false;EO.hid.push(c)}}
  // warm light by the fountain and two lamps that follow her round at night (no light by day)
  EO.lights=[];for(const [i,d] of[[5,18],[4,16],[4,16]]){const l=new THREE.PointLight(0xffc27a,0,d,1.6);l.userData.i=i;cityGroup.add(l);EO.lights.push(l)}
  if(EDC&&EDC.fountain)EO.lights[0].position.set(EDC.fountain[0],4.5,EDC.fountain[1]);
  eoNight();eoLamps(true)},
 undo(m){for(const c of EO.hid)c.visible=true;EO.hid=[];for(const l of EO.lights)l.parent&&l.parent.remove(l);EO.lights=[];EO.root=null;EO.mats={}}});
// the two following lights sit on the street lamps nearest to her (checked twice a second)
function eoLamps(force){if(!EO.lights.length)return;const t=performance.now();if(!force&&t-(EO.lt||0)<500)return;EO.lt=t;const P=her.position;
 const near=EO_LAMPS.map(l=>[l,Math.hypot(l[0]-P.x,l[1]-P.z)]).sort((a,b)=>a[1]-b[1]);
 for(let i=1;i<EO.lights.length;i++){const l=near[i-1]&&near[i-1][0];if(l)EO.lights[i].position.set(l[0],4.6,l[1])}}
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
