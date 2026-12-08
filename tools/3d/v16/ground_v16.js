// ---------- v16 ground: slab paving, stains, wear, building-base grime, UK puddles, desert sand, grass tufts, manholes, grates, tactile paving ----------
const GRD={U:{uGInfo:{value:null},uGMask:{value:null},uGInfoP:{value:new THREE.Vector4(0,0,0,0)},uGReg:{value:new THREE.Vector4()},uGSlab:{value:new THREE.Vector2(1.2,.6)},uGDust:{value:new THREE.Color(1,1,1)}},tufts:null,flowers:null,info:null,mask:null,infoData:null,res:512};
const GRD_GLSL=`uniform sampler2D uGInfo;uniform vec4 uGInfoP;uniform vec4 uGReg;uniform vec2 uGSlab;
float gHash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
vec4 gInfo(){return texture(uGInfo,(vWPos.xz-uGInfoP.xy)*uGInfoP.z)*uGInfoP.w;}
float gPud=0.,gWear=0.,gAO=0.;`;
// paving / pavement surfaces
const GRD_PAVE=`{vec2 w=vWPos.xz;vec4 gi=gInfo();float lowY=step(vWPos.y,1.5);
 float distF=clamp(length(vWPos-cameraPosition)/70.,0.,1.);float lum=dot(diffuseColor.rgb,vec3(.3,.59,.11));
 if(uGReg.x>.5){
  // calm the photo texture (its own 2 m tile grid repeats) and lay real slabs on top: running bond, per-slab tint, crisp joints that fade out with distance
  diffuseColor.rgb=mix(diffuseColor.rgb,diffuse*(.42+.4*lum),.62);
  vec2 S=uGSlab;float row=floor(w.y/S.y);vec2 c=vec2(w.x/S.x+.5*mod(row,2.),w.y/S.y);vec2 id=floor(c),f=fract(c);
  float r=gHash(id+row*.37),r2=gHash(id+11.3);
  vec3 tint=uGReg.x>2.5?mix(vec3(1.,.97,.9),vec3(.94,.95,.97),r2):uGReg.x>1.5?mix(vec3(.97,.98,1.),vec3(1.03,1.,.95),r2):mix(vec3(1.08,1.,.88),vec3(1.,.97,.92),r2);
  diffuseColor.rgb*=tint*mix(.9,1.08,r);
  vec2 dd=min(f,1.-f)*S;float j=min(dd.x,dd.y);float fw=fwidth(j)+1e-4;float joint=1.-smoothstep(.004,.004+fw*1.5,j);
  float bevel=smoothstep(.06,.0,j)*.08;
  diffuseColor.rgb*=1.-(joint*.42+bevel)*(1.-distF);
  // occasional cracked / replaced slab
  if(r>.975)diffuseColor.rgb*=vec3(.86,.87,.9);}
 gAO=gi.r*lowY;diffuseColor.rgb*=1.-gAO*.4;diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.86,.83,.78),gAO*.8);
 gWear=gi.b*lowY*(1.-gAO);diffuseColor.rgb*=1.+gWear*.12;
 float n1=texture(uNoise,w/13.).r,n2=texture(uNoise,w/3.3+.7).g,n3=texture(uNoise,w/41.+.3).b;
 float st=smoothstep(.6,.7,n1*.65+n2*.35)*uGReg.z;diffuseColor.rgb*=1.-st*.2;
 diffuseColor.rgb*=mix(.92,1.06,n3);
 vec2 gc=floor(w/.5);vec2 gf=fract(w/.5)-.5+(vec2(gHash(gc+3.),gHash(gc+9.))-.5)*.5;float gum=step(.986,gHash(gc))*(1.-smoothstep(.04,.07,length(gf)))*(1.-distF);diffuseColor.rgb*=1.-gum*.4*uGReg.z;
 gPud=smoothstep(.49,.55,texture(uNoise,w/19.+.21).b*.65+texture(uNoise,w/5.3).r*.35)*uGReg.y*(1.-gAO)*lowY;
 diffuseColor.rgb*=mix(1.-uGReg.y*.16,.5,gPud);}`;
