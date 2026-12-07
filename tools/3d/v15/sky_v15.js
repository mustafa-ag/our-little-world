// ---------- v15 sky: procedural sky dome, clouds, stars and moon, aerial-perspective fog, graded light per region, water shore, quality tiers ----------
const SKY={init:false,envKey:'',dome:null,envDome:null,pm:null,envRT:null,pr:1,prMax:1,fpsT:0,fpsN:0,fpsAcc:0,tier:'desktop',moon:new THREE.Vector3(),sun:new THREE.Vector3()};
{const mob=matchMedia('(pointer:coarse)').matches;SKY.tier=mob?(Math.min(screen.width,screen.height)>=700?'tablet':'phone'):'desktop';
 if(SKY.tier==='phone'){renderer.shadowMap.type=THREE.PCFShadowMap}}
const shareU=v=>{v.clone=function(){return this};return v};
const SKYU={uSunDir:{value:shareU(new THREE.Vector3(0,.3,1).normalize())},uMoonDir:{value:shareU(new THREE.Vector3(0,.6,-1).normalize())},
 uSkyZen:{value:shareU(new THREE.Color())},uSkyHor:{value:shareU(new THREE.Color())},uSkyGlow:{value:shareU(new THREE.Color())},uSunCol:{value:shareU(new THREE.Color())},
 uNightZen:{value:shareU(new THREE.Color())},uNightHor:{value:shareU(new THREE.Color())},uSkyP:{value:shareU(new THREE.Vector4(0,0,0,.35))},uFogQ:{value:shareU(new THREE.Vector4(1,.012,1,.1))},
 uCloudLit:{value:shareU(new THREE.Color())},uCloudShade:{value:shareU(new THREE.Color())},uNoise:{value:noiseTex}};
const SKY_GLSL=`uniform vec3 uSunDir;uniform vec3 uSkyZen;uniform vec3 uSkyHor;uniform vec3 uSkyGlow;uniform vec3 uSunCol;uniform vec3 uNightZen;uniform vec3 uNightHor;uniform vec4 uSkyP;
vec3 skyCol(vec3 d,float sk){float h=clamp(d.y,0.,1.);float c=dot(d,uSunDir);
 vec3 b=mix(uSkyHor,uSkyZen,pow(h,.5));
 float side=pow(max(c,0.)*.5+.5,4.);b=mix(b,uSkyGlow,side*exp(-h*5.)*.9);
 b+=uSunCol*(pow(max(c,0.),10.)*.25+pow(max(c,0.),90.)*.9)*(1.-uSkyP.x)*sk;
 if(d.y<0.)b=mix(b,uSkyHor*.8,clamp(-d.y*4.,0.,1.));
 vec3 nb=mix(uNightHor,uNightZen,pow(h,.4));
 return mix(b,nb,uSkyP.x);}`;
// every built-in material: fog becomes aerial perspective — its colour is the sky in that direction, thinner with height
for(const k in THREE.ShaderLib){const u=THREE.ShaderLib[k].uniforms;if(!u||!u.fogColor)continue;for(const n of['uSunDir','uSkyZen','uSkyHor','uSkyGlow','uSunCol','uNightZen','uNightHor','uSkyP','uFogQ'])u[n]=SKYU[n]}
THREE.ShaderChunk.fog_pars_vertex='#ifdef USE_FOG\nvarying float vFogDepth;varying vec3 vFogOff;\n#endif';
THREE.ShaderChunk.fog_vertex='#ifdef USE_FOG\nvFogDepth=-mvPosition.z;vFogOff=(vec4(mvPosition.xyz,0.)*viewMatrix).xyz;\n#endif';
THREE.ShaderChunk.fog_pars_fragment=`#ifdef USE_FOG
uniform vec3 fogColor;varying float vFogDepth;varying vec3 vFogOff;uniform vec4 uFogQ;
#ifdef FOG_EXP2
uniform float fogDensity;
#else
uniform float fogNear;uniform float fogFar;
#endif
${SKY_GLSL}
#endif`;
THREE.ShaderChunk.fog_fragment=`#ifdef USE_FOG
#ifdef FOG_EXP2
float fogFactor=1.-exp(-fogDensity*fogDensity*vFogDepth*vFogDepth);
#else
float fogFactor=smoothstep(fogNear,fogFar,vFogDepth);
#endif
vec3 fogC=fogColor;
if(uFogQ.x>.5){vec3 fd=normalize(vFogOff);float L=length(vFogOff);
 float k=uFogQ.y,cy=max(cameraPosition.y,0.),dy=vFogOff.y;
 float hf=exp(-k*cy)*((abs(k*dy)>.001)?(1.-exp(-k*dy))/(k*dy):1.);
 #ifdef FOG_EXP2
 float od=fogDensity*L;
 #else
 float od=L/max(fogFar,1.);
 #endif
 fogFactor=1.-exp(-od*od*clamp(hf,0.,4.)*uFogQ.z-od*uFogQ.w*clamp(hf,.15,1.5));
 fogC=skyCol(normalize(vec3(fd.x,max(fd.y,0.)*.3+.015,fd.z)),.35);}
gl_FragColor.rgb=mix(gl_FragColor.rgb,fogC,fogFactor);
#endif`;

