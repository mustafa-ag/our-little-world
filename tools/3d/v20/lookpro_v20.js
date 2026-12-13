// ---------- v20 lookpro: the target look, step 1 (render pass) and step 2 (painted material library) ----------
// Only with Look = Cartoon (FN.on) and only in the places listed in LP.where (proof: Silicon Oasis; '*' = everywhere).
// Bright / Realistic, and Cartoon in other places, stay exactly as they were: every change below is undone when it turns off.
//  - Render: ambient occlusion (the game's GTAOPass, tuned), a deep-blue gradient sky with big painted cumulus clouds
//    (one draw call of camera-facing cards round the horizon), blue-lilac aerial haze, a higher warm sun, a stronger
//    sky-blue fill, bloom and grade tuned. Phones/tablets (SKY.tier) and Graphics = Fast use the low path: no AO, a
//    smaller texture atlas, a single-projection material shader.
//  - Painted materials: models/tex/paint_atlas.jpg (16 painted tileable detail maps, baked in Blender by
//    tools/3d/kit/style_paintlib.py) uploaded as ONE texture array; every cartoon-model material is matched by name
//    (wall/plaster, brick, stone, roof tiles, slate, wood, paving, asphalt, grass, sand, metal, fabric, foliage, tile,
//    cobbles, bark) and gets the detail in WORLD space (triplanar; roofs follow their slope), multiplied over its own
//    colour, plus a top-light gradient, a darker base near the ground, brightened edges (curvature from the normals)
//    and roughness variation. No model is rebuilt: the shader is added with onBeforeCompile and removed again.
//  - lookproRim(mat,{color,amt,pow}) adds a fresnel rim light to any material (for the characters); lookproRimOff(mat).
const LP={where:['dubai_oasis'],on:false,q:'high',tex:null,texQ:null,texLoading:false,mats:new Map(),scanN:-1,scanRoot:null,scanT:0,
 clouds:null,gtao0:null,env:false,
 U:{uLpTex:{value:null},uLpQ:{value:1}},
 rimU:{uRimSunV:{value:new THREE.Vector3(0,1,0)},uRimDay:{value:1}}};
function lpWanted(){return typeof FN!=='undefined'&&FN.on&&(LP.where.includes('*')||LP.where.includes(LOC))}
function lpQuality(){return SKY.tier==='desktop'&&high?'high':'low'}

// ---- painted material categories: [atlas layer, metres per tile, detail strength, mapping (0 triplanar, 1 slope), base darkening, edge light, top light]
const LP_CAT={plaster:[0,2.6,1.05,0,1,.16,.08],brick:[1,1.2,1.2,0,1,.12,.08],stone:[2,2.4,1.2,0,1,.16,.08],rooftile:[3,1.7,1.3,1,0,.12,.06],
 slate:[4,1.6,1.2,1,0,.1,.06],wood:[5,1.4,1.2,0,.6,.16,.08],paving:[6,2.6,1.1,0,0,.06,0],asphalt:[7,4,.9,0,0,0,0],grass:[8,2.6,1.1,0,0,0,0],
 sand:[9,4,.9,0,0,0,0],metal:[10,1.6,.7,0,.3,.28,.06],fabric:[11,1.1,.8,0,0,.12,.1],foliage:[12,1.3,1.2,0,0,.05,.3],ceramic:[13,1.2,.6,0,0,.1,.04],
 cobble:[14,1.3,.85,0,0,.05,0],bark:[15,1,.9,0,0,.1,.1]};
