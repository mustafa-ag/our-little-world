// ---------- v20 (interiors): Home · Apartment 1701 in the Cartoon look ----------
// With Look = Cartoon, the flat swaps its boxes for the Blender-built home (tools/3d/kit/style_home_fn.py ->
// models/home_fn.glb, game coordinates, added at the origin). The room keeps its size (x -5.5..5.5, z -4..4); the
// furniture gets collision boxes (HM_BLDS), and the sliding door in the window wall opens onto a balcony she can walk on.
// The city outside is part of the model; at night its windows light up (hmNight). Shop furniture placed with Edit
// (S.home) is still saved and counted for "Make It Yours", but in this look the room comes furnished, so those
// simple pieces are hidden.
const HM={front:null,lights:[],blds:[],saved:[],land:null,mats:{},root:null};
// x0,z0,x1,z1,h : sofa, chaise, coffee table, cat tree, plants, cat bed, console, bookshelf, island, stools, kitchen,
// fridge, little dining table, entry bench, the fig by the door; the balcony rails, chairs, table and pots
const HM_BLDS=[[-5.4,.85,-1.55,2.0,.9],[-5.4,-.95,-4.25,.85,.9],[-3.6,-.95,-2.4,.25,.45],[-5.25,-3.7,-4.25,-2.7,1.8],
 [-2.8,-3.9,-1.9,-2.9,1.4],[4.95,-2.3,5.45,-1.8,1.2],[-1.75,-3.05,-.85,-2.15,.3],[-4.65,2.05,-2.15,2.45,1.1],[-5.5,2.3,-5.08,3.9,2.0],
 [2.35,-.68,3.58,1.68,1],[1.8,-.45,2.2,1.45,.8],[4.8,-1.65,5.5,2.6,2.5],[4.7,2.6,5.5,3.8,2.15],[3.65,-3.35,5.2,-2.45,.95],
 [.95,3.5,2.25,4,.6],[-.75,-3.95,.15,-3.0,1.6],
 [-.5,-6.4,-.35,-4.2,1.05],[-.5,-6.4,5.5,-6.25,1.05],[5.35,-6.4,5.5,-4.2,1.05],[.4,-6.05,1.5,-4.95,.8],[3.3,-6.05,4.4,-4.95,.8],
 [4.65,-5.05,5.3,-4.45,.5],[-.3,-6.25,.5,-5.45,1.4],[4.55,-6.25,5.35,-5.45,1.3],[-.35,-4.95,.25,-4.45,.5]];
const hmBox=([x0,z0,x1,z1,h])=>({r:[[x0,z0],[x1,z0],[x1,z1],[x0,z1]],bb:[x0,z0,x1,z1],h,hm:1});
function hmNight(){if(!HM.root)return;const n=!!night,M=HM.mats;
 if(M.tw_win){M.tw_win.emissive.setHex(0xffd08a);M.tw_win.emissiveIntensity=n?.85:0;M.tw_win.color.copy(M.tw_win.userData.c0).multiplyScalar(n?.25:1)}
 for(const k of['tw_win2','tw_glass','tw_glassg','tw_stone','tw_white','tw_silver','tw_lowA','tw_lowB','tw_ground','tw_road','tw_park','tw_lake'])if(M[k]){M[k].color.copy(M[k].userData.c0).multiplyScalar(n?.3:1)}
 if(M.tw_beacon)M.tw_beacon.emissiveIntensity=n?6:1;
 if(M.lamp)M.lamp.emissiveIntensity=n?1.2:1.6;
 const [win,arc,tl,pend,lan]=HM.lights;if(win){win.intensity=n?.8:4;win.color.setHex(n?0x7088c0:0xdcecff);arc.intensity=n?2.5:3;tl.intensity=n?1.5:1.6;pend.intensity=n?2:2.4;lan.intensity=n?2:.4}}