const GRD_ROUGH=`roughnessFactor=mix(roughnessFactor*(1.-uGReg.y*.25)*(1.-gWear*.2),.03,gPud);`;
const GRD_NORM=`normal=normalize(mix(normal,nonPerturbedNormal,gPud));`;
// asphalt: repaired patches, oil, tyre polish, wet in the UK
const GRD_ASPH=`{vec2 w=vWPos.xz;vec4 gi=gInfo();float distF=clamp(length(vWPos-cameraPosition)/80.,0.,1.);
 vec2 pc=floor(w/vec2(3.4,2.3));float pr=gHash(pc+.5);vec2 pf=fract(w/vec2(3.4,2.3));
 float patchM=step(.93,pr)*step(.12,pf.x)*step(pf.x,.88)*step(.15,pf.y)*step(pf.y,.85);diffuseColor.rgb*=1.-patchM*.18;
 float oil=smoothstep(.66,.74,texture(uNoise,w/6.1+.4).r*.6+texture(uNoise,w/1.7).g*.4);diffuseColor.rgb*=1.-oil*.25*uGReg.z;
 diffuseColor.rgb*=mix(.9,1.07,texture(uNoise,w/27.).g);
 gPud=smoothstep(.5,.56,texture(uNoise,w/15.+.6).b*.65+texture(uNoise,w/4.1).r*.35)*uGReg.y;
 diffuseColor.rgb*=mix(1.-uGReg.y*.25,.45,gPud);}`;
// sand: pale dry desert / beach sand with wind ripples instead of the dark wet-sand photo
const GRD_SAND=`{vec2 w=vWPos.xz;vec4 gi=gInfo();float distF=clamp(length(vWPos-cameraPosition)/60.,0.,1.);float lum=dot(diffuseColor.rgb,vec3(.3,.59,.11));
 float des=uGReg.w*(1.-gi.g);float n1=texture(uNoise,w/57.).g,n2=texture(uNoise,w/11.+.2).r;
 vec3 desertC=mix(vec3(.46,.29,.14),vec3(.56,.38,.2),n1),beachC=mix(vec3(.5,.39,.25),vec3(.58,.47,.32),n2);
 vec3 tgt=mix(beachC,desertC,1.-gi.g)*(.82+.36*lum/.45);
 diffuseColor.rgb=mix(diffuseColor.rgb,tgt,.8*max(uGReg.w,.0));
 vec2 dir=normalize(vec2(.82,.57));float warp=texture(uNoise,w/23.).g*7.+texture(uNoise,w/7.).b*1.5;float ph=dot(w,dir)*2.4+warp*2.;
 float rp=sin(ph);gWear=cos(ph)*des*(1.-distF);diffuseColor.rgb*=1.+rp*.07*des*(1.-distF);
 diffuseColor.rgb*=1.-gi.r*step(vWPos.y,1.5)*.35;
 diffuseColor.rgb*=mix(.9,1.05,smoothstep(.3,.8,n1));}`;
const GRD_SANDN=`{vec3 tw=normalize((viewMatrix*vec4(.82,0.,.57,0.)).xyz);normal=normalize(normal+tw*gWear*.22);}`;
const GRD_GRASS=`{vec4 gi=gInfo();diffuseColor.rgb*=1.-gi.r*step(vWPos.y,1.5)*.3;}`;
function grdWrap(m,key,colorCode,extra={}){const pc=m.onBeforeCompile,pk=m.customProgramCacheKey;
 m.onBeforeCompile=(sh,r)=>{pc&&pc(sh,r);for(const k in GRD.U)sh.uniforms[k]=GRD.U[k];if(!sh.uniforms.uNoise)sh.uniforms.uNoise={value:noiseTex};
  let f=sh.fragmentShader.replace('#include <map_pars_fragment>','#include <map_pars_fragment>\n'+GRD_GLSL).replace('#include <color_fragment>','#include <color_fragment>\n'+colorCode);
  if(extra.rough)f=f.replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+extra.rough);
  if(extra.norm)f=f.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+extra.norm);
  sh.fragmentShader=f};
 m.customProgramCacheKey=()=>(pk?pk():'')+key;m.needsUpdate=true;return m}