const LP_SKIP=/glass|lit\b|Lit$|Lit[A-Z]|glow|led\b|Led|LED|lamp|bulb|sign|water|pool|sea\b|lake|flow|flower|^fl[A-Z]|skin|eye|lash|sky|cloud|lobby|fire|star|moon|beacon|screen|^win|cafeWarm|bloom|shopglass|mirror|dial|night/;
const LP_RULES=[[/brick|stock|redb/i,'brick'],[/slate|shingle|lead/i,'slate'],[/roof|terra|tileR|^cr[A-C]/i,'rooftile'],
 [/sett|cobble/i,'cobble'],[/pave|paving|path|court|quay/i,'paving'],[/tile|ceramic|inlay|marble/i,'ceramic'],[/asphalt|road|track|tw_road/i,'asphalt'],
 [/grass|lawn|moss|park|privet|hill/i,'grass'],[/sand|soil|dirt|ground/i,'sand'],[/trunk|bark/i,'bark'],
 [/leaf|palm|boug|olive|fir\b|firL|oak$|foliage|hedge|bush|shrub|crown/i,'foliage'],
 [/stone|rock|goth|plinth|kerb|curb|sill|coping|concrete|portland|bunker|dish/i,'stone'],
 [/wood|plank|timber|oak|deck|door|shut|cab\b|rattan|crate/i,'wood'],
 [/steel|iron|metal|pole|chrome|gold|silver|burj|^ac$|fridge|solar|tank|rail/i,'metal'],
 [/awn|umb|canvas|curt|fabric|cloth|sofa|pil[A-Z]|rug|carpet|shade|flag|blanket|duvet|sheet|knit|towel|skirt|coat|cushion|pillow|foam/i,'fabric']];
// name -> category (prefix like nb_/dtfn_/eo_f_ and Blender's .001 are ignored); dflt: what an unmatched cartoon-model material gets
function lookproCat(name,dflt){if(!name)return dflt||null;const n=name.replace(/\.\d+$/,'').replace(/^[a-z0-9]+_/i,'').replace(/^f_/,'');
 if(LP_SKIP.test(n))return null;for(const [r,c] of LP_RULES)if(r.test(n))return c;return dflt||null}

// ---- the texture array (one GPU texture, 16 layers, repeat-wrapped and mip-mapped)
function lpTexLoad(){const q=lpQuality();if(LP.texLoading||(LP.tex&&LP.texQ===q))return;LP.texLoading=true;
 const url=(AS&&AS.base||'')+'models/tex/'+(q==='high'?'paint_atlas.jpg':'paint_atlas_256.jpg');
 new THREE.ImageLoader().load(url,img=>{LP.texLoading=false;try{const W=img.width,T=W/4,c=document.createElement('canvas');c.width=c.height=W;
   const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(img,0,0);const src=x.getImageData(0,0,W,W).data,out=new Uint8Array(T*T*4*16);
   for(let L=0;L<16;L++){const ox=(L%4)*T,oy=Math.floor(L/4)*T;for(let r=0;r<T;r++){const s=((oy+r)*W+ox)*4;out.set(src.subarray(s,s+T*4),(L*T+r)*T*4)}}
   const t=new THREE.DataArrayTexture(out,T,T,16);t.format=THREE.RGBAFormat;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.LinearFilter;
   t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=q==='high'?8:2;t.colorSpace=THREE.NoColorSpace;t.needsUpdate=true;
   if(LP.tex)LP.tex.dispose();LP.tex=t;LP.texQ=q;LP.U.uLpTex.value=t}catch(e){dbgNote('lookpro tex',e)}},undefined,e=>{LP.texLoading=false;dbgNote('lookpro tex',e)})}

// ---- the painted-material shader (added to MeshStandard/Physical materials; same code for all -> one program per base shader)
const LP_V=['#include <common>','#include <common>\nvarying vec3 vLpW;varying vec3 vLpN;',
 '#include <fog_vertex>',`{vec4 lpw=vec4(transformed,1.);vec3 lpn=objectNormal;
#ifdef USE_INSTANCING
lpw=instanceMatrix*lpw;lpn=mat3(instanceMatrix)*lpn;
#endif
lpw=modelMatrix*lpw;vLpW=lpw.xyz;vLpN=normalize(mat3(modelMatrix)*lpn);}
#include <fog_vertex>`];
const LP_F_PARS=`varying vec3 vLpW;varying vec3 vLpN;uniform highp sampler2DArray uLpTex;uniform float uLpQ;uniform vec4 uLpM;uniform vec4 uLpA;
vec3 lpTri(vec3 p,vec3 n,float L){vec3 w=pow(abs(n),vec3(4.));w/=dot(w,vec3(1.));
 if(uLpQ<.5){vec2 uv=w.y>max(w.x,w.z)?p.xz:(w.x>w.z?vec2(p.z*sign(n.x),-p.y):vec2(-p.x*sign(n.z),-p.y));return texture(uLpTex,vec3(uv,L)).rgb;}
 return texture(uLpTex,vec3(p.z*sign(n.x),-p.y,L)).rgb*w.x+texture(uLpTex,vec3(p.xz,L)).rgb*w.y+texture(uLpTex,vec3(-p.x*sign(n.z),-p.y,L)).rgb*w.z;}`;
