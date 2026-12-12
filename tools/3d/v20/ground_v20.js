// ---------- v20 ground: cartoon roads and paving (Look = Cartoon only) ----------
// The drawn ground (lookWorld) is tinted per region by streetV15 (paving beige, asphalt dark grey); under the Cartoon grade
// that grey turned the roads navy-black. With Look = Cartoon the asphalt gets a medium neutral grey with soft speckles and
// the paving gets big warm sandstone slabs, both untinted. Bright/Realistic get the region tint back.
const FNG={tex:{}};
function fnGroundTex(kind){if(FNG.tex[kind])return FNG.tex[kind];const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d'),R=(a,b)=>a+Math.random()*(b-a);
 const wrap=f=>{for(const ox of[-256,0,256])for(const oy of[-256,0,256]){x.save();x.translate(ox,oy);f();x.restore()}};
 const blob=(col,n,r0,r1)=>{for(let i=0;i<n;i++){const px=R(0,256),py=R(0,256),r=R(r0,r1);x.fillStyle=col();wrap(()=>{x.beginPath();x.arc(px,py,r,0,7);x.fill()})}};
 if(kind==='asphalt'){x.fillStyle='#777980';x.fillRect(0,0,256,256);blob(()=>`rgba(255,255,255,${R(.015,.03)})`,5,30,70);blob(()=>`rgba(255,255,255,${R(.1,.18)})`,30,.8,1.6);blob(()=>`rgba(40,40,48,${R(.06,.12)})`,18,.8,1.8)}
 else{// paving: 2x2 big slabs with soft rounded corners, warm sandstone, light grout
  x.fillStyle='#c9a274';x.fillRect(0,0,256,256);
  for(let i=0;i<2;i++)for(let j=0;j<2;j++){const h=R(32,40),s=R(62,74),l=R(76,82),px=i*128+4,py=j*128+4,w=120,r=10;
   x.fillStyle=`hsl(${h},${s}%,${l}%)`;x.beginPath();x.moveTo(px+r,py);x.arcTo(px+w,py,px+w,py+w,r);x.arcTo(px+w,py+w,px,py+w,r);x.arcTo(px,py+w,px,py,r);x.arcTo(px,py,px+w,py,r);x.fill();
   x.fillStyle='rgba(255,255,255,.18)';x.fillRect(px+8,py+6,w-16,5)}}
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;return FNG.tex[kind]=t}
function fnGround(){if(typeof MATS==='undefined'||!MATS||!MATS.asphalt)return;const on=typeof FN!=='undefined'&&FN.on;
 for(const k of['asphalt','paving']){const m=MATS[k];if(!m||!m.map)continue;const u=m.userData;if(u.fngTint==null)u.fngTint=m.color.getHex();
  if(on){if(!u.fngMine||m.map!==u.fngMine){const t=fnGroundTex(k).clone();t.repeat.copy(m.map.repeat);if(k==='paving')t.repeat.multiplyScalar(.5);t.needsUpdate=true;
     u.fngPrev=m.map;u.fngMine=t;m.map=t}m.color.set(0xffffff)}
  else{if(u.fngMine){if(m.map===u.fngMine){m.map=u.fngPrev;u.fngMine.dispose()}u.fngMine=null;u.fngPrev=null}m.color.setHex(u.fngTint)}}}
// remember each place's tint, then re-apply the cartoon ground if the look is on
{const _s=streetV15;streetV15=function(){const r=_s.apply(this,arguments);try{for(const k of['asphalt','paving']){const m=MATS[k];if(m){m.userData.fngTint=m.color.getHex();m.userData.fngMine=null}}fnGround()}catch(e){dbgNote('cartoon ground',e)}return r}}
{const _lt=lookTick;lookTick=function(){_lt();if(typeof FN!=='undefined'&&FN.on&&MATS&&MATS.asphalt&&MATS.asphalt.userData.fngMine!==MATS.asphalt.map){try{fnGround()}catch(e){dbgNote('cartoon ground',e)}}}}
{const _fs=fnSet;fnSet=function(on,keep){_fs(on,keep);try{fnGround()}catch(e){dbgNote('cartoon ground',e)}}}
// the places' own cartoon models carry their own road materials (dtfn_asphalt, ad_asphalt, …), some in a strong navy:
// bring them to the same neutral grey as the shared roads, once per loaded model
function fnRoadTone(root){root.traverse(o=>{if(!o.isMesh)return;for(const m of(Array.isArray(o.material)?o.material:[o.material])){
  if(!m||m.userData.fngRoad||!/asphalt|(^|_)road/i.test(m.name||''))continue;m.userData.fngRoad=1;
  const c=m.color,l=(c.r*.3+c.g*.59+c.b*.11);m.color.setRGB(.26+l*.15,.265+l*.15,.28+l*.15)}})}
{const _lt=lookTick;lookTick=function(){_lt();if(typeof FNP!=='undefined'&&FNP.root&&!FNP.root.userData.fngRoad){FNP.root.userData.fngRoad=1;try{fnRoadTone(FNP.root)}catch(e){dbgNote('cartoon roads',e)}}}}
