// ---------- v20: Mama's house in the Cartoon look ----------
// With Look = Cartoon, mama_house_in swaps its boxes for the Blender-built room: style B (13 Dec 2026) is
// models/mamahouse_B.glb from kit/mamahouse_B/p*.py (two Draco meshes, mhB_room and mhB_front, in game coordinates, so it
// goes in at the origin, unrotated); the older models/mamahouse_fn.glb still works if AS.amh points to it. Bright and
// Realistic keep the box room. Furniture against a wall now reaches the wall (no strip behind it for Tiger to drop into).
// Tiger's platforms (A2_PLATS) now match the real furniture: the old deep wall shelf is a tall corner cabinet
// plus a dresser (same top, same jump gaps), and the sofa arms and the four dining chairs are platforms too.
A2_PLATS.length=0;A2_PLATS.push(// x0,z0,x1,z1,top,colour
 [-6,2.4,-2,3.4,.5,0x8a6fb0],[-6,3.4,-2,4,1.05,0x7a5f9e],// sofa seat and back
 [-6.32,2.35,-6,4,.75,0x7a5f9e],[-2,2.35,-1.68,4,.75,0x7a5f9e],// sofa arms
 [-1.2,1.2,.2,2.2,.48,0x8a5a33],// coffee table
 [-8,-1.2,-6.6,1.6,2.05,0x6b4f3a],// bookshelf (built in, back to the wall)
 [-8,-5,-6.4,-2.7,2.75,0x6b4f3a],[-6.4,-5,-4.6,-3.6,2.75,0x6b4f3a],// corner cabinet and dresser (the old wall shelf)
 [-3.8,-5,3.4,-3.7,3.45,0xfff3e0],// tops of the kitchen cupboards
 [-3.8,-5,3.4,-3.4,.95,0xd9dde6],// the counter (lower, in front of them)
 [4.2,-5,5.4,-3.4,2.3,0xe6ebf2],// fridge
 [5.6,1,7.2,2.6,.75,0xa0703f],// dining table
 [5.75,.45,6.25,1,.5,0xc9a24a],[6.55,.45,7.05,1,.5,0xc9a24a],[5.75,2.6,6.25,3.15,.5,0xc9a24a],[6.55,2.6,7.05,3.15,.5,0xc9a24a]);// chairs
// a cup and a fish treat sat where the deep shelf used to reach: move them onto the dresser and the corner cabinet
{const _ht=a2HouseThings;a2HouseThings=function(){_ht();try{const c=A2.cups[1];if(c){c.z=-4.05;c.g.position.z=-4.05}
  const f=MS.a2fish&&MS.a2fish[2];if(f){f.x=-6.9;f.g.position.x=-6.9}}catch(e){dbgNote('house things',e)}}}
const MH={glb:null,loading:false,front:null,lights:[]};
{const _bh=a2BuildHouse;a2BuildHouse=function(){_bh();MH.front=null;MH.lights=[];
  if(typeof FN!=='undefined'&&FN.on){const old=cityGroup.children.slice();mhPut(old)}}}
function mhPut(old){const put=g=>{if(LOC!==A2.HOUSE)return;for(const o of old)o.parent&&o.parent.remove(o);const b=g.clone(true);
   b.traverse(o=>{o.userData.keepGeo=true;if(o.isMesh){o.castShadow=!/sky|cloud|lamp|glass|view|bulb|lightstrip/.test(o.material&&o.material.name||'');o.receiveShadow=true}
    // a soft clearcoat (glTF gives 0 = mirror-sharp, which put pin-point lamp dots on the cupboard doors)
    if(o.isMesh&&o.material&&o.material.clearcoat>0)o.material.clearcoatRoughness=Math.max(o.material.clearcoatRoughness||0,.35);
    if(o.name==='mh_front'||o.name==='mhB_front')MH.front=o});cityGroup.add(b);
   // daylight from the big window and two warm lamps, in place of the old orange point light
   const win=new THREE.PointLight(0xdcecff,7,14,1.3);win.position.set(6.6,2.4,3);cityGroup.add(win);
   const lamp=new THREE.PointLight(0xffe2b0,5,10,1.5);lamp.position.set(-4,2.6,2.6);cityGroup.add(lamp);
   const kit=new THREE.PointLight(0xfff0d8,4,9,1.5);kit.position.set(0,2.2,-1.2);cityGroup.add(kit);MH.lights=[win,lamp,kit]};
 if(MH.glb){put(MH.glb);return}if(MH.loading)return;MH.loading=true;
 gl.load(AS.amh||'models/mamahouse_B.glb',g=>{MH.glb=g.scene;MH.loading=false;put(g.scene)},undefined,e=>{MH.loading=false;console.warn('cartoon house',e);dbgNote('cartoon house',e)})}
// the front wall (with the door) steps aside when the camera is behind it, so it never blocks the view
{const _lt=lookTick;lookTick=function(){_lt();if(MH.front&&LOC===A2.HOUSE)MH.front.visible=camera.position.z<5.7}}
// switching the look while inside swaps the room too (mission things in cityGroup stay where they are)
{const _fs=fnSet;fnSet=function(on,keep){const was=FN.on;_fs(on,keep);if(was===FN.on||LOC!==A2.HOUSE)return;try{
  const mq=new Set(MS&&MS.objs?MS.objs:[]);
  if(FN.on){mhPut(cityGroup.children.filter(o=>!mq.has(o)))}
  else{const kept=cityGroup.children.filter(o=>mq.has(o)),pos=her.position.clone();for(const o of kept)o.traverse(c=>{c.userData.keepGeo=true});
   a2BuildHouse();for(const o of kept)cityGroup.add(o);her.position.copy(pos)}}catch(e){dbgNote('house look',e)}}}