function skyDomeMat(){return new THREE.ShaderMaterial({uniforms:SKYU,depthWrite:false,side:THREE.BackSide,fog:false,
 vertexShader:'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position=p.xyww;}',
 fragmentShader:`${SKY_GLSL}
uniform vec3 uMoonDir;uniform vec3 uCloudLit;uniform vec3 uCloudShade;uniform sampler2D uNoise;varying vec3 vD;
float hs(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}
void main(){vec3 d=normalize(vD);vec3 col=skyCol(d,1.);float c=dot(d,uSunDir);float N=uSkyP.x;float cl=0.;
 col+=uSunCol*smoothstep(.99965,.9999,c)*30.*(1.-N);
 if(d.y>0.){vec2 p=d.xz/(d.y+.1)*.9+uSkyP.z*vec2(.0045,.0018);
  float n=texture2D(uNoise,p*.32).g*.55+texture2D(uNoise,p*1.05+.31).b*.3+texture2D(uNoise,p*2.9+.77).r*.15;
  float cov=uSkyP.w;cl=smoothstep(1.-cov,1.-cov+.2,n)*smoothstep(0.,.16,d.y);
  float thick=smoothstep(1.-cov+.05,1.-cov+.45,n);float fs=pow(max(c,0.),4.);
  vec3 cc=mix(uCloudLit,uCloudShade,thick*(1.-fs*.5));
  cc+=uSunCol*(pow(max(c,0.),8.)*(1.-thick)*.9+fs*.12)*(1.-N);
  cc=mix(cc,skyCol(vec3(d.x,.02,d.z),1.),smoothstep(.22,0.,d.y)*.55);
  col=mix(col,cc,cl*.94);}
 if(N>0.){vec3 q=d*230.;vec3 id=floor(q);float h=hs(id);vec3 f=fract(q)-.5-.3*(vec3(hs(id+1.),hs(id+2.),hs(id+3.))-.5);
  float s=step(.982,h)*smoothstep(.13,0.,length(f))*(.55+.45*sin(uSkyP.z*2.3+h*80.));
  col+=vec3(.85,.92,1.)*s*N*smoothstep(.03,.3,d.y)*(1.-cl)*mix(.6,2.4,hs(id+7.));
  float m=dot(d,uMoonDir);float disc=smoothstep(.99952,.99968,m);
  col=mix(col,vec3(1.,.96,.88)*2.6*(.85+.15*texture2D(uNoise,d.xy*40.).g),disc*N);
  col+=vec3(.45,.55,.8)*(pow(max(m,0.),900.)*.35+pow(max(m,0.),40.)*.05)*N*(1.-disc);}
 gl_FragColor=vec4(col,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`})}

