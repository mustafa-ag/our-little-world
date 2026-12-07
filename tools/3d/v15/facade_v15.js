// ---------- v15 facades: recessed windows, rooms behind the glass, sills, grime, balconies, shopfronts ----------
var FAC15={U:null};
function fac15U(){if(!FAC15.U){FAC15.U={uTimeF:{value:0}};(function tick(t){FAC15.U.uTimeF.value=t/1000;requestAnimationFrame(tick)})(0)}return FAC15.U}
const FAC15_GLSL=`
float h21(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
vec3 facTangent(vec3 N,vec3 P,vec2 uv){vec3 dp1=dFdx(P),dp2=dFdy(P);vec2 du1=dFdx(uv),du2=dFdy(uv);vec3 dp2p=cross(dp2,N),dp1p=cross(N,dp1);vec3 T=dp2p*du1.x+dp1p*du2.x;T=T-N*dot(N,T);float l=length(T);if(l<1e-6){T=normalize(cross(vec3(0.,1.,0.),N));}else T/=l;return T;}
// ray through a unit room box (x,y in 0..1, z in 0..D); returns hit point and face id (0 back,1 floor,2 ceiling,3 side)
vec4 roomHit(vec3 o,vec3 d,float D){
 float tx=(d.x>0.?(1.-o.x):(-o.x))/(abs(d.x)<1e-4?1e-4:d.x);
 float ty=(d.y>0.?(1.-o.y):(-o.y))/(abs(d.y)<1e-4?1e-4:d.y);
 float tz=(D-o.z)/max(d.z,1e-4);
 float t=min(min(tx,ty),tz);vec3 hp=o+d*t;float f=t==tz?0.:(t==ty?(d.y<0.?1.:2.):3.);return vec4(hp,f);}
`;
function addInterior15(m,v){
 const U=fac15U();m.emissiveMap=null;m.emissive.set(0x000000);
 const cw=v.winW>.85&&v.winH>.8?1:0,bal=v.balcony?1:0,ribbon=v.winW>.97?1:0,sash=(v.brick||v.stone)&&v.winH>v.winW?1:0;
 const fr=new THREE.Color(v.frame),wl=new THREE.Color(v.wall),gl=new THREE.Color(v.glass);
 m.onBeforeCompile=sh=>{
  sh.uniforms.uNightF=FACU.uNight;sh.uniforms.uTimeF=U.uTimeF;
  sh.uniforms.uWin={value:new THREE.Vector2(v.winW,v.winH)};sh.uniforms.uP={value:new THREE.Vector4(cw,bal,ribbon,.42)};
  sh.uniforms.uFrame={value:fr};sh.uniforms.uSash={value:sash};sh.uniforms.uWall={value:wl};sh.uniforms.uGlass={value:gl};
  sh.vertexShader='varying vec3 vFW;varying vec3 vFN;\n'+sh.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvFW=(modelMatrix*vec4(transformed,1.)).xyz;vFN=normalize(mat3(modelMatrix)*objectNormal);');
  sh.fragmentShader='varying vec3 vFW;varying vec3 vFN;uniform float uNightF,uTimeF;uniform vec2 uWin;uniform vec4 uP;uniform vec3 uFrame,uWall,uGlass;uniform float uSash;\nfloat fG;vec3 fEm;float fRf;\n'+FAC15_GLSL+sh.fragmentShader
  .replace('#include <color_fragment>',`#include <color_fragment>
fG=0.;fEm=vec3(0.);fRf=-1.;
{
 vec3 N=normalize(vFN);float wallN=1.-step(.5,abs(N.y));
 vec2 uv4=vMapUv*4.;vec2 cell=floor(uv4);vec2 l=fract(uv4);vec2 fw=fwidth(uv4);float cpp=max(fw.x,fw.y);
 float detail=1.-smoothstep(.03,.1,cpp);float det2=1.-smoothstep(.012,.035,cpp);
 #ifdef USE_COLOR
 vec2 bid=floor(vColor.rg*500.+.5)*.0731;
 #else
 vec2 bid=vec2(.5);
 #endif
 vec2 rid=cell+bid;float r1=h21(rid),r2=h21(rid+3.7),r3=h21(rid+9.1),r4=h21(rid+17.3),r5=h21(rid+29.9);
 float x0=(1.-uWin.x)*.5,x1=1.-x0,ly1=1.-(1.-uWin.y)*.42,ly0=ly1-uWin.y;
 vec2 aa=fw*.7+1e-5;
 float inO=smoothstep(x0-aa.x,x0+aa.x,l.x)*(1.-smoothstep(x1-aa.x,x1+aa.x,l.x))*smoothstep(ly0-aa.y,ly0+aa.y,l.y)*(1.-smoothstep(ly1-aa.y,ly1+aa.y,l.y))*wallN;
 vec3 T=facTangent(N,vFW,vMapUv);vec3 V=normalize(vFW-cameraPosition);
 float wm=vMapUv.x*12.8;float shade=1.;
 if(wallN>.5){
  // ---- wall weathering (outside the window openings)
  float far=1.-detail;
  float mott=vn(vec2(wm*.35,vFW.y*.35))*.6+vn(vec2(wm*1.7,vFW.y*1.7))*.4;
  float streak=vn(vec2(wm*2.3,vFW.y*.08))*vn(vec2(wm*.6,vFW.y*.03));
  float base=1.-smoothstep(.0,2.8,vFW.y);
  float g=(mott-.5)*.10-streak*.10-base*.16*(.7+.3*mott);
  // dirt washing down from each sill
  float under=step(x0+.02,l.x)*step(l.x,x1-.02)*smoothstep(ly0-.5,ly0-.06,l.y)*step(l.y,ly0-.05);
  g-=under*(.10+.12*vn(vec2(l.x*26.+cell.x*7.,cell.y)))*smoothstep(.2,.6,vn(vec2(wm*3.,vFW.y*.5)))*(1.-far*.6)*(1.-uP.z);
  // stone sill sticking out + its shadow
  float sx=step(x0-.035,l.x)*step(l.x,x1+.035);
  float sill=sx*step(ly0-.045,l.y)*step(l.y,ly0-.004)*(1.-uP.z)*(1.-uP.y);
  float sillSh=sx*smoothstep(ly0-.11,ly0-.045,l.y)*step(l.y,ly0-.045)*(1.-uP.z)*(1.-uP.y);
  shade*=1.+g;
  diffuseColor.rgb=mix(diffuseColor.rgb,mix(uWall,vec3(.93,.9,.85),.55)*1.05,sill*detail);
  shade*=1.-sillSh*.35*detail;
  // lintel shadow just above the opening
  shade*=1.-step(x0,l.x)*step(l.x,x1)*smoothstep(ly1+.05,ly1,l.y)*step(ly1,l.y)*.22*detail;
 }
 if(inO>.001){
  float vz=max(dot(V,-N),.06);vec2 dl=vec2(dot(V,T)/3.2,V.y/3.4);
  float rd=.16*detail;vec2 gp=l+dl/vz*rd;
  float inG=smoothstep(x0-aa.x,x0+aa.x,gp.x)*(1.-smoothstep(x1-aa.x,x1+aa.x,gp.x))*smoothstep(ly0-aa.y,ly0+aa.y,gp.y)*(1.-smoothstep(ly1-aa.y,ly1+aa.y,gp.y));
  // the reveal (window jamb) seen where the glass is hidden by the wall thickness
  vec3 rev=uWall*(gp.y>ly1?.42:(gp.y<ly0?.95:.68));
  // ---- the room behind
  float D=mix(.85,1.5,r5);vec3 rd3=vec3(dl.x,dl.y,vz/3.2);
  vec4 H=roomHit(vec3(gp,0.),rd3,D);vec3 hp=H.xyz;float face=H.w;
  bool office=uP.x>.5?r4<.85:r4<.12;
  vec3 wallC=office?mix(vec3(.86,.87,.86),vec3(.78,.8,.82),r2):mix(mix(vec3(.88,.8,.68),vec3(.76,.8,.78),r2),vec3(.85,.72,.66),step(.8,r3));
  wallC*=mix(.8,1.05,r3);
  vec3 c;
  if(face<.5){c=wallC*(.82+.18*hp.y);
   if(office){float scr=step(abs(fract(hp.x*3.)-.5),.32)*step(abs(hp.y-.33),.07);c=mix(c,vec3(.12,.14,.17),step(hp.y,.27)*.8);c=mix(c,vec3(.18,.22,.3),scr);}
   else{
    float art=step(abs(hp.x-mix(.35,.65,r1)),.13)*step(abs(hp.y-.6),.1)*step(.4,r3);c=mix(c,mix(vec3(.2,.3,.42),vec3(.62,.38,.25),r2),art);
    float sofa=step(hp.y,.24)*step(abs(hp.x-.5),.34)*step(.3,r1);c=mix(c,mix(vec3(.32,.3,.38),vec3(.55,.45,.35),r3)*(.75+.5*step(.18,hp.y)),sofa);
    float shelf=step(.72,r2)*step(hp.x,.24)*step(hp.y,.72);c=mix(c,vec3(.36,.25,.16)+det2*step(.5,fract(hp.y*8.))*vec3(.15,.1,.08)*h21(floor(hp.yy*8.)+r1),shelf);
    float plant=step(.6,r5)*step(.8,hp.x)*step(hp.y,.32+.06*det2*sin(hp.x*30.));c=mix(c,vec3(.18,.32,.16),plant);
   }}
  else if(face<1.5){c=office?vec3(.42,.44,.46):mix(vec3(.42,.29,.19),vec3(.66,.63,.58),r2);c*=.7+.3*step(.5,fract(hp.x*(office?6.:3.)+floor(hp.z*4.)*.5));
   float rug=step(.5,r3)*step(abs(hp.x-.5),.28)*step(abs(hp.z-D*.5),D*.25);c=mix(c,mix(vec3(.55,.3,.28),vec3(.3,.38,.5),r1),rug*.85);
   if(office){float desk=step(abs(fract(hp.x*2.)-.5),.3)*step(abs(fract(hp.z*1.5)-.5),.22);c=mix(c,vec3(.75,.72,.68),desk*.7);}}
  else if(face<2.5){c=vec3(.92,.91,.88)*(1.-.2*hp.z/D);if(office)c=mix(c,vec3(1.4,1.4,1.35),step(.82,fract(hp.x*3.))*step(.7,fract(hp.z*2.)));}
  else{c=wallC*.78*(.82+.18*hp.y);float door=step(.6,r3)*step(abs(hp.z-D*.6),.18)*step(hp.y,.62);c=mix(c,vec3(.45,.33,.22),door);}
  float depthK=clamp(hp.z/D,0.,1.);
  // lighting inside: lamp pool from the ceiling centre
  float lit=step(1.-uP.w,fract(r1*7.13+r3*.37));
  float tv=(1.-lit)*step(.88,r2)*(.6+.4*sin(uTimeF*7.+r3*40.)*sin(uTimeF*2.3+r1*9.));
  float pool=1.-smoothstep(.0,.9,length(vec2(hp.x-.5,(hp.z-D*.5)/D)*vec2(1.2,1.))+(1.-hp.y)*.35);
  vec3 lampC=office?vec3(.95,.98,1.):mix(vec3(1.,.78,.5),vec3(1.,.88,.7),r2);
  vec3 dayC=c*(1.-depthK*.45)*vec3(.95,.97,1.);
  vec3 nightC=c*lampC*(.35+1.1*pool)*(1.-depthK*.35);
  // curtains / blinds hang just behind the glass
  float gx=(gp.x-x0)/(x1-x0),gy=(gp.y-ly0)/max(ly1-ly0,.01);
  float side=office?0.:step(.45,r2)*(step(gx,.2+.015*det2*sin(gy*18.))+step(.8-.015*det2*sin(gy*18.),gx));
  float sheer=office?0.:step(.86,r5);
  float blind=office?step(.55,r1)*step(1.-gy,mix(.2,.75,r3)):step(.9,r1)*step(1.-gy,.5);
  vec3 cc=mix(vec3(.93,.9,.84),mix(vec3(.72,.55,.48),vec3(.55,.62,.7),r3),step(.6,r1));
  float folds=1.-.15*det2*(.5+.5*sin(gp.x*60.));
  float ccov=max(side,blind);vec3 ccol=blind>.5?vec3(.86,.85,.82)*(.88+.12*det2*step(.5,fract(gy*14.))):cc*folds;
  dayC=mix(dayC,ccol*.9,ccov);nightC=mix(nightC,ccol*lampC*.95,ccov);
  dayC=mix(dayC,mix(dayC,cc*.95,.6),sheer);nightC=mix(nightC,cc*lampC*.8,sheer*.7);
  // far away: collapse to an average room so nothing shimmers
  vec3 avgC=wallC*.62;dayC=mix(avgC,dayC,detail);nightC=mix(avgC*lampC*.85,nightC,detail);
  // recess AO + mullions at the glass plane
  float e=min(min(gp.x-x0,x1-gp.x),min((gp.y-ly0)*.6,(ly1-gp.y)*.5));float ao=mix(.55,1.,smoothstep(0.,.07,e)*detail+(1.-detail));
  float mul=step(abs(gp.x-.5),.012)*(1.-uP.z*.0);
  if(uP.x>.5)mul=max(mul,step(abs(gp.y-(ly0+(ly1-ly0)*.22)),.008));
  if(uP.z>.5)mul=max(mul,step(fract(gp.x*2.+.012),.024));
  if(uSash>.5){float gyy=(gp.y-ly0)/max(ly1-ly0,.01);mul=max(mul,step(abs(gyy-.5),.018));mul=max(mul,step(abs(gyy-.75),.006)+step(abs(gyy-.25),.006));mul=max(mul,step(abs(gp.x-(x0+(x1-x0)*.25)),.005)+step(abs(gp.x-(x0+(x1-x0)*.75)),.005));}
  mul*=detail;
  float tint=uP.x>.5?.55:0.;
  vec3 dayE=mix(dayC*mix(.24,.1,tint),uGlass*.3,.3)*ao;
  vec3 nightE=(lit*nightC*1.25+(1.-lit)*(c*.025+vec3(.25,.45,1.)*tv*.35*(1.-ccov*.7)))*ao;
  vec3 em=mix(dayE,nightE,uNightF)*(1.-mul);
  vec3 gD=mix(vec3(.02),uGlass*.6,tint);gD=mix(gD,uFrame*.9,mul);
  float w=inG*(1.-mul);
  diffuseColor.rgb=mix(diffuseColor.rgb,mix(rev,gD,inG),inO);
  fEm=em*inG*inO;fG=w*inO;
 }
 // ---- balconies: slab at the floor line, glass railing, shade under the slab above
 if(uP.y>.5&&wallN>.5){
  float slab=step(l.y,.05);float rail=step(.05,l.y)*step(l.y,.36);float hand=step(abs(l.y-.36),.012);
  float post=step(abs(fract(l.x*4.)-.5),.012);
  float under=smoothstep(.86,1.,l.y);
  vec3 dc=diffuseColor.rgb;
  dc=mix(dc,dc*vec3(.72,.82,.86)+vec3(.03,.04,.05),rail*.55*detail);fEm*=mix(1.,.75,rail*detail);
  dc=mix(dc,uFrame*.95,max(hand,post*rail)*detail);
  dc=mix(dc,mix(uWall,vec3(.95),.5)*.95,slab);
  diffuseColor.rgb=dc;shade*=1.-under*.38;fEm*=1.-under*.3;fG*=1.-slab;
 }
 diffuseColor.rgb*=shade;
}`)
  .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,uP.x>.5?.03:.05,fG);')
  .replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nmetalnessFactor=mix(metalnessFactor,uP.x>.5?.45:0.,fG);')
  .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=fEm;')};
 m.customProgramCacheKey=()=>'fac15_'+cw+bal+ribbon+sash;return m}

