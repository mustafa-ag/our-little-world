// ---------- v18 look: Cartoon (default) or Realistic. Menu → Look ----------
// Cartoon = cel-shaded, ink-outlined characters · flat hand-drawn ground instead of photo textures · brighter, cleaner
// light and colour · a screen pass that smooths fine texture, bands the colour softly and inks strong edges.
const LOOK={on:true,pass:null,world:null,chars:0,n:0,tm:new Map(),tex:{}};
{let pref='1';try{pref=localStorage.getItem('olw3d_look')??'1'}catch(e){}LOOK.on=pref==='1';
 LOOK.pass=new ShaderPass({uniforms:{tDiffuse:{value:null},uRes:{value:new THREE.Vector2(innerWidth,innerHeight)},uInk:{value:1}},vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`uniform sampler2D tDiffuse;uniform vec2 uRes;uniform float uInk;varying vec2 vUv;
vec3 S(vec2 o){return texture2D(tDiffuse,vUv+o*2./uRes).rgb;}
float Y(vec3 c){return dot(c,vec3(.299,.587,.114));}
void main(){vec4 c0=texture2D(tDiffuse,vUv);vec3 c=c0.rgb;
 vec3 s0=S(vec2(-1.,-1.)),s1=S(vec2(0.,-1.)),s2=S(vec2(1.,-1.)),s3=S(vec2(-1.,0.)),s4=S(vec2(1.,0.)),s5=S(vec2(-1.,1.)),s6=S(vec2(0.,1.)),s7=S(vec2(1.,1.));
 // smooth fine texture but keep real edges (neighbours count less the more their colour differs)
 vec3 acc=c;float wt=1.;vec3 d;float w;
 d=s0-c;w=exp(-dot(d,d)*60.);acc+=s0*w;wt+=w;d=s1-c;w=exp(-dot(d,d)*60.);acc+=s1*w;wt+=w;d=s2-c;w=exp(-dot(d,d)*60.);acc+=s2*w;wt+=w;d=s3-c;w=exp(-dot(d,d)*60.);acc+=s3*w;wt+=w;
 d=s4-c;w=exp(-dot(d,d)*60.);acc+=s4*w;wt+=w;d=s5-c;w=exp(-dot(d,d)*60.);acc+=s5*w;wt+=w;d=s6-c;w=exp(-dot(d,d)*60.);acc+=s6*w;wt+=w;d=s7-c;w=exp(-dot(d,d)*60.);acc+=s7*w;wt+=w;
 vec3 col=acc/wt;float l=Y(col);
 col=clamp(mix(vec3(l),col,1.32),0.,1.);
 vec3 q=floor(col*8.+.5)/8.;col=mix(col,q,.35);
 float gx=-Y(s0)-2.*Y(s3)-Y(s5)+Y(s2)+2.*Y(s4)+Y(s7),gy=-Y(s0)-2.*Y(s1)-Y(s2)+Y(s5)+2.*Y(s6)+Y(s7);float ed=smoothstep(.9,2.,sqrt(gx*gx+gy*gy));
 col=mix(col,col*vec3(.24,.2,.22),ed*.65*uInk);
 gl_FragColor=vec4(col,c0.a);}`});
 LOOK.pass.enabled=LOOK.on;composer.addPass(LOOK.pass)}
function lookSet(on){LOOK.on=on;LOOK.pass.enabled=on;try{localStorage.setItem('olw3d_look',on?'1':'0')}catch(e){}try{skyApply()}catch(e){}}
// flat, hand-drawn ground: tiles seamlessly, one tile = the same area the photo texture covered
function lookTex(kind){if(LOOK.tex[kind])return LOOK.tex[kind];const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d'),R=(a,b)=>a+Math.random()*(b-a);
 const wrap=f=>{for(const ox of[-256,0,256])for(const oy of[-256,0,256]){x.save();x.translate(ox,oy);f();x.restore()}},blob=(col,n,r0,r1)=>{for(let i=0;i<n;i++){const px=R(0,256),py=R(0,256),r=R(r0,r1);x.fillStyle=col();wrap(()=>{x.beginPath();x.arc(px,py,r,0,7);x.fill()})}};
 if(kind==='paving'){x.fillStyle='#cdb892';x.fillRect(0,0,256,256);for(let i=0;i<2;i++)for(let j=0;j<2;j++){x.fillStyle=`hsl(${R(34,40)},${R(40,48)}%,${R(79,85)}%)`;x.fillRect(i*128+3,j*128+3,122,122)}}
 else if(kind==='concrete'){x.fillStyle='#cdc6ba';x.fillRect(0,0,256,256);blob(()=>`rgba(255,255,255,${R(.06,.14)})`,9,18,46)}
 else if(kind==='asphalt'){x.fillStyle='#676c7d';x.fillRect(0,0,256,256);blob(()=>`rgba(255,255,255,${R(.04,.09)})`,6,20,50);blob(()=>`rgba(30,32,45,${R(.08,.16)})`,24,2,4)}
 else if(kind==='grass'){x.fillStyle='#86c659';x.fillRect(0,0,256,256);blob(()=>`rgba(190,235,120,${R(.2,.35)})`,8,16,40);x.lineCap='round';x.lineWidth=3;for(let i=0;i<46;i++){const px=R(8,248),py=R(10,248);x.strokeStyle=Math.random()<.5?'#6fb24a':'#a6dc74';x.beginPath();x.moveTo(px,py);x.lineTo(px+R(-3,3),py-R(5,9));x.stroke()}}
 else{x.fillStyle='#f0dcae';x.fillRect(0,0,256,256);blob(()=>`rgba(255,246,214,${R(.25,.45)})`,8,16,44);blob(()=>`rgba(196,160,104,${R(.25,.4)})`,30,1.5,3)}
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;return LOOK.tex[kind]=t}
const LOOK_GROUND={paving:'paving',quay:'concrete',roof:'concrete',asphalt:'asphalt',grass:'grass',sand:'sand'};
function lookWorld(on){if(!MATS)return;for(const k in LOOK_GROUND){const m=MATS[k];if(!m||!m.map)continue;const u=m.userData;
  if(on&&!u.l0){u.l0={map:m.map,color:m.color.clone(),ns:m.normalScale?m.normalScale.clone():null};const t=lookTex(LOOK_GROUND[k]).clone();t.repeat.copy(m.map.repeat);t.needsUpdate=true;m.map=t;m.color.set(0xffffff);if(m.normalScale)m.normalScale.set(0,0)}
  else if(!on&&u.l0){m.map.dispose();m.map=u.l0.map;m.color.copy(u.l0.color);if(u.l0.ns)m.normalScale.copy(u.l0.ns);u.l0=null}}}