const SKYPRE={
 gulf:{el:17,az:null,zen:[.2,.42,.9],hor:[.78,.8,.86],glow:[1.45,.95,.6],sun:[1.,.74,.48],sunI:3.3,cov:.5,cl:[1.05,.98,.95],cs:[.55,.58,.68],hemi:[0xe6dccf,0xd0a070,.8],exp:.6,dens:1,aer:.1,hk:.011,sat:1.08,con:1.06,warm:[1.03,1.,.96],cool:[.96,.99,1.04],bl:[.2,.92],env:.6,water:[[.02,.16,.2],[.1,.5,.48]],foam:1},
 uk:{el:24,az:null,zen:[.3,.44,.72],hor:[.82,.84,.88],glow:[1.15,.95,.78],sun:[1.,.86,.7],sunI:2.4,cov:.62,cl:[1.,.99,.98],cs:[.5,.53,.6],hemi:[0xc3d4ee,0x8f8a76,.5],exp:.64,dens:.85,aer:.13,hk:.014,sat:1.04,con:1.04,warm:[1.02,1.,.97],cool:[.97,.99,1.03],bl:[.18,.92],env:1.05,water:[[.07,.1,.08],[.14,.18,.13]],foam:.25},
 scot:{el:21,az:null,zen:[.22,.38,.74],hor:[.8,.83,.88],glow:[1.1,.92,.78],sun:[1.,.85,.68],sunI:2.3,cov:.66,cl:[.98,.98,.98],cs:[.45,.49,.57],hemi:[0xbfd0ea,0x7f8270,.55],exp:.65,dens:.85,aer:.14,hk:.014,sat:1.03,con:1.05,warm:[1.02,1.,.97],cool:[.96,.99,1.04],bl:[.18,.92],env:1.05,water:[[.05,.09,.1],[.12,.17,.16]],foam:.25},
 eu:{el:22,az:null,zen:[.18,.38,.86],hor:[.82,.83,.86],glow:[1.3,.95,.7],sun:[1.,.82,.6],sunI:2.8,cov:.55,cl:[1.02,.98,.96],cs:[.52,.55,.64],hemi:[0xb6cdf0,0x8c8070,.42],exp:.62,dens:.9,aer:.12,hk:.013,sat:1.06,con:1.05,warm:[1.03,1.,.96],cool:[.96,.99,1.04],bl:[.2,.92],env:1.0,water:[[.05,.11,.1],[.12,.2,.17]],foam:.3},
 levant:{el:7,az:[.55,-.83],zen:[.2,.3,.66],hor:[1.,.74,.56],glow:[1.9,.85,.42],sun:[1.,.6,.32],sunI:2.9,cov:.42,cl:[1.25,.86,.75],cs:[.5,.4,.48],hemi:[0xa8b4e0,0xa07858,.38],exp:.62,dens:1,aer:.16,hk:.009,sat:1.1,con:1.07,warm:[1.05,.99,.93],cool:[.95,.98,1.05],bl:[.24,.9],env:1.0,water:[[.04,.12,.16],[.1,.3,.32]],foam:.5}};
const NIGHTPRE={zen:[.004,.008,.024],hor:[.05,.042,.05],cl:[.03,.032,.045],cs:[.012,.014,.022],sunI:.42,sun:0x9fb4ff,hemi:.09,exp:.9,env:2.4,bl:[.78,.5]};
const sRGB=(a,c)=>c.setRGB(a[0],a[1],a[2]);
function skyRegion(){const r=(PLACES[LOC]||{}).region;return SKYPRE[r]?r:'gulf'}
function skyInit(){if(SKY.init||!sun)return;SKY.init=true;
 SKY.dome=new THREE.Mesh(new THREE.SphereGeometry(4200,48,24),skyDomeMat());SKY.dome.renderOrder=-1e6;SKY.dome.frustumCulled=false;scene.add(SKY.dome);
 SKY.envScene=new THREE.Scene();SKY.envDome=new THREE.Mesh(new THREE.SphereGeometry(50,48,24),SKY.dome.material);SKY.envScene.add(SKY.envDome);
 SKY.pm=new THREE.PMREMGenerator(renderer);
 const base=sunDir.clone();SKY.az0=[base.x,base.z];
 // grade: split-tone, contrast, saturation, vignette (replaces the simple last pass)
 const gp=composer.passes[composer.passes.length-1];if(gp&&gp.uniforms&&gp.material){Object.assign(gp.uniforms,{uSat:{value:1.06},uCon:{value:1.05},uWarm:{value:new THREE.Vector3(1.03,1,.96)},uCool:{value:new THREE.Vector3(.96,.99,1.04)},uVig:{value:.2}});
  gp.material.fragmentShader=`uniform sampler2D tDiffuse;uniform float uSat,uCon,uVig;uniform vec3 uWarm,uCool;varying vec2 vUv;
void main(){vec4 c=texture2D(tDiffuse,vUv);vec3 col=c.rgb;float l=dot(col,vec3(.2126,.7152,.0722));
 col*=mix(uCool,uWarm,smoothstep(.15,.75,l));
 col=mix(vec3(l),col,uSat);
 col=clamp((col-.5)*uCon+.5,0.,1.);col=mix(col,col*col*(3.-2.*col),.12*(uCon-1.)*8.);
 float v=smoothstep(1.05,.3,length((vUv-.5)*vec2(1.15,1.)));col*=mix(1.-uVig,1.,v);
 gl_FragColor=vec4(col,c.a);}`;gp.material.needsUpdate=true;SKY.grade=gp}
 // quality tiers
 if(SKY.tier!=='desktop'){SKY.prMax=Math.min(devicePixelRatio,SKY.tier==='tablet'?1.5:1.6);SKY.pr=Math.min(SKY.prMax,SKY.tier==='tablet'?1.25:1.35);renderer.setPixelRatio(SKY.pr);bloom.enabled=true;shadowSize(SKY.tier==='tablet'?2048:1536);resize()}
}
function skyEnv(){const key=skyRegion()+(night?'n':'d');if(key===SKY.envKey)return;SKY.envKey=key;
 const old=SKY.envRT;SKY.envRT=SKY.pm.fromScene(SKY.envScene,0,.1,200);scene.environment=SKY.envRT.texture;if(old)old.dispose()}