// facade canvas without the old baked lights/balconies (the shader draws those now)
function facade15(v,plaster){
 const S=1024,B=256,cv=[0,1,2].map(()=>{const c=document.createElement('canvas');c.width=c.height=S;return c});
 const [cm,cr,cmt]=cv.map(c=>c.getContext('2d'));
 const cwv=v.winW>.85&&v.winH>.8;
 cm.fillStyle=cwv?v.glass:v.wall;cm.fillRect(0,0,S,S);
 if(plaster&&v.tex&&!cwv){cm.globalAlpha=.5;cm.globalCompositeOperation='multiply';for(let i=0;i<2;i++)for(let j=0;j<2;j++)cm.drawImage(plaster,i*512,j*512,512,512);cm.globalAlpha=1;cm.globalCompositeOperation='source-over'}
 cr.fillStyle=cwv?'#202020':'#dcdcdc';cr.fillRect(0,0,S,S);cmt.fillStyle=cwv?'#8a8a8a':'#000';cmt.fillRect(0,0,S,S);
 // subtle panel joints on render/concrete walls
 if(!v.brick&&!v.stone&&!cwv){cm.strokeStyle='rgba(0,0,0,.07)';cm.lineWidth=2;for(let x=0;x<S;x+=B/2){cm.beginPath();cm.moveTo(x+1,0);cm.lineTo(x+1,S);cm.stroke()}}
 if(v.brick){for(let y=0;y<S;y+=16)for(let x=((y/16)%2)*16;x<S;x+=32){const k=Math.random();cm.fillStyle=`rgba(${k<.5?40:255},${k<.5?20:230},${k<.5?10:210},${Math.random()*.12})`;cm.fillRect(x,y,32,16)}
  cm.strokeStyle='rgba(225,215,200,.42)';cm.lineWidth=2.5;for(let y=0;y<S;y+=16){cm.beginPath();cm.moveTo(0,y);cm.lineTo(S,y);cm.stroke();for(let x=((y/16)%2)*16;x<S;x+=32){cm.beginPath();cm.moveTo(x,y);cm.lineTo(x,y+16);cm.stroke()}}}
 if(v.stone){for(let y=0;y<S;y+=40)for(let x=((y/40)%2)*45;x<S;x+=90){cm.fillStyle=`rgba(${Math.random()<.5?0:255},${Math.random()<.5?0:250},${200},${Math.random()*.08})`;cm.fillRect(x,y,90,40)}
  cm.strokeStyle='rgba(55,50,45,.32)';cm.lineWidth=2;for(let y=0;y<S;y+=40){cm.beginPath();cm.moveTo(0,y);cm.lineTo(S,y);cm.stroke();for(let x=((y/40)%2)*45;x<S;x+=90){cm.beginPath();cm.moveTo(x,y);cm.lineTo(x,y+40);cm.stroke()}}}
 for(let fy=0;fy<4;fy++)for(let bx=0;bx<4;bx++){
  const x0=bx*B,y0=fy*B,ww=B*v.winW,wh=B*v.winH,wx=x0+(B-ww)/2,wy=y0+(B-wh)*.42;
  if(cwv){cm.fillStyle=v.frame;cm.fillRect(x0,y0,4,B);cm.fillRect(x0,y0+B-5,B,5);cr.fillStyle='#707070';cr.fillRect(x0,y0,4,B);cr.fillRect(x0,y0+B-5,B,5);continue}
  // frame / architrave around the opening
  const fw=v.stone||v.brick?10:6;cm.fillStyle=v.frame;cm.fillRect(wx-fw,wy-fw,ww+2*fw,wh+2*fw);cr.fillStyle='#909090';cr.fillRect(wx-fw,wy-fw,ww+2*fw,wh+2*fw);
  if(v.stone||v.brick){cm.fillStyle='rgba(0,0,0,.12)';cm.fillRect(wx-fw,wy+wh,ww+2*fw,fw)}
  cm.fillStyle=v.glass;cm.fillRect(wx,wy,ww,wh);cr.fillStyle='#141414';cr.fillRect(wx,wy,ww,wh);
  if(v.slab){cm.fillStyle=v.slab;cm.fillRect(x0,y0+B-14,B,14);cm.fillStyle='rgba(0,0,0,.1)';cm.fillRect(x0,y0+B,B,5);cr.fillStyle='#b0b0b0';cr.fillRect(x0,y0+B-14,B,14)}
 }
 const T=cv.map((c,i)=>{const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;if(i===0)t.colorSpace=THREE.SRGBColorSpace;return t});
 return addInterior15(new THREE.MeshStandardMaterial({map:T[0],roughnessMap:T[1],metalnessMap:T[2],roughness:1,metalness:1,envMapIntensity:1.15,vertexColors:true}),v);
}