// characters: cel shading that keeps their own textures, plus an ink outline (a slightly fattened copy drawn inside-out)
function lookToon(m){let t=LOOK.tm.get(m);if(t)return t;t=new THREE.MeshToonMaterial({map:m.map||null,color:m.color?m.color.clone():new THREE.Color(0xffffff),gradientMap:TOON_G,side:m.side,transparent:m.transparent,alphaTest:m.alphaTest,opacity:m.opacity,
  depthWrite:m.depthWrite,vertexColors:m.vertexColors,emissive:new THREE.Color(m.map?0x2e2e2e:0x000000),emissiveMap:m.map||null});t.name=m.name;LOOK.tm.set(m,t);return t}
function lookInk(th){const m=new THREE.MeshBasicMaterial({color:0x2a1a12,side:THREE.BackSide});m.userData.th={value:th};m.onBeforeCompile=sh=>{sh.uniforms.uTh=m.userData.th;
  sh.vertexShader='uniform float uTh;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed+=normalize(normal)*uTh;')};m.customProgramCacheKey=()=>'olwInk';return m}
function lookChar(root,on){if(!root)return;const add=[];root.traverse(o=>{if(!o.isMesh||o.userData.ink||o.userData.outline)return;const m=o.material;if(!m||Array.isArray(m))return;
  if(on){if(!o.userData.m0){if(!m.isMeshStandardMaterial)return;o.userData.m0=m;o.userData.rs0=o.receiveShadow;o.receiveShadow=false;o.material=lookToon(m);
    // no ink shell on two-sided cloth (its inside faces would paint over the character) or on see-through hair
    if(o.isSkinnedMesh&&m.side!==THREE.DoubleSide&&!m.transparent&&!(m.alphaTest>0)&&!o.userData.inkMesh)add.push(o)}
   if(o.userData.inkMesh)o.userData.inkMesh.visible=true}
  else{if(o.userData.m0){o.material=o.userData.m0;o.userData.m0=null;o.receiveShadow=!!o.userData.rs0}if(o.userData.inkMesh)o.userData.inkMesh.visible=false}});
 for(const o of add){try{const g=o.geometry;if(!g.boundingBox)g.computeBoundingBox();const s=g.boundingBox.getSize(new THREE.Vector3()),h=Math.max(s.x,s.y,s.z)||1.7;
   const k=new THREE.SkinnedMesh(g,lookInk(h/1.7*.011*(o.userData.inkK||1)));k.userData.ink=1;k.userData.keepGeo=true;k.frustumCulled=false;o.add(k);k.bind(o.skeleton,o.bindMatrix);o.userData.inkMesh=k}catch(e){dbgNote('ink',e)}}}
function lookOne(g,on){if(g&&g.userData.lk!==on){g.userData.lk=on;try{lookChar(g,on)}catch(e){dbgNote('look chars',e)}}}
function lookChars(on){lookOne(her,on);if(MM.ready)lookOne(MM.inner,on);for(const g of PPL.list)lookOne(g,on)}
// light and colour: on top of each region's preset
{const _sa=skyApply;skyApply=function(){_sa();if(!LOOK.on||!sun)return;try{
  if(!night){renderer.toneMappingExposure*=1.16;hemiL.intensity=Math.max(.75,hemiL.intensity*1.45);sun.intensity*=.92;scene.fog.density*=.6;SKYU.uFogQ.value.w*=.55;bloom.strength*=.6}
  else hemiL.intensity*=1.5;
  if(SKY.grade){const g=SKY.grade.uniforms;g.uSat.value*=1.12;g.uCon.value*=.97;g.uVig.value*=.5}}catch(e){dbgNote('look sky',e)}}}
function lookTick(){if(LOOK.on){LOOK.pass.uniforms.uRes.value.set(renderer.domElement.width,renderer.domElement.height);LOOK.pass.uniforms.uInk.value=night?.15:1}
 if(MATS&&LOOK.world!==LOOK.on){LOOK.world=LOOK.on;try{lookWorld(LOOK.on);skyApply()}catch(e){dbgNote('look world',e)}}
 if(her)lookChars(LOOK.on)}