function skyApply(){if(!sun)return;skyInit();const R=skyRegion(),p=SKYPRE[R],U=SKYU,N=night?1:0;
 const el=THREE.MathUtils.degToRad(p.el),az=p.az||SKY.az0,al=Math.hypot(az[0],az[1]);
 SKY.sun.set(az[0]/al*Math.cos(el),Math.sin(el),az[1]/al*Math.cos(el)).normalize();U.uSunDir.value.copy(SKY.sun);
 const mel=THREE.MathUtils.degToRad(38);SKY.moon.set(-az[0]/al*Math.cos(mel)*.6+az[1]/al*Math.cos(mel)*.8,Math.sin(mel),-az[1]/al*Math.cos(mel)*.6-az[0]/al*Math.cos(mel)*.8).normalize();U.uMoonDir.value.copy(SKY.moon);
 sunDir.copy(N?SKY.moon:SKY.sun);
 sRGB(p.zen,U.uSkyZen.value);sRGB(p.hor,U.uSkyHor.value);sRGB(p.glow,U.uSkyGlow.value);sRGB(p.sun,U.uSunCol.value);
 sRGB(NIGHTPRE.zen,U.uNightZen.value);sRGB(NIGHTPRE.hor,U.uNightHor.value);
 if(N){sRGB(NIGHTPRE.cl,U.uCloudLit.value);sRGB(NIGHTPRE.cs,U.uCloudShade.value)}else{sRGB(p.cl,U.uCloudLit.value);sRGB(p.cs,U.uCloudShade.value)}
 U.uSkyP.value.x=N;U.uSkyP.value.w=N?p.cov*.8:p.cov;U.uFogQ.value.set(1,p.hk,1,p.aer);
 scene.background=null;scene.backgroundIntensity=1;
 const fc=new THREE.Color();if(N)fc.setRGB(...NIGHTPRE.hor);else fc.setRGB(p.hor[0]*.9+p.glow[0]*.1,p.hor[1]*.9+p.glow[1]*.1,p.hor[2]*.9+p.glow[2]*.1);scene.fog.color.copy(fc);
 scene.fog.density=(N?.0014:.00105)*fogK()*p.dens;
 if(N){sun.intensity=NIGHTPRE.sunI;sun.color.set(NIGHTPRE.sun);hemiL.intensity=NIGHTPRE.hemi;hemiL.color.set(0x4a5a90);hemiL.groundColor.set(0x2a2018);renderer.toneMappingExposure=NIGHTPRE.exp;scene.environmentIntensity=NIGHTPRE.env;bloom.strength=NIGHTPRE.bl[1];bloom.threshold=NIGHTPRE.bl[0];bloom.radius=.55}
 else{sun.intensity=p.sunI;sun.color.setRGB(...p.sun);hemiL.color.set(p.hemi[0]);hemiL.groundColor.set(p.hemi[1]);hemiL.intensity=p.hemi[2];renderer.toneMappingExposure=p.exp;scene.environmentIntensity=p.env;bloom.strength=p.bl[0];bloom.threshold=p.bl[1];bloom.radius=.45}
 if(SKY.tier!=='desktop')bloom.enabled=true;
 if(SKY.grade){const g=SKY.grade.uniforms;g.uSat.value=N?1.12:p.sat;g.uCon.value=N?1.06:p.con;g.uWarm.value.set(...(N?[1.06,.98,.9]:p.warm));g.uCool.value.set(...(N?[.9,.97,1.1]:p.cool));g.uVig.value=N?.3:.2}
 waterApply(p,N);skyEnv()}