// shopfronts: two 3 m bays per 6 m tile, each a real little shop behind the glass
function shopfront15(){
 const U=fac15U();
 const c=document.createElement('canvas');c.width=1024;c.height=512;const x=c.getContext('2d');
 x.fillStyle='#cdbb9c';x.fillRect(0,0,1024,512);
 for(let i=0;i<900;i++){x.fillStyle=`rgba(${Math.random()<.5?0:255},${Math.random()<.5?0:240},200,${Math.random()*.06})`;x.fillRect(Math.random()*1024,Math.random()*512,4+Math.random()*30,2+Math.random()*10)}
 x.fillStyle='rgba(0,0,0,.14)';for(let y=0;y<512;y+=34)x.fillRect(0,y,1024,2);
 const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;
 const m=new THREE.MeshStandardMaterial({map:t,roughness:.75,metalness:0,envMapIntensity:1.1,vertexColors:true});
 m.onBeforeCompile=sh=>{sh.uniforms.uNightF=FACU.uNight;sh.uniforms.uTimeF=U.uTimeF;
  sh.vertexShader='varying vec3 vFW;varying vec3 vFN;\n'+sh.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvFW=(modelMatrix*vec4(transformed,1.)).xyz;vFN=normalize(mat3(modelMatrix)*objectNormal);');
  sh.fragmentShader='varying vec3 vFW;varying vec3 vFN;uniform float uNightF,uTimeF;\nfloat fG;vec3 fEm;\n'+FAC15_GLSL+sh.fragmentShader
  .replace('#include <color_fragment>',`#include <color_fragment>
fG=0.;fEm=vec3(0.);
{
 vec3 N=normalize(vFN);float wallN=1.-step(.5,abs(N.y));
 vec2 uv=vec2(vMapUv.x*2.,vMapUv.y);vec2 cell=vec2(floor(uv.x),0.);vec2 l=vec2(fract(uv.x),uv.y);vec2 fw=fwidth(uv);float detail=1.-smoothstep(.05,.2,max(fw.x,fw.y));
 #ifdef USE_COLOR
 vec2 bid=floor(vColor.rg*500.+.5)*.0731;
 #else
 vec2 bid=vec2(.5);
 #endif
 vec2 rid=cell+bid;float r1=h21(rid),r2=h21(rid+3.7),r3=h21(rid+9.1),r4=h21(rid+17.3);
 vec3 T=facTangent(N,vFW,vMapUv);vec3 V=normalize(vFW-cameraPosition);
 vec2 aa=fw*.7+1e-5;
 float gx0=.05,gx1=.95,gy0=.07,gy1=.66;
 float inO=smoothstep(gx0-aa.x,gx0+aa.x,l.x)*(1.-smoothstep(gx1-aa.x,gx1+aa.x,l.x))*smoothstep(gy0-aa.y,gy0+aa.y,l.y)*(1.-smoothstep(gy1-aa.y,gy1+aa.y,l.y))*wallN;
 // palette per shop
 vec3 pal[6];pal[0]=vec3(.08,.2,.16);pal[1]=vec3(.55,.08,.07);pal[2]=vec3(.06,.08,.12);pal[3]=vec3(.85,.8,.7);pal[4]=vec3(.1,.22,.45);pal[5]=vec3(.42,.27,.14);
 int pi=int(floor(r1*5.99));vec3 brand=pal[0];for(int i=0;i<6;i++)if(i==pi)brand=pal[i];
 bool closed=r3<.22;
 // kick plate + pilasters
 diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.16,.15,.15),step(l.y,gy0)*wallN);
 // fascia sign with lettering
 float fas=step(.7,l.y)*step(l.y,.9)*step(.03,l.x)*step(l.x,.97)*wallN;
 float lx=(l.x-.5)/(.30+.12*r2),ly=(l.y-.8)/.05;
 float li=floor(lx*6.+9.);float k=h21(vec2(li,r4*13.));vec2 q=vec2(fract(lx*6.)-.5,ly);
 float body=step(abs(q.x),.3)*step(abs(q.y),.62);
 float hole=k<.3?step(abs(q.x),.13)*step(abs(q.y),.32):(k<.55?step(.0,q.x)*step(abs(q.y),.14)*step(q.x,.3):(k<.75?step(abs(q.x),.13)*step(q.y,.62)*step(-.2,q.y):step(abs(q.x),.13)*step(abs(q.y),.62)*step(abs(q.y),.15)));
 float glyph=step(abs(lx),1.)*body*(1.-hole)*step(k,.92);
 vec3 lc=dot(brand,vec3(.33))>.5?vec3(.12):mix(vec3(1.,.95,.85),vec3(.95,.8,.45),step(.6,r2));
 diffuseColor.rgb=mix(diffuseColor.rgb,brand,fas);diffuseColor.rgb=mix(diffuseColor.rgb,lc,fas*glyph*detail);
 fEm+=fas*glyph*detail*lc*mix(.15,1.6,uNightF)*(dot(brand,vec3(.33))>.5?0.:1.);
 // shadow under the fascia / awning
 bool awn=r2>.55;
 float aw=awn?step(.58,l.y)*step(l.y,.7)*step(.02,l.x)*step(l.x,.98)*wallN:0.;
 float scal=step(l.y,.58+.012*(1.+sin(l.x*80.)))*step(.565,l.y);
 vec3 awC=mix(mix(brand,vec3(.95,.93,.88),step(.5,fract(l.x*8.))),brand,step(.5,r4));
 if(awn){float gz=(l.y-.58)/.12;diffuseColor.rgb=mix(diffuseColor.rgb,awC*(.65+.35*gz),aw);diffuseColor.rgb=mix(diffuseColor.rgb,awC*.6,scal*step(.02,l.x)*step(l.x,.98)*wallN);}
 float shTop=awn?.565:.7;
 float topSh=smoothstep(shTop-.16,shTop,l.y)*step(l.y,shTop);
 if(inO>.001){
  float vz=max(dot(V,-N),.06);
  vec2 dl=vec2(dot(V,T)/3.,V.y/5.);vec2 gp=l+dl/vz*.12*detail;
  float D=1.5;vec4 H=roomHit(vec3(gp,0.),vec3(dl,vz/3.),D);vec3 hp=H.xyz;float face=H.w;
  vec3 c;float kind=r4;
  if(face<.5){c=vec3(.9,.86,.8);
   float sh=step(.12,hp.y)*step(hp.y,.62);vec2 pc=vec2(floor(hp.x*26.),floor(hp.y*14.));float shelfL=step(fract(hp.y*14.),.2)*detail;
   vec3 prod=mix(vec3(.85,.3,.25),vec3(.25,.45,.85),h21(pc+r1*9.));prod=mix(prod,vec3(.95,.85,.3),step(.7,h21(pc+3.1)));
   if(kind<.33){prod=mix(vec3(.82,.78,.72),vec3(.3,.3,.35),h21(pc));}
   else if(kind<.55){prod=mix(vec3(.42,.27,.16),vec3(.75,.6,.42),h21(pc));}
   prod=mix(prod,vec3(.8,.76,.7),.45)*(.85+.15*step(.5,fract(hp.y*28.)));c=mix(c,mix(prod,vec3(.5,.42,.34),shelfL),sh*mix(1.,step(.12,fract(hp.x*26.)),detail));
  }else if(face<1.5){c=mix(vec3(.85,.83,.8),vec3(.35,.33,.32),step(.5,fract(floor(hp.x*6.)*.5+floor(hp.z*4.)*.5)))*(kind<.55?.9:1.);}
  else if(face<2.5){c=vec3(.96,.95,.92);float sp=1.-smoothstep(.0,.06,length(fract(vec2(hp.x*3.,hp.z*2.))-.5));c+=sp*vec3(2.5,2.3,2.);}
  else{c=vec3(.88,.84,.78);float rk=step(.15,hp.y)*step(hp.y,.6)*step(.5,fract(hp.z*5.));c=mix(c,mix(vec3(.75,.35,.3),vec3(.3,.4,.7),h21(vec2(floor(hp.z*5.),r1))),rk*.8);}
  // counter + a figure or two
  float counter=step(abs(hp.z-D*.55),.2)*step(hp.y,.2)*(face<.5?0.:1.);
  float depthK=clamp(hp.z/D,0.,1.);
  vec3 lampC=kind<.55?vec3(1.,.82,.58):vec3(1.,.95,.88);
  vec3 room=c*lampC*(1.-depthK*.35);
  // rolling shutter at night for closed shops
  float sh=closed?uNightF:0.;vec3 shut=vec3(.42,.43,.45)*(.75+.25*step(.5,fract(gp.y*60.)));
  float mul=step(abs(gp.x-mix(.33,.67,step(.5,r1))),.01)+step(abs(gp.y-gy1+.06),.006);mul=min(mul,1.)*detail;
  vec3 gD=mix(vec3(.02),vec3(.12,.11,.1),mul);
  float e=min(min(gp.x-gx0,gx1-gp.x),(gy1-gp.y)*.5);float ao=mix(.6,1.,smoothstep(0.,.05,e));
  vec3 em=room*mix(.42,1.3,uNightF)*ao*(1.-mul)*(1.-topSh*.5);
  em=mix(em,vec3(0.),sh);gD=mix(gD,shut,sh);
  diffuseColor.rgb=mix(diffuseColor.rgb,gD,inO);fEm+=em*inO;fG=inO*(1.-mul)*(1.-sh);
 }
 diffuseColor.rgb*=1.-topSh*.35*wallN;
 // lit pavement spill at night
}`)
  .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.03,fG);')
  .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=fEm;')};
 m.customProgramCacheKey=()=>'shop15';return m}
