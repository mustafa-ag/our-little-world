// ---------- windows with real rooms behind them (interior mapping) ----------
const FACU={uNight:{value:0}};
function addInterior(m,v){m.emissiveMap=null;m.emissive.set(0x000000);
 m.onBeforeCompile=sh=>{sh.uniforms.uNightF=FACU.uNight;sh.uniforms.uWin={value:new THREE.Vector2(v.winW,v.winH)};
  sh.vertexShader='varying vec3 vFW;varying vec3 vFN;\n'+sh.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvFW=(modelMatrix*vec4(transformed,1.)).xyz;vFN=normalize(mat3(modelMatrix)*objectNormal);');
  sh.fragmentShader='varying vec3 vFW;varying vec3 vFN;uniform float uNightF;uniform vec2 uWin;\nfloat fWin;vec3 fRoom;float fLit;\nfloat h21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}\n'+sh.fragmentShader
   .replace('#include <map_fragment>',`#include <map_fragment>
fWin=0.;fRoom=vec3(0.);fLit=0.;
{vec2 uv=vMapUv*4.;vec2 cell=floor(uv);vec2 l=fract(uv);float yt=1.-l.y;
 float x0=(1.-uWin.x)*.5,y0=(1.-uWin.y)*.42;
 float inX=step(x0+.03,l.x)*step(l.x,1.-x0-.03),inY=step(y0+.03,yt)*step(yt,y0+uWin.y-.03);
 float mull=step(abs(l.x-.5),.012);fWin=inX*inY*(1.-mull)*step(abs(vFN.y),.5);
 if(fWin>.5){
  vec3 N=normalize(vFN);vec3 dp1=dFdx(vFW),dp2=dFdy(vFW);vec2 du1=dFdx(vMapUv),du2=dFdy(vMapUv);
  vec3 dp2p=cross(dp2,N),dp1p=cross(N,dp1);vec3 T=dp2p*du1.x+dp1p*du2.x;T=normalize(T-N*dot(N,T)+1e-5);vec3 U=vec3(0.,1.,0.);
  vec3 V=normalize(vFW-cameraPosition);
  vec3 d=vec3(dot(V,T)/3.2,dot(V,U)/3.4,dot(V,-N)/3.2);
  vec3 o=vec3(l.x,l.y,0.);float D=1.1;
  float tx=(d.x>0.?(1.-o.x):(-o.x))/(abs(d.x)<1e-4?1e-4:d.x);
  float ty=(d.y>0.?(1.-o.y):(-o.y))/(abs(d.y)<1e-4?1e-4:d.y);
  float tz=D/max(d.z,1e-4);
  float t=min(min(tx,ty),tz);vec3 hp=o+d*t;
  vec2 rid=cell+floor(vFW.xz*.07)*7.31;float r1=h21(rid),r2=h21(rid+3.7),r3=h21(rid+9.1);
  vec3 wallC=mix(vec3(.82,.76,.66),vec3(.72,.78,.8),r2)*mix(.75,1.05,r3);
  vec3 c;
  if(t==tz){c=wallC*(.75+.25*hp.y);float art=step(abs(hp.x-.5),.16)*step(abs(hp.y-.62),.12)*step(.55,r3);c=mix(c,vec3(.25,.32,.4)+r1*.3,art);}
  else if(t==ty){c=d.y<0.?mix(vec3(.36,.26,.18),vec3(.62,.6,.56),r2)*(.65+.35*hp.z/D):vec3(.92,.9,.86)*(1.-.25*hp.z/D);}
  else{c=wallC*.82*(.8+.2*hp.y);}
  c*=mix(1.,.55,clamp(hp.z/D,0.,1.));
  float sofa=step(hp.z,D)*step(.999,t==tz?1.:0.)*step(hp.y,.22)*step(abs(hp.x-.5),.3)*step(.4,r1);c=mix(c,vec3(.35,.3,.4)*mix(.6,1.2,r2),sofa);
  float curt=step(.62,r2)*(step(l.x,x0+.03+uWin.x*.18)+step(1.-x0-.03-uWin.x*.18,l.x));c=mix(c,mix(vec3(.9,.86,.78),vec3(.75,.6,.55),r1),curt);
  float blind=step(.86,r1)*step(1.-(yt-y0)/uWin.y,.55);c=mix(c,vec3(.85,.83,.8),blind);
  fLit=step(.55,r1+r3*.2);fRoom=c;
  diffuseColor.rgb=mix(diffuseColor.rgb,c*.25,.85);
 }}`)
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nif(fWin>.5)roughnessFactor=.04;')
   .replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nif(fWin>.5)metalnessFactor=.0;')
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\nif(fWin>.5){float day=1.-uNightF;totalEmissiveRadiance+=fRoom*(day*.55+uNightF*fLit*mix(1.4,1.,fRoom.b))*vec3(1.,.93,.8)+fRoom*uNightF*(1.-fLit)*.04;}')};
 m.customProgramCacheKey=()=>'facInt'+v.winW+'_'+v.winH;return m}