// shadow camera snapped to its texels so edges don't shimmer; dome follows the camera; adaptive resolution on phones and tablets
const _sk={f:new THREE.Vector3(),r:new THREE.Vector3(),u:new THREE.Vector3(),c:new THREE.Vector3()};
function skyFrame(P,dt){const s=_sk;s.f.copy(sunDir).negate();s.r.crossVectors(s.f,UP);if(s.r.lengthSq()<1e-6)s.r.set(1,0,0);s.r.normalize();s.u.crossVectors(s.r,s.f).normalize();
 const cam=sun.shadow.camera,tx=(cam.right-cam.left)/sun.shadow.mapSize.x;s.c.set(P.x,P.y,P.z);
 const a=s.c.dot(s.r),b=s.c.dot(s.u);s.c.addScaledVector(s.r,Math.round(a/tx)*tx-a).addScaledVector(s.u,Math.round(b/tx)*tx-b);
 sun.target.position.copy(s.c);sun.position.copy(s.c).addScaledVector(sunDir,300);
 if(SKY.dome){SKY.dome.position.copy(camera.position);SKYU.uSkyP.value.z=performance.now()/1000;}
 if(WSH.u)WSH.u.uSunV.value.copy(SKY.sun).transformDirection(camera.matrixWorldInverse);
 if(SKY.tier!=='desktop'&&dt>0&&dt<1){SKY.fpsAcc+=dt;SKY.fpsN++;if(SKY.fpsAcc>2.5){const fps=SKY.fpsN/SKY.fpsAcc;SKY.fpsAcc=0;SKY.fpsN=0;
  let pr=SKY.pr;if(fps<38&&pr>.75)pr=Math.max(.75,pr-.15);else if(fps>57&&pr<SKY.prMax)pr=Math.min(SKY.prMax,pr+.1);
  if(pr!==SKY.pr){SKY.pr=pr;renderer.setPixelRatio(pr);resize()}}}}
// water: turquoise shallows and lapping foam from a shore-distance field baked per place, plus sun glitter
const WSH={u:null,tex:null};
function shoreField(){const S=SKY.tier==='phone'?768:1024;let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const l of lands){a=Math.min(a,l.bb[0]);b=Math.min(b,l.bb[1]);c=Math.max(c,l.bb[2]);d=Math.max(d,l.bb[3])}
 if(!lands.length)return null;a-=150;b-=150;c+=150;d+=150;const W=Math.max(c-a,d-b),cell=W/S;
 const cv=document.createElement('canvas');cv.width=cv.height=S;const x=cv.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,S,S);x.fillStyle='#fff';
 for(const l of lands){x.beginPath();for(const ring of l.p){ring.forEach((q,i)=>{const px=(q[0]-a)/cell,pz=(q[1]-b)/cell;i?x.lineTo(px,pz):x.moveTo(px,pz)});x.closePath()}x.fill('evenodd')}
 const im=x.getImageData(0,0,S,S).data,D=new Float32Array(S*S),INF=1e9;
 for(let i=0;i<S*S;i++)D[i]=im[i*4]>127?0:INF;const s2=Math.SQRT2;
 for(let y=0;y<S;y++)for(let x2=0;x2<S;x2++){const i=y*S+x2;let v=D[i];if(!v)continue;if(x2>0)v=Math.min(v,D[i-1]+1);if(y>0){v=Math.min(v,D[i-S]+1);if(x2>0)v=Math.min(v,D[i-S-1]+s2);if(x2<S-1)v=Math.min(v,D[i-S+1]+s2)}D[i]=v}
 for(let y=S-1;y>=0;y--)for(let x2=S-1;x2>=0;x2--){const i=y*S+x2;let v=D[i];if(!v)continue;if(x2<S-1)v=Math.min(v,D[i+1]+1);if(y<S-1){v=Math.min(v,D[i+S]+1);if(x2<S-1)v=Math.min(v,D[i+S+1]+s2);if(x2>0)v=Math.min(v,D[i+S-1]+s2)}D[i]=v}
 const out=new Uint8Array(S*S);for(let i=0;i<S*S;i++){const m=D[i]?Math.min(1,Math.max(0,(D[i]-.5)*cell)/60):0;out[i]=m*255}
 const t=new THREE.DataTexture(out,S,S,THREE.RedFormat);t.unpackAlignment=1;t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return{t,b:new THREE.Vector4(a,b,1/W,1/W)}}