// uLpM: x layer, y 1/metres-per-tile, z mapping (1 = follow the slope, for roofs), w layer for flat parts of a roof
// uLpA: x detail strength, y base darkening, z edge light, w top light
const LP_F_MAP=`#include <map_fragment>
vec3 lpD=vec3(.5);
{vec3 n=normalize(vLpN);vec3 p=vLpW*uLpM.y;
 if(uLpM.z>.5&&abs(n.y)<.985&&abs(n.y)>.05){vec3 h=normalize(vec3(-n.z,0.,n.x));vec3 dn=normalize(vec3(0.,-1.,0.)+n*n.y);lpD=texture(uLpTex,vec3(dot(p,h),dot(p,dn),uLpM.x)).rgb;}
 else lpD=lpTri(p,n,(uLpM.z>.5&&abs(n.y)>=.985)?uLpM.w:uLpM.x);
 vec3 big=texture(uLpTex,vec3(vLpW.xz*.031+vLpW.y*.017,0.)).rgb;                       // large soft colour variation
 diffuseColor.rgb*=mix(vec3(1.),lpD*2.,uLpA.x)*mix(1.,big.g*2.,.3*min(uLpA.x,1.));
 diffuseColor.rgb*=1.+uLpA.w*n.y;                         // top-lit (painted) gradient
 if(uLpA.w>.2)diffuseColor.rgb*=mix(vec3(.86,.9,1.06),vec3(1.06,1.04,.9),n.y*.5+.5);  // foliage: yellow-lit tops, cool undersides
 diffuseColor.rgb*=mix(1.,mix(.8,1.,smoothstep(.05,1.6,vLpW.y))*mix(1.,1.04,smoothstep(2.,10.,vLpW.y)),uLpA.y);  // darker base, lighter tops
 vec3 fn=fwidth(n);float fp=length(fwidth(vLpW))+1e-4;float curv=length(fn)/fp;      // curvature: bevels and rounded edges
 float edge=smoothstep(1.2,5.,curv)*smoothstep(60.,20.,length(vLpW-cameraPosition));
 diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*1.35+.04,edge*uLpA.z);}`;