function groundMatsV16(){
 grdWrap(MATS.paving,'g16p',GRD_PAVE,{rough:GRD_ROUGH,norm:GRD_NORM});
 grdWrap(MATS.asphalt,'g16a',GRD_ASPH,{rough:'roughnessFactor=mix(roughnessFactor*(1.-uGReg.y*.3),.03,gPud);',norm:GRD_NORM});
 grdWrap(MATS.sand,'g16s',GRD_SAND,{norm:GRD_SANDN});
 grdWrap(MATS.grass,'g16g',GRD_GRASS);
 // --- grass tufts: one instanced grid that follows the camera; positions are world-locked and hashed, masked by the lawn map in the vertex shader
 const [bc,b]=stvCanvas(128,128);b.clearRect(0,0,128,128);
 for(let i=0;i<26;i++){const x0=8+Math.random()*112,h=60+Math.random()*64,lean=(Math.random()-.5)*36,wd=2.2+Math.random()*2.2;const g=b.createLinearGradient(0,128,0,128-h);
  const t=Math.random();g.addColorStop(0,`rgb(${30+t*15|0},${52+t*20|0},${22+t*8|0})`);g.addColorStop(.6,`rgb(${72+t*30|0},${108+t*30|0},${44+t*14|0})`);g.addColorStop(1,`rgb(${118+t*40|0},${150+t*30|0},${70+t*20|0})`);
  b.fillStyle=g;b.beginPath();b.moveTo(x0-wd,128);b.quadraticCurveTo(x0+lean*.3,128-h*.55,x0+lean,128-h);b.quadraticCurveTo(x0+lean*.3+wd*.4,128-h*.55,x0+wd,128);b.closePath();b.fill()}
 const tt=stvTex(bc);tt.anisotropy=1;
 const mkTuft=(w,h,n)=>{const gs=[];for(let i=0;i<n;i++){const q=new THREE.PlaneGeometry(w,h);q.translate(0,h/2,0);q.rotateY(i*Math.PI/n);gs.push(q)}const g=stvMerge(gs);const nn=g.attributes.normal;for(let i=0;i<nn.count;i++)nn.setXYZ(i,0,1,0);return g};
 GRD.tuftGeo=mkTuft(.55,.36,3);
 const [fc,f]=stvCanvas(64,64);f.clearRect(0,0,64,64);
 for(let i=0;i<5;i++){const x=10+Math.random()*44,y=8+Math.random()*22;f.strokeStyle='rgb(60,100,40)';f.lineWidth=2;f.beginPath();f.moveTo(x,64);f.lineTo(x+(Math.random()-.5)*6,y);f.stroke();f.fillStyle='#fff';for(let k=0;k<5;k++){const a=k/5*6.28;f.beginPath();f.arc(x+Math.cos(a)*3,y+Math.sin(a)*3,2.4,0,6.28);f.fill()}f.fillStyle='#f3c63c';f.beginPath();f.arc(x,y,1.8,0,6.28);f.fill()}
 const ft=stvTex(fc);GRD.flowerGeo=mkTuft(.3,.3,2);
 const mkMat=(map,key,o)=>{const m=new THREE.MeshStandardMaterial({map,alphaTest:.5,side:THREE.DoubleSide,roughness:.9,envMapIntensity:.4});
  m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,{uGMask:GRD.U.uGMask,uGInfoP:GRD.U.uGInfoP,uTCam:o.cam,uTP:o.p,uTime:waterTime,uTTint:o.tint});
   sh.vertexShader=`uniform sampler2D uGMask;uniform vec4 uGInfoP;uniform vec3 uTCam;uniform vec4 uTP;uniform float uTime;varying float vTH;varying vec3 vTC;uniform vec3 uTTint;
float tHash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}\n`+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
{float id=float(gl_InstanceID);float N=uTP.y;vec2 g=vec2(mod(id,N),floor(id/N))-N*.5;vec2 cell=floor(uTCam.xz/uTP.x)+g;
 float h1=tHash(cell+${o.seed}.),h2=tHash(cell+${o.seed+17}.3),h3=tHash(cell+${o.seed+5}.1);vec2 wp=(cell+vec2(h1,h2))*uTP.x;
 float m=textureLod(uGMask,(wp-uGInfoP.xy)*uGInfoP.z,0.).r;float d=distance(wp,uTCam.xz);
 float fade=smoothstep(uTP.z,uTP.z*.6,d)*smoothstep(.55,.75,m)*step(h3,uTP.w);
 float a=h3*61.;float c=cos(a),s=sin(a);vTH=position.y/${o.h};
 transformed.xz=mat2(c,-s,s,c)*transformed.xz;transformed*=(.65+h1*.7)*fade;
 transformed.x+=sin(uTime*1.7+wp.x*.4+wp.y*.3)*.05*position.y*fade;
 vTC=${o.colExpr};
 transformed+=vec3(wp.x,.03+1000.,wp.y);}`);
   sh.fragmentShader='varying float vTH;varying vec3 vTC;\n'+sh.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+o.frag)};
  m.customProgramCacheKey=()=>key;return m};
 GRD.tCam=new THREE.Vector3();GRD.tTint={value:new THREE.Color(1,1,1)};GRD.tuftP={value:new THREE.Vector4(.7,96,34,.9)};GRD.flowerP={value:new THREE.Vector4(1.3,52,28,.18)};GRD.camU={value:GRD.tCam};
 GRD.tuftMat=mkMat(tt,'g16tuft',{cam:GRD.camU,p:GRD.tuftP,tint:GRD.tTint,seed:3,h:'.36',colExpr:'uTTint*mix(vec3(.86,.94,.8),vec3(1.08,1.04,.82),h2)',frag:'diffuseColor.rgb*=vTC*mix(.5,1.,clamp(vTH,0.,1.));'});
 GRD.flowerMat=mkMat(ft,'g16flower',{cam:GRD.camU,p:GRD.flowerP,tint:GRD.tTint,seed:41,h:'.3',colExpr:'h2<.33?vec3(1.,1.,1.):h2<.6?vec3(1.,.82,.25):h2<.8?vec3(.95,.55,.75):vec3(.6,.65,1.)',frag:'if(vTH>.35&&diffuseColor.r>.5)diffuseColor.rgb*=vTC;'});
 // --- decal atlas: manhole cover, gully grate, tactile (yellow), tactile (buff)
 const [ac,x]=stvCanvas(512,512);
 {x.fillStyle='#000';x.fillRect(0,0,512,512);
  // manhole
  x.save();x.translate(128,128);x.beginPath();x.arc(0,0,120,0,6.28);x.fillStyle='#3d3f42';x.fill();x.lineWidth=10;x.strokeStyle='#2a2b2d';x.stroke();
  x.beginPath();x.arc(0,0,98,0,6.28);x.clip();x.fillStyle='#4a4c4f';x.fillRect(-120,-120,240,240);x.strokeStyle='#2c2d30';x.lineWidth=5;
  for(let i=-120;i<120;i+=16){x.beginPath();x.moveTo(i,-120);x.lineTo(i+120,120);x.stroke();x.beginPath();x.moveTo(i,120);x.lineTo(i+120,-120);x.stroke()}
  x.restore();x.fillStyle='#5a5c5f';x.fillRect(96,124,64,9);
  // grate
  x.fillStyle='#2b2c2e';x.fillRect(266,40,236,176);x.fillStyle='#46484b';x.fillRect(276,50,216,156);x.fillStyle='#0c0c0d';for(let i=0;i<9;i++)x.fillRect(288+i*23,62,12,132);
  // tactile yellow / buff
  for(const [ox,col,dot] of[[0,'#d8b23a','#c69c22'],[256,'#b9a28a','#a48c74']]){x.fillStyle=col;x.fillRect(ox+4,260,248,248);x.fillStyle=dot;for(let i=0;i<8;i++)for(let j=0;j<8;j++){x.beginPath();x.arc(ox+20+i*31,276+j*31,9,0,6.28);x.fill()}x.fillStyle='rgba(255,255,255,.25)';for(let i=0;i<8;i++)for(let j=0;j<8;j++){x.beginPath();x.arc(ox+17+i*31,273+j*31,3.5,0,6.28);x.fill()}}}
 const at=stvTex(ac);
 GRD.decalMat=new THREE.MeshStandardMaterial({map:at,roughness:.62,metalness:.25,polygonOffset:true,polygonOffsetFactor:-7,polygonOffsetUnits:-7,transparent:false,alphaTest:.5});
 // alpha: manhole is round; others square. Use a separate alpha via map alpha: paint alpha canvas
 const [mc,mx]=stvCanvas(512,512);mx.fillStyle='#000';mx.fillRect(0,0,512,512);mx.fillStyle='#fff';mx.beginPath();mx.arc(128,128,122,0,6.28);mx.fill();mx.fillRect(266,40,236,176);mx.fillRect(4,260,248,248);mx.fillRect(260,260,248,248);
 GRD.decalMat.alphaMap=stvTex(mc,false);
 const quadUV=(w,h,u0,v0,u1,v1)=>{const g=new THREE.PlaneGeometry(w,h).rotateX(-Math.PI/2);const uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,u0+(u1-u0)*uv.getX(i),v0+(v1-v0)*uv.getY(i));return g};
 // canvas y is flipped by CanvasTexture (flipY): v=1 is the top row
 GRD.manholeGeo=quadUV(1.3,1.3,0,.5,.5,1);GRD.grateGeo=quadUV(.75,.56,266/512,1-216/512,502/512,1-40/512);
 GRD.tacYGeo=quadUV(1.2,.8,4/512,4/512,252/512,252/512*.68);GRD.tacBGeo=quadUV(1.2,.8,260/512,4/512,508/512,252/512*.68);
 // desert scrub material
 GRD.scrubMat=MATS.shrubG.clone();GRD.scrubMat.color=new THREE.Color(0x9a9468);
 GRD.rockGeo=new THREE.DodecahedronGeometry(.25,0);GRD.rockMat=new THREE.MeshStandardMaterial({color:0xb59a78,roughness:.95,flatShading:true});
}
// per place: raster maps of buildings, water, footpaths and lawns
function grdBlur(a,W,r,pass=2){const t=new Float32Array(a.length);for(let p=0;p<pass;p++){
 for(let y=0;y<W;y++){let s=0;for(let x=-r;x<=r;x++)s+=a[y*W+Math.min(W-1,Math.max(0,x))];for(let x=0;x<W;x++){t[y*W+x]=s/(2*r+1);const xa=Math.min(W-1,x+r+1),xb=Math.max(0,x-r);s+=a[y*W+xa]-a[y*W+xb]}}
 for(let x=0;x<W;x++){let s=0;for(let y=-r;y<=r;y++)s+=t[Math.min(W-1,Math.max(0,y))*W+x];for(let y=0;y<W;y++){a[y*W+x]=s/(2*r+1);const ya=Math.min(W-1,y+r+1),yb=Math.max(0,y-r);s+=t[ya*W+x]-t[yb*W+x]}}}}
function groundV16(city){
 const P=PLACES[LOC]||{},reg=P.region||'gulf',gulf=reg==='gulf',hilly=['edinburgh_oldtown','amman','edinburgh_dean'].includes(LOC);
 const H=(city.half||420)+40,x0=-H,size=2*H,W=GRD.res,MW=1024;
 const toPx=(v,o,n)=>(v-o)/size*n;
 const raster=(n,polys,ctx,fill='#fff')=>{ctx.fillStyle=fill;ctx.beginPath();for(const p of polys)for(const ring of p){ring.forEach((q,i)=>{const X=toPx(q[0],x0,n),Y=toPx(q[1],x0,n);i?ctx.lineTo(X,Y):ctx.moveTo(X,Y)});ctx.closePath()}ctx.fill('evenodd')};
 const chan=(draw,r,pass=2)=>{const [c,x]=stvCanvas(W,W);x.fillStyle='#000';x.fillRect(0,0,W,W);draw(x);const d=x.getImageData(0,0,W,W).data,a=new Float32Array(W*W);for(let i=0;i<W*W;i++)a[i]=d[i*4]/255;if(r)grdBlur(a,W,r,pass);return a};
 const bR=chan(x=>raster(W,city.buildings.map(b=>b.p),x),2);
 const wG=chan(x=>raster(W,city.water||[],x),9,3);
 const fB=chan(x=>{x.strokeStyle='#fff';x.lineWidth=Math.max(1,2.2/size*W);x.lineCap='round';for(const l of city.footLines||[]){x.beginPath();l.forEach((q,i)=>{const X=toPx(q[0],x0,W),Y=toPx(q[1],x0,W);i?x.lineTo(X,Y):x.moveTo(X,Y)});x.stroke()}},1);
 const data=new Uint8Array(W*W*4);for(let i=0;i<W*W;i++){data[i*4]=Math.min(255,bR[i]*2.2*255);data[i*4+1]=Math.min(255,wG[i]*3*255);data[i*4+2]=fB[i]*255*.9;data[i*4+3]=255}
 if(GRD.info)GRD.info.dispose();const it=new THREE.DataTexture(data,W,W,THREE.RGBAFormat);it.magFilter=it.minFilter=THREE.LinearFilter;it.needsUpdate=true;GRD.info=it;GRD.infoData={wG,W};
 // lawn mask for tufts: grass minus roads, buildings and pools
 const [mc,mx]=stvCanvas(MW,MW);mx.fillStyle='#000';mx.fillRect(0,0,MW,MW);raster(MW,city.grass||[],mx);raster(MW,city.roads||[],mx,'#000');raster(MW,city.pools||[],mx,'#000');raster(MW,city.buildings.map(b=>b.p),mx,'#000');
 if(GRD.mask)GRD.mask.dispose();const mt=new THREE.CanvasTexture(mc);mt.flipY=false;mt.magFilter=mt.minFilter=THREE.LinearFilter;mt.generateMipmaps=false;mt.colorSpace=THREE.NoColorSpace;mt.needsUpdate=true;GRD.mask=mt;
 const U=GRD.U;U.uGInfo.value=it;U.uGMask.value=mt;U.uGInfoP.value.set(x0,x0,1/size,1);
 const mode=gulf?1:reg==='levant'?3:2;U.uGReg.value.set(mode,reg==='uk'?.55:reg==='scot'?.7:0,gulf?.6:1,gulf?1:reg==='levant'?.8:0);
 U.uGSlab.value.set(...(gulf?[1.2,.6]:reg==='levant'?[.8,.4]:reg==='eu'?[.7,.5]:[.9,.6]));
 // grass tufts and wild flowers around the camera
 const phone=typeof SKY!=='undefined'&&SKY.tier!=='desktop';
 const tuftOK=!hilly&&LOC!=='abudhabi_yas'&&(city.grass||[]).length>0;
 GRD.tTint.value.copy(MATS.grass.color).multiplyScalar(gulf?1.05:.95);
 if(tuftOK){const sp=phone?.95:.7,N=Math.ceil((phone?26:34)*2/sp);
  const mk=(geo,m,n,p)=>{const im=new THREE.InstancedMesh(geo,m,n*n);const id=new THREE.Matrix4().makeTranslation(0,-1000,0);for(let i=0;i<n*n;i++)im.setMatrixAt(i,id);im.frustumCulled=false;im.castShadow=false;im.receiveShadow=true;
   im.onBeforeRender=(r,s,cam)=>GRD.tCam.copy(cam.position);keepGeo(im);cityGroup.add(im);return im};
  const tp=new THREE.Vector4(sp,N,phone?26:34,gulf?.75:.9);const fp=new THREE.Vector4(1.3,Math.ceil(56/1.3),28,gulf?.05:reg==='uk'||reg==='eu'?.2:.12);
  GRD.setP(tp,fp);
  mk(GRD.tuftGeo,GRD.tuftMat,N,tp);if(!gulf||LOC.startsWith('dubai_hills'))mk(GRD.flowerGeo,GRD.flowerMat,fp.y,fp)}
 // decals: manhole covers, gully grates at the kerb, tactile paving at crossings
 if(!hilly){const man=[],gr=[],tac=[];
  for(const r of city.roadLines||[]){if(r.w<6)continue;let acc=Math.random()*30;const pts=r.p;for(let i=0;i<pts.length-1;i++){const a=pts[i],b=pts[i+1],dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz);if(L<1)continue;const ux=dx/L,uz=dz/L;
   for(let s=0;s<L;s+=1){acc+=1;if(acc<42)continue;acc=Math.random()*12;const off=(Math.random()-.5)*r.w*.45,x=a[0]+ux*s+uz*off,z=a[1]+uz*s-ux*off;if(inRoad(x,z))man.push(place(x,z,Math.random()*6.28,.9+Math.random()*.2,.026))}}}
  for(const poly of city.roads||[]){const ins=(x,z)=>inPoly(x,z,poly);for(const ring of poly)stvRingEdges(ring,ins,(a,b,L,nx,nz)=>{if(L<6)return;for(let s=3;s<L-2;s+=20+Math.random()*10){const t=s/L,x=a[0]+(b[0]-a[0])*t-nx*.42,z=a[1]+(b[1]-a[1])*t-nz*.42;if(ins(x,z))gr.push(place(x,z,Math.atan2(b[0]-a[0],b[1]-a[1])+Math.PI/2,1,.027))}})}
  const deg=new Map(),key=p=>Math.round(p[0])+','+Math.round(p[1]);
  for(const r of city.roadLines||[])for(let i=0;i<r.p.length;i++){const k=key(r.p[i]),e=deg.get(k)||{n:0,w:0};e.n+=(i===0||i===r.p.length-1)?1:2;e.w=Math.max(e.w,r.w);deg.set(k,e)}
  const done=[];for(const r of city.roadLines||[]){if(r.w<6)continue;for(const end of[0,1]){const pts=end?r.p.slice().reverse():r.p;const e=deg.get(key(pts[0]));if(!e||e.n<3)continue;
   const a=pts[0],b=pts[1],dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz),D=e.w/2+2.6;if(L<D+3)continue;const ux=dx/L,uz=dz/L,cx=a[0]+ux*D,cz=a[1]+uz*D;
   if(done.some(q=>Math.hypot(q[0]-cx,q[1]-cz)<5))continue;done.push([cx,cz]);if(!inRoad(cx,cz))continue;const nx=uz,nz=-ux,yaw=Math.atan2(nx,nz);
   for(const side of[-1,1]){for(let k=.7;k<2.6;k+=.3){const x=cx+nx*side*(r.w/2+k),z=cz+nz*side*(r.w/2+k);if(!inRoad(x,z)){if(onLand(x,z)&&!inBuilding(x,z,.6))tac.push(place(x+nx*side*.4,z+nz*side*.4,yaw,1,.022));break}}}}}
  if(man.length)keepGeo(instances(GRD.manholeGeo,GRD.decalMat,man,false));if(gr.length)keepGeo(instances(GRD.grateGeo,GRD.decalMat,gr,false));
  if(tac.length)keepGeo(instances(gulf?GRD.tacYGeo:GRD.tacBGeo,GRD.decalMat,tac,false))}
 // desert scrub and stones on sand away from the water (Gulf / Levant)
 if((gulf||reg==='levant')&&(city.sand||[]).length&&!hilly){const sc=[],rk=[],{wG:wg,W:WW}=GRD.infoData;
  const nearW=(x,z)=>{const i=Math.floor(toPx(x,x0,WW)),j=Math.floor(toPx(z,x0,WW));return i<0||j<0||i>=WW||j>=WW?1:wg[j*WW+i]};
  for(const poly of city.sand){const bb=bboxOf(poly[0]);const area=(bb[2]-bb[0])*(bb[3]-bb[1]);const want=Math.min(700,area/260);
   for(let k=0;k<want*3&&sc.length+rk.length<900;k++){const x=bb[0]+Math.random()*(bb[2]-bb[0]),z=bb[1]+Math.random()*(bb[3]-bb[1]);if(!inPoly(x,z,poly)||nearW(x,z)>.08)continue;
    let grassy=false;for(const g of city.grass||[]){const q=bboxOf(g[0]);if(x>q[0]&&x<q[2]&&z>q[1]&&z<q[3]&&inPoly(x,z,g)){grassy=true;break}}if(grassy||!okSpot(x,z,2.2))continue;
    if(Math.random()<.72){const s=.35+Math.random()*.55;sc.push(new THREE.Matrix4().compose(new THREE.Vector3(x,-.05,z),new THREE.Quaternion().setFromAxisAngle(UP,Math.random()*6.28),new THREE.Vector3(s*1.3,s*.75,s*1.3)))}
    else{const s=.5+Math.random()*1.6;rk.push(new THREE.Matrix4().compose(new THREE.Vector3(x,.02,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.random()*3,Math.random()*3,Math.random()*3)),new THREE.Vector3(s,s*.55,s)))}}}
  if(sc.length)keepGeo(instances(STV.shrubGeo,GRD.scrubMat,sc));if(rk.length)keepGeo(instances(GRD.rockGeo,GRD.rockMat,rk))}
}
GRD.setP=(tp,fp)=>{GRD.tuftP.value.copy(tp);GRD.flowerP.value.copy(fp)};