function waterSetup(){if(!water||water.userData.v15)return;water.userData.v15=1;const m=water.material,ob=m.onBeforeCompile;
 WSH.u={uShore:{value:null},uShoreB:{value:new THREE.Vector4(0,0,0,0)},uDeep:{value:new THREE.Color()},uShal:{value:new THREE.Color()},uFoamK:{value:1},uShoreW:{value:26},uSunV:{value:new THREE.Vector3()},uSunC:SKYU.uSunCol,uNightW:{value:0}};
 m.onBeforeCompile=(sh,r)=>{ob(sh,r);Object.assign(sh.uniforms,WSH.u);
  sh.fragmentShader=sh.fragmentShader.replace('uniform sampler2D uNoise;uniform float uTime;varying vec3 vWPos;','uniform sampler2D uNoise;uniform float uTime;varying vec3 vWPos;uniform sampler2D uShore;uniform vec4 uShoreB;uniform vec3 uDeep,uShal,uSunV,uSunC;uniform float uFoamK,uNightW,uShoreW;')
   .replace('diffuseColor.rgb*=mix(.75,1.25,m);}',`diffuseColor.rgb*=mix(.75,1.25,m);}
vec2 suv=(vWPos.xz-uShoreB.xy)*uShoreB.zw;float sd=60.;if(uShoreB.z>0.&&suv.x>0.&&suv.y>0.&&suv.x<1.&&suv.y<1.)sd=texture2D(uShore,suv).r*60.;
float wn=texture(uNoise,vWPos.xz/23.+uTime*.01).g;
diffuseColor.rgb=mix(uShal,uDeep,smoothstep(1.,uShoreW,sd+wn*4.))*mix(.85,1.15,texture(uNoise,vWPos.xz/180.).g);
float fz=sd+(wn-.5)*3.;float wFoam=uFoamK*(smoothstep(3.2,.4,fz)*(.55+.45*sin(fz*2.2-uTime*1.4))+smoothstep(7.,2.,fz)*smoothstep(.62,.75,texture(uNoise,vWPos.xz/5.+uTime*.03).b)*.6);wFoam=clamp(wFoam,0.,1.)*smoothstep(-.1,.4,sd);
diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.9,.93,.95)*(1.-uNightW*.85),wFoam*.85);`)
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.85,wFoam);')
   .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
{vec3 vv=normalize(vViewPosition);vec3 rr=reflect(-vv,normal);float g=max(dot(rr,uSunV),0.);float tw=step(.55,texture(uNoise,vWPos.xz/1.7+uTime*vec2(.05,-.04)).r);
 totalEmissiveRadiance+=uSunC*(pow(g,700.)*14.*tw+pow(g,60.)*.12)*(1.-wFoam)*(1.-uNightW);}`)};
 m.customProgramCacheKey=()=>'water15';m.needsUpdate=true}
function waterApply(p,N){waterSetup();if(!WSH.u)return;sRGB(p.water[0],WSH.u.uDeep.value);sRGB(p.water[1],WSH.u.uShal.value);if(N){WSH.u.uDeep.value.multiplyScalar(.35);WSH.u.uShal.value.multiplyScalar(.3)}WSH.u.uFoamK.value=p.foam;WSH.u.uShoreW.value=26;{const cr=(PLACES[LOC]||{}).crafted;if(cr==='dt'||cr==='so2'){WSH.u.uShal.value.lerp(WSH.u.uDeep.value,.75);WSH.u.uShoreW.value=6;WSH.u.uFoamK.value=.35}}WSH.u.uNightW.value=N}
{const _bc=buildCity;buildCity=function(city){_bc(city);try{if(WSH.tex)WSH.tex.dispose();const f=shoreField();waterSetup();if(f){WSH.tex=f.t;WSH.u.uShore.value=f.t;WSH.u.uShoreB.value.copy(f.b)}else WSH.u.uShoreB.value.set(0,0,0,0);skyApply()}catch(e){console.warn('sky',e)}}}
{const _bh=buildHome;buildHome=function(){_bh();try{skyApply()}catch(e){console.warn('sky',e)}}}
{const _sn=setNight;setNight=function(on){_sn(on);try{skyApply()}catch(e){console.warn('sky',e)}}}