const LP_F_ROUGH=`#include <roughnessmap_fragment>
roughnessFactor=clamp(roughnessFactor*mix(.8,1.2,dot(lpD,vec3(.333))*2.-.5),.04,1.);`;
function lookproPaint(m,cat,o={}){if(!m||!(m.isMeshStandardMaterial)||LP.mats.has(m))return false;const k=LP_CAT[cat];if(!k)return false;
 const u={uLpM:{value:new THREE.Vector4(k[0],1/(o.size||k[1]),k[3],k[3]?(cat==='slate'?2:0):k[0])},uLpA:{value:new THREE.Vector4(o.str!=null?o.str:k[2],o.base!=null?o.base:k[4],o.edge!=null?o.edge:k[5],o.top!=null?o.top:k[6])}};
 const prev={obc:m.onBeforeCompile,key:m.customProgramCacheKey,had:Object.prototype.hasOwnProperty.call(m,'onBeforeCompile'),hadK:Object.prototype.hasOwnProperty.call(m,'customProgramCacheKey'),cat};
 prev.u=u;LP.mats.set(m,prev);
 m.onBeforeCompile=function(sh,r){if(prev.obc)prev.obc.call(this,sh,r);sh.uniforms.uLpTex=LP.U.uLpTex;sh.uniforms.uLpQ=LP.U.uLpQ;sh.uniforms.uLpM=u.uLpM;sh.uniforms.uLpA=u.uLpA;
  sh.vertexShader=sh.vertexShader.replace(LP_V[0],LP_V[1]).replace(LP_V[2],LP_V[3]);
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\n'+LP_F_PARS).replace('#include <map_fragment>',LP_F_MAP).replace('#include <roughnessmap_fragment>',LP_F_ROUGH)};
 m.customProgramCacheKey=function(){return (prev.key?prev.key.call(this):'')+'|lp1'};m.needsUpdate=true;return true}
function lookproUnpaint(m){const p=LP.mats.get(m);if(!p)return;LP.mats.delete(m);
 if(p.had)m.onBeforeCompile=p.obc;else delete m.onBeforeCompile;if(p.hadK)m.customProgramCacheKey=p.key;else delete m.customProgramCacheKey;m.needsUpdate=true}
// find what to paint: the place's cartoon model (unmatched names -> plaster), the shared cartoon kit and the ground (named matches only)
function lpScan(){if(!LP.tex)return;const seen=new Set(),root=FNP&&FNP.root;
 const one=(m,dflt)=>{if(!m||seen.has(m))return;seen.add(m);if(!m.isMeshStandardMaterial||LP.mats.has(m))return;
  if(m.transparent&&m.opacity<.95)return;if(m.emissive&&m.emissiveIntensity>0&&(m.emissive.r+m.emissive.g+m.emissive.b)>.05)return;
  const c=lookproCat(m.name,dflt);if(c)lookproPaint(m,c)};
 if(root)root.traverse(o=>{if(o.isMesh&&!o.isSkinnedMesh)for(const m of[].concat(o.material))one(m,'plaster')});
 const ppl=new Set(typeof people!=='undefined'?people:[]);
 for(const c of cityGroup.children){if(c===root||ppl.has(c)||!c.visible)continue;c.traverse(o=>{if(o.isMesh&&!o.isSkinnedMesh)for(const m of[].concat(o.material))one(m,null)})}
 // the drawn ground (shared MATS): no base darkening (it is all at y = 0), its own canvas pattern stays on top
 if(MATS){const G={paving:['sand',{str:.45,size:3}],quay:['stone',{str:.5}],asphalt:['asphalt',{}],grass:['grass',{}],sand:['sand',{}]};
  for(const k in G){const m=MATS[k];if(m)lookproPaint(m,G[k][0],Object.assign({base:0,edge:0,top:0},G[k][1]))}}
 LP.scanN=cityGroup.children.length;LP.scanRoot=root}

// ---- rim light (fresnel) for characters: lookproRim(mat,{color:0xfff0dc,amt:.55,pow:3}); brighter on the side away from the sun
function lookproRim(m,o={}){if(!m||m.userData.lpRim)return;const u={uRimCol:{value:new THREE.Color(o.color!=null?o.color:0xfff0dc)},uRimAmt:{value:o.amt!=null?o.amt:.55},uRimPow:{value:o.pow||3}};
 const prev={obc:m.onBeforeCompile,key:m.customProgramCacheKey,had:Object.prototype.hasOwnProperty.call(m,'onBeforeCompile'),hadK:Object.prototype.hasOwnProperty.call(m,'customProgramCacheKey')};m.userData.lpRim={u,prev};
 m.onBeforeCompile=function(sh,r){if(prev.obc)prev.obc.call(this,sh,r);Object.assign(sh.uniforms,u,LP.rimU);
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uRimCol;uniform float uRimAmt;uniform float uRimPow;uniform vec3 uRimSunV;uniform float uRimDay;')
   .replace('#include <opaque_fragment>',`{vec3 rv=normalize(vViewPosition);float rf=pow(1.-clamp(dot(normal,rv),0.,1.),uRimPow);
 float side=.45+.55*clamp(dot(normal,-uRimSunV)*.5+.5+dot(normal,uRimSunV)*.25,0.,1.);
 outgoingLight+=uRimCol*rf*uRimAmt*side*mix(.35,1.,uRimDay);}
#include <opaque_fragment>`)};
 m.customProgramCacheKey=function(){return (prev.key?prev.key.call(this):'')+'|lprim'};m.needsUpdate=true}
function lookproRimOff(m){const r=m&&m.userData.lpRim;if(!r)return;const p=r.prev;if(p.had)m.onBeforeCompile=p.obc;else delete m.onBeforeCompile;
 if(p.hadK)m.customProgramCacheKey=p.key;else delete m.customProgramCacheKey;delete m.userData.lpRim;m.needsUpdate=true}
window.lookproRim=lookproRim;window.lookproRimOff=lookproRimOff;window.lookproCat=lookproCat;

// ---- painted cumulus clouds: 4 cloud paintings on a canvas, ~22 cards round the horizon, one draw call
function lpCloudTex(){const W=1024,H=512,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');let sd=7;const R=()=>(sd=(sd*16807)%2147483647)/2147483647;
 for(let k=0;k<4;k++){const ox=(k%2)*512,oy=Math.floor(k/2)*256,cw=512,ch=256,base=oy+ch*.8;
  const puffs=[];const n=9+Math.floor(R()*5);
  for(let i=0;i<n;i++){const t=i/(n-1),px=ox+cw*(.14+.72*t)+(R()-.5)*30,hump=Math.sin(t*Math.PI);const r=ch*(.13+.2*hump*(.6+.5*R()));puffs.push([px,base-r*.55-hump*ch*.16*R(),r])}
  for(let i=0;i<5;i++){const t=.25+.5*R();puffs.push([ox+cw*t,base-ch*(.32+.18*R()),ch*(.16+.1*R())])}
  puffs.sort((a,b)=>b[1]-a[1]);// lower puffs first, upper ones painted over them
  x.save();x.beginPath();x.rect(ox,oy,cw,ch);x.clip();
  for(const [px,py,r] of puffs){const g=x.createRadialGradient(px-r*.25,py-r*.45,r*.1,px,py,r*1.02);
   g.addColorStop(0,'rgb(255,255,255)');g.addColorStop(.5,'rgb(240,240,240)');g.addColorStop(.8,'rgb(190,190,190)');g.addColorStop(1,'rgb(165,165,165)');
   x.fillStyle=g;x.beginPath();x.arc(px,py,r,0,7);x.fill()}
  // flat, shaded underside
  x.globalCompositeOperation='destination-out';x.fillStyle='#000';x.fillRect(ox,base,cw,ch);x.globalCompositeOperation='source-atop';
  const gb=x.createLinearGradient(0,base-ch*.3,0,base);gb.addColorStop(0,'rgba(90,90,90,0)');gb.addColorStop(1,'rgba(90,90,90,.75)');x.fillStyle=gb;x.fillRect(ox,oy,cw,ch);
  x.restore();x.globalCompositeOperation='source-over'}
 // soften the silhouette a touch
 const c2=document.createElement('canvas');c2.width=W;c2.height=H;const y=c2.getContext('2d');y.filter='blur(.6px)';y.drawImage(c,0,0);
 const t=new THREE.CanvasTexture(c2);t.colorSpace=THREE.NoColorSpace;t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;return t}
function lpCloudsBuild(){const N=22,P=[],UV=[],I=[];let sd=11;const R=()=>(sd=(sd*16807)%2147483647)/2147483647;const D=3200;
 for(let i=0;i<N;i++){const az=i/N*Math.PI*2+(R()-.5)*.22,el=THREE.MathUtils.degToRad(6+R()*26),w=D*(.34+.34*R())*(1-el*.5),h=w*.5,k=Math.floor(R()*4);
  const d=new THREE.Vector3(Math.cos(el)*Math.sin(az),Math.sin(el),Math.cos(el)*Math.cos(az)),c=d.clone().multiplyScalar(D);
  const r=new THREE.Vector3(Math.cos(az),0,-Math.sin(az)),up=new THREE.Vector3().crossVectors(d,r).normalize().negate();if(up.y<0)up.negate();
  const b=P.length/3;for(const [sx,sy] of[[-1,-.2],[1,-.2],[1,.8],[-1,.8]]){P.push(c.x+r.x*sx*w/2+up.x*sy*h,c.y+r.y*sx*w/2+up.y*sy*h,c.z+r.z*sx*w/2+up.z*sy*h)}
  const u0=(k%2)*.5,v0=Math.floor(k/2)*.5,vb=1-v0-.5,vt=1-v0;UV.push(u0,vb,u0+.5,vb,u0+.5,vt,u0,vt);// the painting's flat base (80% down) sits on the card's centre line
  I.push(b,b+1,b+2,b,b+2,b+3)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(UV,2));g.setIndex(I);
 const m=new THREE.ShaderMaterial({uniforms:Object.assign({tC:{value:lpCloudTex()},uLit:{value:new THREE.Color(1,.97,.93)},uShade:{value:new THREE.Color(.62,.64,.8)},uA:{value:1}},SKYU),
  transparent:true,depthWrite:false,fog:false,side:THREE.DoubleSide,
  vertexShader:'varying vec2 vUv;varying vec3 vD;void main(){vUv=uv;vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`${SKY_GLSL}
uniform sampler2D tC;uniform vec3 uLit;uniform vec3 uShade;uniform float uA;varying vec2 vUv;varying vec3 vD;
void main(){vec4 t=texture2D(tC,vUv);if(t.a<.01)discard;vec3 d=normalize(vD);float s=max(dot(d,uSunDir),0.);
 vec3 c=mix(uShade,uLit,smoothstep(.25,.95,t.r));c+=uSunCol*pow(s,6.)*.12*(1.-uSkyP.x);
 c=mix(c,skyCol(vec3(d.x,.02,d.z),1.),smoothstep(.12,.0,d.y)*.5);       // low clouds sink into the haze
 gl_FragColor=vec4(c,t.a*uA*smoothstep(.0,.03,d.y));
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`});
 const mesh=new THREE.Mesh(g,m);mesh.frustumCulled=false;mesh.renderOrder=-999990;mesh.userData.keepGeo=true;mesh.castShadow=mesh.receiveShadow=false;return mesh}

// ---- render settings on top of the region preset (runs after the base, Bright and Cartoon skyApply)
function lpSky(){const U=SKYU,N=night?1:0;
 if(!N){// a higher sun (same direction), deep-blue zenith, pale blue-lilac horizon = the haze colour
  const el=THREE.MathUtils.degToRad(40),a=Math.hypot(SKY.sun.x,SKY.sun.z)||1;SKY.sun.set(SKY.sun.x/a*Math.cos(el),Math.sin(el),SKY.sun.z/a*Math.cos(el)).normalize();U.uSunDir.value.copy(SKY.sun);sunDir.copy(SKY.sun);
  U.uSkyZen.value.setRGB(.03,.26,1.25);U.uSkyHor.value.setRGB(.7,.8,1.12);U.uSkyGlow.value.setRGB(1.05,.92,.9);U.uSunCol.value.setRGB(1.,.86,.66);
  U.uCloudLit.value.setRGB(1.08,1.05,1.02);U.uCloudShade.value.setRGB(.6,.64,.8);U.uSkyP.value.w=.2;           // only thin wisps in the dome: the cumulus are cards
  U.uFogQ.value.w=.16;scene.fog.color.setRGB(.66,.72,1.);scene.fog.density*=1.05;
  sun.color.setRGB(1.,.9,.76);sun.intensity=4;hemiL.color.set(0xe2e8ff);hemiL.groundColor.set(0xd0a882);hemiL.intensity=1.;
  renderer.toneMappingExposure=.58;scene.environmentIntensity=.45;bloom.strength=.36;bloom.threshold=.88;bloom.radius=.5;
  if(SKY.grade){const g=SKY.grade.uniforms;g.uSat.value=1.2;g.uCon.value=1.07;g.uWarm.value.set(1.03,1.,.95);g.uCool.value.set(.96,.99,1.04);g.uVig.value=.1}}
 else{hemiL.intensity*=1.15;bloom.strength=.6;U.uFogQ.value.w=.12;U.uSkyP.value.w=.12}
 if(LP.clouds){const m=LP.clouds.material.uniforms;if(N){m.uLit.value.setRGB(.06,.07,.11);m.uShade.value.setRGB(.025,.03,.05);m.uA.value=.75}else{m.uLit.value.setRGB(1.12,1.12,1.14);m.uShade.value.setRGB(.62,.66,.86);m.uA.value=1}}
 if(FN.pass)FN.pass.uniforms.uAmt.value=.3}                                                             // our grade above does most of the work
function lpGtao(on){if(!gtao)return;if(on){if(!LP.gtao0)LP.gtao0={en:gtao.enabled,bi:gtao.blendIntensity};gtao.updateGtaoMaterial({radius:1.6,distanceExponent:1.3,thickness:1.6,scale:1.25,samples:12});gtao.blendIntensity=1;gtao.enabled=true}
 else if(LP.gtao0){gtao.updateGtaoMaterial({radius:1.2,distanceExponent:1.5,thickness:1.5,scale:1.1,samples:16});gtao.blendIntensity=LP.gtao0.bi;gtao.enabled=LP.gtao0.en;LP.gtao0=null}}
function lpSet(on){if(on===LP.on)return;LP.on=on;
 if(on){LP.q=lpQuality();LP.U.uLpQ.value=LP.q==='high'?1:0;lpTexLoad();if(!LP.clouds)LP.clouds=lpCloudsBuild();scene.add(LP.clouds);lpGtao(LP.q==='high');LP.scanN=-1}
 else{if(LP.clouds)scene.remove(LP.clouds);lpGtao(false);for(const m of[...LP.mats.keys()])lookproUnpaint(m);if(FN.pass)FN.pass.uniforms.uAmt.value=1}
 SKY.envKey='';skyApply()}
{const _sa=skyApply;skyApply=function(){_sa();try{if(LP.on){lpSky();const z=new THREE.Color().copy(SKYU.uSkyZen.value);if(!night)SKYU.uSkyZen.value.setRGB(.42,.5,.66);SKY.envKey='';skyEnv();SKYU.uSkyZen.value.copy(z);LP.env=true}else if(LP.env){LP.env=false;SKY.envKey='';skyEnv()}}catch(e){dbgNote('lookpro sky',e)}}}
{const _lt=lookTick;lookTick=function(){_lt();try{const w=lpWanted();if(w!==LP.on)lpSet(w);
  if(LP.rimU)LP.rimU.uRimSunV.value.copy(sunDir).transformDirection(camera.matrixWorldInverse),LP.rimU.uRimDay.value=night?0:1;
  if(!LP.on)return;if(LP.clouds){LP.clouds.position.copy(camera.position);LP.clouds.rotation.y=performance.now()*2e-6}
  const q=lpQuality();if(q!==LP.q){LP.q=q;LP.U.uLpQ.value=q==='high'?1:0;lpGtao(q==='high');lpTexLoad()}
  const now=performance.now();if(LP.tex&&(cityGroup.children.length!==LP.scanN||FNP.root!==LP.scanRoot||now-LP.scanT>4000)){LP.scanT=now;lpScan()}}catch(e){dbgNote('lookpro',e)}}}
// measuring: GPU time per frame (forced sync), draw calls and triangles; lpBench(40) in the console (?dbg)
function lpBench(n=30){const gl_=renderer.getContext(),px=new Uint8Array(4);composer.render();gl_.readPixels(0,0,1,1,gl_.RGBA,gl_.UNSIGNED_BYTE,px);
 const t0=performance.now();for(let i=0;i<n;i++){composer.render();gl_.readPixels(0,0,1,1,gl_.RGBA,gl_.UNSIGNED_BYTE,px)}const ms=(performance.now()-t0)/n;
 renderer.info.autoReset=false;renderer.info.reset();renderer.render(scene,camera);const r={ms:+ms.toFixed(2),calls:renderer.info.render.calls,tris:renderer.info.render.triangles,programs:renderer.info.programs.length,lp:LP.on,q:LP.q,painted:LP.mats.size};renderer.info.autoReset=true;return r}
// live tuning: LP.tune('plaster',{str:1.4,size:2,edge:.3,top:.1,base:1})
LP.tune=function(cat,o){for(const [m,p] of LP.mats)if(p.cat===cat){const M=p.u.uLpM.value,A=p.u.uLpA.value;if(o.size)M.y=1/o.size;if(o.str!=null)A.x=o.str;if(o.base!=null)A.y=o.base;if(o.edge!=null)A.z=o.edge;if(o.top!=null)A.w=o.top}};
window.lpBench=lpBench;window.LP=LP;