fnPlace('home',{url:AS.ahm||'models/home_fn.glb',
 hide(o){if(o.userData.hmMine)return false;return o.isLight||(o.isMesh&&!o.isSkinnedMesh&&o.geometry&&/Box|Plane/.test(o.geometry.type))||!!o.userData.hmFurn},
 put(m){HM.root=m;HM.front=m.getObjectByName('hm_front')||null;HM.mats={};
  m.traverse(o=>{if(!o.isMesh)return;const n=(o.material&&o.material.name)||'';
   if(/glass|tw_|rail/.test(n)||o.name.startsWith('hm_tw_'))o.castShadow=false;
   if(/^hm_tw_/.test(n)){o.receiveShadow=false;o.material.fog=false}
   const k=n.replace(/^hm_/,'');if(!HM.mats[k]){HM.mats[k]=o.material;o.material.userData.c0=o.material.color.clone()}});
  // collision for the furniture (the shop pieces' boxes go while this look is on), the balcony as walkable ground,
  // and a gap in the window wall's collision where the sliding door stands open
  HM.saved=blds.filter(b=>b.h===1&&!b.hm);for(const b of HM.saved)blds.splice(blds.indexOf(b),1);
  const back=blds.find(b=>b.bb[1]===-4&&b.bb[3]===-3.8&&b.bb[0]===-5.5);
  if(back){HM.back=back;blds.splice(blds.indexOf(back),1)}
  HM.blds=HM_BLDS.map(hmBox).concat([hmBox([-5.5,-4.3,.85,-3.8,3.1]),hmBox([2.85,-4.3,5.5,-3.8,3.1])]);blds.push(...HM.blds);
  HM.land={p:[[[-.4,-6.3],[5.4,-6.3],[5.4,-3.9],[-.4,-3.9]]],bb:[-.4,-6.3,5.4,-3.9]};lands.push(HM.land);
  // light: cool daylight from the window wall, the arc lamp, the table lamp, the island pendants, the balcony lantern
  const L=(c,i,d,x,y,z)=>{const l=new THREE.PointLight(c,i,d,1.4);l.position.set(x,y,z);l.userData.hmMine=1;cityGroup.add(l);return l};
  HM.lights=[L(0xdcecff,4,16,.5,1.6,-2.4),L(0xffd9a0,3.5,8,-2.3,1.8,1.6),L(0xffd9a0,2,6,-4.15,1.3,2.25),L(0xffe2b0,3,8,3,1.8,.45),L(0xffc070,.6,4,5,.4,-5.2)];
  hmNight()},
 undo(m){for(const l of HM.lights)l.parent&&l.parent.remove(l);HM.lights=[];
  for(const b of HM.blds){const i=blds.indexOf(b);if(i>=0)blds.splice(i,1)}HM.blds=[];
  if(LOC==='home'){blds.push(...HM.saved);if(HM.back)blds.push(HM.back)}HM.saved=[];HM.back=null;
  if(HM.land){const i=lands.indexOf(HM.land);if(i>=0)lands.splice(i,1);HM.land=null}
  // she may be out on the balcony: bring her back in
  if(LOC==='home'&&her&&her.position.z<-3.7)her.position.set(1.8,0,-3.2);
  HM.root=null;HM.front=null}});
{const _f=furniture;furniture=function(id){const g=_f(id);g.userData.hmFurn=1;return g}}
{const _sn=setNight;setNight=function(on){_sn(on);try{if(FNP.loc==='home')hmNight()}catch(e){dbgNote('home night',e)}}}
// the front wall (with the door) steps aside when the camera is behind it
// and the camera stays under the ceiling while it is over the flat (the ceiling is one-sided, but the view from above
// the walls was not nice)
{const _lt=lookTick;lookTick=function(){_lt();if(FNP.loc!=='home'||!HM.root)return;if(HM.front)HM.front.visible=camera.position.z<3.85;
  const c=camera.position;if(c.y>2.95&&Math.abs(c.x)<5.8&&c.z>-6.6&&c.z<4.4){c.y=2.95;camera.lookAt(dlg&&dlg.who?camLook:tgt)}}}

// ---------- v20 (interiors): Yas Mall (Baba's Card) in the Cartoon look ----------
// tools/3d/kit/style_mall_fn.py -> models/mall_fn.glb (game coordinates). Everything buildMall made inside the mall is
// hidden (Baba's garden far outside, x > 30, stays for the till cutscene); the game's walls, pillars, kiosks and till keep
// their collision. New solid things get their own: the fountain (in place of the middle planter), the two escalators,
// the atrium palms and benches.
const YM={blds:[],lights:[],root:null};
const YM_BLDS=[[-2.45,41.6,2.45,46.4,.7],[-12.6,88.6,-10.2,100.9,6],[10.2,88.6,12.6,100.9,6],
 [-8.75,91.25,-7.25,92.75,1.5],[7.25,91.25,8.75,92.75,1.5],[-8.75,105.25,-7.25,106.75,1.5],[7.25,105.25,8.75,106.75,1.5],
 [-9.05,95.6,-7.95,98.4,.6],[7.95,95.6,9.05,98.4,.6]];
fnPlace(MALL,{url:AS.aym||'models/mall_fn.glb',
 hide(o){return !!o.userData.ymOld&&o.position.x<30},
 put(m){YM.root=m;m.traverse(o=>{if(!o.isMesh)return;const n=(o.material&&o.material.name)||'';
   if(/^ym_roof_/.test(o.name)||/glass/.test(n)){o.castShadow=false}});
  YM.blds=YM_BLDS.map(([x0,z0,x1,z1,h])=>({r:[[x0,z0],[x1,z0],[x1,z1],[x0,z1]],bb:[x0,z0,x1,z1],h,ym:1}));blds.push(...YM.blds);
  // the middle planter's old box is inside the fountain's: harmless, left as it is
  const L=(c,i,d,x,y,z)=>{const l=new THREE.PointLight(c,i,d,1.2);l.position.set(x,y,z);l.userData.ymMine=1;cityGroup.add(l);return l};
  YM.lights=[L(0xfff0d8,8,30,0,6.5,16),L(0xfff0d8,8,30,0,6.5,44),L(0xfff0d8,8,30,0,6.5,72),L(0xfff0d8,10,34,0,8,98)]},
 undo(m){for(const l of YM.lights)l.parent&&l.parent.remove(l);YM.lights=[];for(const b of YM.blds){const i=blds.indexOf(b);if(i>=0)blds.splice(i,1)}YM.blds=[];YM.root=null}});
// mark what buildMall itself made (markers, people and mission things added later are never hidden)
{const _bm=buildMall;buildMall=function(){const r=_bm.apply(this,arguments);for(const o of cityGroup.children)o.userData.ymOld=1;return r}}
