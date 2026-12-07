// ---------- v15 uk: proper British & European old buildings (brick, ashlar, stucco, sash windows, doors, shopfronts, Fachwerk) ----------
const OLDU={uNight:{value:0}};let OLDI=-1;const OLD_K={};let OLD_B=[];
// k1: bay width, window width, ground floor height, first floor height · k2: upper floor height, wall type (0 brick 1 ashlar 2 stucco 3 Fachwerk 4 Portland), window type (0 6-over-6 sash 1 2-over-2 sash 2 casement 3 Kreuzstock), door every n bays
const OLD_KINDS={
 lstock:{wall:'#a88a60',dress:'#e9e3d6',frame:'#f4f1ea',k1:[2.9,1.05,3.7,3.7],k2:[3.05,0,0,2]},
 lred:{wall:'#7a3426',dress:'#e3dccd',frame:'#f2efe8',k1:[2.8,1.1,3.6,3.5],k2:[3.0,0,1,2]},
 stucco:{wall:'#e2d8c3',dress:'#f5f1e8',frame:'#f8f6f2',k1:[3.0,1.15,3.8,3.9],k2:[3.1,2,0,2]},
 portland:{wall:'#d6cebd',dress:'#e6dfd0',frame:'#2e3236',k1:[3.2,1.5,4.2,3.8],k2:[3.4,4,1,0]},
 ediDark:{wall:'#5a5246',dress:'#6c6355',frame:'#ece8de',k1:[2.7,1.0,3.4,3.3],k2:[3.0,1,0,3]},
 ediHoney:{wall:'#957f5f',dress:'#a8926f',frame:'#f0ece2',k1:[2.8,1.05,3.5,3.4],k2:[3.0,1,0,3]},
 redstone:{wall:'#74402f',dress:'#86503f',frame:'#ece8de',k1:[2.8,1.05,3.5,3.4],k2:[3.0,1,0,3]},
 oadby:{wall:'#86402c',dress:'#d9d4c8',frame:'#f7f7f5',k1:[3.1,1.35,2.75,2.6],k2:[2.6,0,2,2]},
 fach:{wall:'#e9c3a8',dress:'#4a2f22',frame:'#f4efe6',k1:[2.2,.95,3.6,3.0],k2:[2.8,3,3,0]},
 eplaster:{wall:'#e7d6b4',dress:'#a8604c',frame:'#f4f1ea',k1:[2.6,1.0,3.8,3.2],k2:[3.0,2,3,0]}};
const OLD_SHOP=new Set(['lstock','lred','stucco','portland','ediDark','ediHoney','fach','eplaster']);
const OLD_GLSL=`
uniform float oNight;uniform vec4 oK1,oK2;uniform vec3 oWall,oDress,oFrame;varying vec3 oW;varying vec3 oN;
vec3 oEm;float oRo;
float oh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float on2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(oh(i),oh(i+vec2(1,0)),f.x),mix(oh(i+vec2(0,1)),oh(i+vec2(1,1)),f.x),f.y);}
vec3 oL(vec3 c){return pow(c,vec3(2.2));}
vec3 oPal(float h){return oL(.55+.35*cos(6.2832*(h+vec3(0.,.33,.67))));}
float oT(float o,float d,float lo,float hi){return abs(d)<1e-4?1e4:(d>0.?(hi-o)/d:(lo-o)/d);}
vec3 oRoom(vec3 o,vec3 d,vec3 lo,vec3 hi,float id,float shop){
 float tx=oT(o.x,d.x,lo.x,hi.x),ty=oT(o.y,d.y,lo.y,hi.y),tz=(hi.z-o.z)/max(d.z,1e-3);
 float t=min(min(tx,ty),tz);vec3 p=o+d*t;float dep=clamp(p.z/hi.z,0.,1.);
 vec3 wall=mix(oL(vec3(.8,.74,.64)),oPal(id)*.7+.12,.12+.2*oh(vec2(id,2.)));vec3 c;
 if(t==tz){
  c=wall;float my=p.y-lo.y,mx=p.x-(lo.x+hi.x)*.5;
  if(shop>.5){float row=floor(my/.42);float sh=1.-smoothstep(.0,.05,fract(my/.42));c=mix(oL(vec3(.62,.57,.5)),oPal(oh(vec2(floor(p.x*3.5),row)+id)),.4)*(.45+.45*oh(vec2(floor(p.x*7.),row)));c=mix(c,oL(vec3(.25,.2,.16)),sh);if(my>2.6)c=wall;}
  else{if(oh(vec2(id,3.))>.4&&abs(mx)<.42&&abs(my-1.65)<.3)c=mix(oL(vec3(.5,.45,.4)),oPal(id+.5),.4)*.6+.05;
   if(my<.85&&abs(mx)<1.1&&oh(vec2(id,4.))>.3)c=mix(oL(vec3(.42,.36,.32)),oPal(id*3.1),.35)*.6;
   if(oh(vec2(id,6.))>.7&&abs(mx-.9)<.35&&my<2.)c=oL(vec3(.45,.3,.2));}
 }else if(t==ty){
  if(d.y<0.){float pk=floor(p.x*5.);c=shop>.5?oL(vec3(.82,.8,.76))*(.85+.15*step(.5,fract(p.x*1.5+floor(p.z*1.5)*.5))):oL(vec3(.55,.38,.24))*(.75+.35*oh(vec2(pk,floor(p.z*.7+oh(vec2(pk,1.))))));
   if(shop<.5&&oh(vec2(id,7.))>.55&&abs(p.x-(lo.x+hi.x)*.5)<1.&&p.z<2.6&&p.z>.8)c=mix(oL(vec3(.55,.42,.35)),oPal(id+.25),.4)*.6;}
  else{c=oL(vec3(.93,.91,.87))*(1.-.2*dep);float lp=length(vec2(p.x-(lo.x+hi.x)*.5,p.z-1.6));c+=oL(vec3(1.,.9,.7))*.6*(1.-smoothstep(.0,.18,lp));}
 }else c=wall*.82;
 return c*mix(1.,.55,dep);
}`;
const OLD_MAIN=`
oEm=vec3(0.);oRo=.92;
{
 float vv=vMapUv.y;float oShop=step(50.,vv);vv-=oShop*100.;
 float oY=vv*13.6,oX=vMapUv.x*12.8;
 float bh=oh(floor(vColor.rg*4093.));
 float aa=max(fwidth(oX),fwidth(oY))+1e-4;float det=1.-smoothstep(.012,.045,aa);
 float bay=oK1.x,ww=oK1.y,gH=oShop>.5?4.4:oK1.z,f1=oK1.w,fU=oK2.x,wT=oK2.y,winT=oK2.z,doorE=oK2.w;
 float fl,ly,fh;
 if(oY<gH){fl=0.;ly=oY;fh=gH;}else if(oY<gH+f1){fl=1.;ly=oY-gH;fh=f1;}else{float q=(oY-gH-f1)/fU;fl=2.+floor(q);ly=fract(q)*fU;fh=fU;}
 float bx=floor(oX/bay),lx=(fract(oX/bay)-.5)*bay;
 bool fachW=wT>2.5&&wT<3.5;
 vec3 wallC=oWall;
 if(fachW||(wT>1.5&&wT<2.5&&winT>2.5)){float p=floor(bh*6.);wallC=oL(p<1.?vec3(.93,.76,.68):p<2.?vec3(.94,.85,.6):p<3.?vec3(.78,.86,.76):p<4.?vec3(.77,.83,.89):p<5.?vec3(.95,.91,.82):vec3(.88,.65,.55));}
 wallC*=mix(.9,1.08,fract(bh*17.3));
 vec3 c=wallC;float ao=1.;
 if(wT<.5){
  float row=floor(oY/.075);float cx=oX/.225+mod(row,2.)*.5;float fy=fract(oY/.075),fx=fract(cx);
  float mor=max(1.-smoothstep(0.,.16,fy),1.-smoothstep(0.,.05,fx));float bt=oh(vec2(floor(cx),row)+bh);
  vec3 brk=wallC*(.78+.38*bt);brk=mix(brk,brk*vec3(.7,.66,.66),step(.93,bt));vec3 morC=oL(vec3(.72,.69,.64));
  c=mix(mix(wallC*.98,morC,.13),mix(brk,morC,mor),det);c*=.9+.18*on2(vec2(oX*.35,oY*.5));
 }else if(wT<1.5||wT>3.5){
  float chh=wT>3.5?.45:.33,bl=wT>3.5?1.1:.8;float row=floor(oY/chh);float cx=oX/bl+oh(vec2(row,3.))*.7;
  float jt=max(1.-smoothstep(0.,.05,fract(oY/chh)),1.-smoothstep(0.,.025,fract(cx)));float bt=oh(vec2(floor(cx),row)+bh*7.);
  vec3 st=wallC*(.88+.22*bt);float streak=on2(vec2(oX*2.2,oY*.16))*on2(vec2(oX*.45,oY*.45));
  st*=1.-(wT>3.5?.18:.32)*streak;st*=1.-.2*(1.-smoothstep(0.,2.5,oY));
  c=mix(st,mix(st,st*.6,jt),det);
 }else if(wT<2.5){
  c=wallC*(.95+.07*on2(vec2(oX*1.5,oY*1.5)));
  if(fl<.5&&oShop<.5&&winT<2.5){float g=1.-smoothstep(0.,.07,fract(oY/.38));float gx=1.-smoothstep(0.,.025,fract(oX/1.25+mod(floor(oY/.38),2.)*.5));c*=1.-.32*max(g,gx)*det;}
  c*=1.-.12*on2(vec2(oX*3.,oY*.22));
 }else{
  c=wallC*(.95+.08*on2(vec2(oX*2.,oY*2.)));
  if(fl<.5){float row=floor(oY/.35);float cx=oX/.7+mod(row,2.)*.5;float jt=max(1.-smoothstep(0.,.05,fract(oY/.35)),1.-smoothstep(0.,.03,fract(cx)));c=oL(vec3(.6,.35,.29))*(.86+.22*oh(vec2(floor(cx),row)));c=mix(c,c*.68,jt*det);}
 }
 if(oY<.45&&oShop<.5)c*=.7;
 // string course over the ground floor
 if(!fachW&&fl>.5&&fl<1.5&&ly<.17){c=oDress*(.93+.07*on2(vec2(oX*4.,oY*4.)));}
 if(!fachW&&fl<.5&&ly>fh-.12)ao*=.68;
 float sy=fl<.5?.95:(fl<1.5?.7:.85),top=fh-(fl<1.5?.55:.62);
 if(winT>1.5&&winT<2.5){sy=fl<.5?.9:.85;top=fh-.45;}
 float wh=top-sy,hw=ww*.5;
 bool shopB=fl<.5&&oShop>.5;
 bool door=fl<.5&&!shopB&&doorE>.5&&mod(bx+floor(bh*5.),doorE)<.5;
 vec3 Nn=normalize(oN);vec3 dp1=dFdx(oW),dp2=dFdy(oW);vec2 du1=dFdx(vMapUv),du2=dFdy(vMapUv);
 vec3 Td=cross(dp2,Nn)*du1.x+cross(Nn,dp1)*du2.x;vec3 T0=normalize(vec3(Nn.z,0.,-Nn.x));vec3 T=T0*(dot(T0,Td)<0.?-1.:1.);
 vec3 Vd=normalize(oW-cameraPosition);vec3 rd=vec3(dot(Vd,T),Vd.y,max(dot(Vd,-Nn),.02));
 // Fachwerk timber frame
 if(fachW&&fl>.5){
  float hwb=hw+.13,post=bay*.5-.09,bw=.085,beam=0.;
  beam=max(beam,1.-step(.2,ly));beam=max(beam,step(fh-.2,ly));beam=max(beam,step(post,abs(lx)));
  beam=max(beam,step(abs(abs(lx)-hwb),bw));beam=max(beam,step(abs(ly-(sy-.06)),.07)*step(abs(lx),hwb));
  if(ly<sy-.06){float k=(post-hwb)/max(sy-.25,.1);float dd=abs((abs(lx)-hwb)-(sy-.06-ly)*k)/sqrt(1.+k*k);beam=max(beam,step(dd,bw*.95)*step(hwb,abs(lx)));}
  if(ly>top+.12){float k=(post-hwb)/max(fh-.2-top-.12,.1);float dd=abs((abs(lx)-hwb)-(ly-top-.12)*k)/sqrt(1.+k*k);beam=max(beam,step(dd,bw*.9)*step(hwb,abs(lx)));}
  if(beam>.5){c=oDress*(.82+.28*on2(vec2(oX*9.,oY*1.2)));oRo=.85;}
  if(ly>fh-.32&&ly<fh-.2)ao*=.8;
 }
 if(shopB){
  float pc=floor(bh*5.);vec3 fc=pc<1.?oL(vec3(.12,.27,.2)):pc<2.?oL(vec3(.1,.15,.28)):pc<3.?oL(vec3(.4,.1,.12)):pc<4.?oL(vec3(.08,.08,.09)):oL(vec3(.86,.8,.66));
  float pil=bay*.5-.18;
  if(ly>4.){}
  else if(ly>3.82){c=oDress;ao*=ly<3.88?.8:1.;}
  else if(ly>3.){c=fc;oRo=.35;if(ly<3.08)ao*=.75;
   if(ly>3.22&&ly<3.6&&abs(lx)<bay*.36&&oh(vec2(bx,bh))>.25){float lc=fract(oX*7.);float on=step(.3,oh(vec2(floor(oX*7.),bh*3.)))*step(.15,lc)*step(lc,.8);vec3 lt=pc>3.5?oL(vec3(.12,.14,.12)):oL(vec3(.93,.78,.44));c=mix(c,lt,on*det);}}
  else if(abs(lx)>pil){c=fc*1.15;oRo=.4;}
  else if(ly<.55){c=fc*.85;oRo=.4;}
  else{
   vec3 o=vec3(lx+pil,ly-.55,0.);vec3 rm=oRoom(o,rd,vec3(-.3,-.55,0.),vec3(2.*pil+.3,3.3,4.5),oh(vec2(bx,bh*11.)),1.);
   c=rm*.08+oL(vec3(.08,.09,.11));oRo=.05;oEm=rm*(.2*(1.-oNight)+.85*oNight)*oL(vec3(1.,.93,.82));
   float bar=max(1.-smoothstep(.025,.035,abs(ly-2.45)),1.-smoothstep(.04,.05,min(abs(lx+pil),abs(lx-pil))));
   if(bar>.01){c=mix(c,fc,bar);oEm*=1.-bar;oRo=mix(.05,.4,bar);}
   ao*=1.-.4*(1.-smoothstep(0.,.25,3.-ly));
  }
 }else if(door){
  float dw=.52;vec2 fp=vec2(lx,ly-2.35);
  float pc=floor(oh(vec2(bx,bh*9.))*7.);vec3 dc=oL(pc<1.?vec3(.11,.23,.36):pc<2.?vec3(.48,.12,.14):pc<3.?vec3(.12,.29,.2):pc<4.?vec3(.07,.07,.08):pc<5.?vec3(.85,.7,.28):pc<6.?vec3(.35,.18,.37):vec3(.17,.36,.42));
  if(abs(lx)<dw+.17&&ly<2.35+dw+.2&&length(vec2(lx,max(ly-2.35,0.)))<dw+.2){c=oDress;}
  if(abs(lx)<dw&&ly>.2&&ly<2.35){
   float px=abs(lx),py=ly-.2;float pnl=0.;
   for(int i=0;i<3;i++){float y0=.15+float(i)*.68;pnl=max(pnl,step(.1,px)*step(px,dw-.08)*step(y0,py)*step(py,y0+(i==2?.55:.55)));}
   float edge=pnl*(1.-step(.13,px)*step(px,dw-.11)*step(.03,fract((py-.15)/.68)*.68)*step(fract((py-.15)/.68)*.68,.52));
   c=dc*(1.-.3*edge)*(.95+.05*on2(vec2(oX*6.,oY*2.)));oRo=.3;
   if(px<.025)c*=.6;
   if(length(vec2(px-.38,py-1.0))<.035||length(vec2(lx,py-1.45))<.05)c=oL(vec3(.85,.68,.3));
  }else if(fp.y>=0.&&length(fp)<dw){
   float r=length(fp)/dw,a=atan(fp.y,fp.x);float bar=max(1.-smoothstep(.0,.06,abs(fract(a/3.14159*6.)-.5)*2.*r*3.14),step(.92,r));bar=max(bar,1.-smoothstep(.02,.05,abs(r-.32)));
   vec3 rm=oRoom(vec3(lx+dw,ly,0.),rd,vec3(0.,0.,0.),vec3(2.*dw,3.,3.),bh,0.);
   c=mix(rm*.1,oFrame,bar);oRo=.1;oEm=rm*(1.-bar)*(.15+oNight*1.2);
  }else if(ly<.2&&abs(lx)<.85){c=oL(vec3(.72,.7,.66))*(1.-.3*(1.-smoothstep(0.,.02,abs(ly-.1))));}
  if(ly<.2&&abs(lx)<.85&&ly>.17)ao*=.8;
 }else{
  if(!fachW){
   if(abs(lx)<hw+.13&&ly>top&&ly<top+.24){c=oDress*(.92+.08*on2(vec2(oX*3.,oY*3.)));if(ly<top+.03)ao*=.85;}
   if(winT<.5&&wT<.5&&abs(lx)<.1&&ly>top&&ly<top+.3)c=oDress*1.05;
   if(abs(lx)<hw+.1&&ly>sy-.11&&ly<sy)c=oDress*1.02;
   if(abs(lx)<hw+.1&&ly>sy-.26&&ly<sy-.11)ao*=.7+.3*smoothstep(sy-.26,sy-.11,ly);
   if(wT>.5&&wT<1.5&&abs(lx)<hw+.15&&abs(lx)>hw&&ly>sy&&ly<top)c=wallC*1.18;
   if(wT>1.5&&wT<2.5&&abs(lx)>hw&&abs(lx)<hw+.12&&ly>sy&&ly<top+.12)c=oDress;
   if(wT>1.5&&wT<2.5&&winT>2.5&&abs(lx)<hw+.16&&ly>sy-.16&&ly<top+.16&&(abs(lx)>hw||ly<sy||ly>top))c=oDress;
  }
  if(abs(lx)<hw&&ly>sy&&ly<top){
   float gx=(lx+hw)/ww,gy=(ly-sy)/wh;float ex=min(lx+hw,hw-lx),ey=min(ly-sy,top-ly);
   float fr=winT>2.5?.08:.065;float barM=1.-smoothstep(fr-aa,fr+aa,min(ex,ey));
   float NC=winT<.5?3.:winT<1.5?(oh(vec2(bh,4.))>.5?2.:1.):2.,NR=winT<.5?4.:winT<1.5?2.:1.;
   float bw2=(winT>1.5?.035:.02)+aa*.5;
   float dx=abs(gx*NC-floor(gx*NC+.5))/NC*ww,dy=abs(gy*NR-floor(gy*NR+.5))/NR*wh;
   if(NC>1.5)barM=max(barM,1.-smoothstep(bw2-aa,bw2+aa,dx));
   if(NR>1.5)barM=max(barM,1.-smoothstep(bw2-aa,bw2+aa,dy));
   if(winT<1.5)barM=max(barM,1.-smoothstep(.04-aa,.04+aa,abs(gy-.5)*wh));
   if(winT>1.5)barM=max(barM,1.-smoothstep(.035-aa,.035+aa,abs(gy-(winT>2.5?.7:.74))*wh));
   vec3 o=vec3(lx+hw,ly-sy,0.);float id=oh(vec2(bx,fl)+bh*19.);
   vec3 rm=oRoom(o,rd,vec3(-(bay-ww)*.5-.1,-sy,0.),vec3(ww+(bay-ww)*.5+.1,fh-sy-.05,3.6),id,0.);
   float cu=oh(vec2(id,5.));
   if(cu>.5){float cw=.15+.12*oh(vec2(id,8.));if(gx<cw||gx>1.-cw)rm=mix(oL(vec3(.78,.7,.58)),oPal(id*1.7),.35)*(.78+.2*sin(gx*ww*60.))*.8;}
   else if(cu>.3&&gy<.6){rm=mix(rm,oL(vec3(.88,.87,.83)),.7);}
   else if(cu<.1&&gy>.5){rm=oL(vec3(.82,.77,.68))*(.88+.12*step(.5,fract(gy*wh*12.)));}
   float lit=step(.42,oh(vec2(bx*1.31+fl*7.7,bh*53.)));
   c=rm*.08+oL(vec3(.07,.08,.1));oRo=.05;
   oEm=rm*(.09*(1.-oNight)+oNight*(lit*1.4*oL(vec3(1.,.84,.6))+(1.-lit)*.012));
   c=mix(c,oFrame,barM);oRo=mix(.05,.45,barM);oEm*=1.-barM;
   ao*=1.-(1.-smoothstep(0.,.18,top-ly))*.45-(1.-smoothstep(0.,.08,ex))*.2*(1.-barM);
  }
 }
 c*=ao;
 diffuseColor.rgb=c;
}`;
function oldMat(k){const K=OLD_KINDS[k];
 const t=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);t.needsUpdate=true;
 const m=new THREE.MeshStandardMaterial({map:t,vertexColors:true,roughness:1,metalness:0,envMapIntensity:1});
 const U={oNight:OLDU.uNight,oK1:{value:new THREE.Vector4(...K.k1)},oK2:{value:new THREE.Vector4(...K.k2)},oWall:{value:new THREE.Color(K.wall)},oDress:{value:new THREE.Color(K.dress)},oFrame:{value:new THREE.Color(K.frame)}};
 m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,U);
  sh.vertexShader='varying vec3 oW;varying vec3 oN;\n'+sh.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\noW=(modelMatrix*vec4(transformed,1.)).xyz;oN=normalize(mat3(modelMatrix)*objectNormal);');
  sh.fragmentShader=OLD_GLSL+'\n'+sh.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+OLD_MAIN)
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=oRo;')
   .replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nmetalnessFactor=0.;')
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=oEm;')};
 m.customProgramCacheKey=()=>'oldFacadeV15';m.userData.oldKind=k;return m}
function oldFacades(facades){OLDI=facades.length;for(const k in OLD_KINDS){OLD_K[k]=facades.length;facades.push(oldMat(k))}}
function oldPick(b,bi,vi,h){if(OLDI<0)return vi;const P=PLACES[LOC]||{},r=P.region;if(!['uk','scot','eu'].includes(r))return vi;
 const hv=((bi*2654435761>>>0)%1013)/1013;let k=null;
 if(LOC==='london_westminster'||LOC==='london_westend'){if(b.v!=null)return vi;
  k=h>30?'portland':LOC==='london_westminster'?(hv<.4?'portland':hv<.58?'stucco':hv<.8?'lstock':'lred'):(hv<.38?'lstock':hv<.62?'lred':hv<.86?'stucco':'portland')}
 else if(LOC==='leicester'){if(b.v!=null)return vi;k=h>9.5?'lred':'oadby'}
 else if(LOC==='edinburgh_oldtown'){if(b.v!=null)return vi;k=hv<.65?'ediDark':'ediHoney'}
 else if(LOC==='edinburgh_dean'){k=b.v===15?'redstone':b.v===16?'ediHoney':b.v==null?'ediDark':null}
 else if(LOC==='germany'){if(b.v!=null||h>30)return vi;k=h<=22&&hv<.6?'fach':'eplaster'}
 if(!k)return vi;
 if(OLD_SHOP.has(k)&&h>9&&!b.noShop&&b.v!==5){b.noShop=1;b._oshop=1}
 OLD_B.push({b,k,h});return OLD_K[k]}
// cornices and parapets: a projecting stone band that gives every old building a real silhouette
function oldPost(city){const L=OLD_B;OLD_B=[];if(!L.length)return;const pos=[],col=[];const cc=new THREE.Color();
 const quad=(a,b,c,d)=>{pos.push(...a,...b,...c,...a,...c,...d);for(let i=0;i<6;i++)col.push(cc.r,cc.g,cc.b)};
 const hipOK=['uk','scot'].includes((PLACES[LOC]||{}).region)&&LON_SET;for(const {b,k,h} of L){if(k==='fach')continue;const Y0=b.y0||0,top=h+Y0,K=OLD_KINDS[k],hipB=hipOK&&hipFit(b);cc.set(K.dress);const pr=k==='oadby'?.18:.38,ch=k==='oadby'?.25:.5;
  for(const r of b.p){const n=r.length;if(n<3)continue;
   for(let i=0;i<n;i++){const a=r[i],q=r[(i+1)%n],dx=q[0]-a[0],dz=q[1]-a[1],l=Math.hypot(dx,dz);if(l<.3)continue;let nx=dz/l,nz=-dx/l;const mx=(a[0]+q[0])/2,mz=(a[1]+q[1])/2;
    const out=!inRing(mx+nx*.3,mz+nz*.3,b.p[0])||(r!==b.p[0]&&inRing(mx+nx*.3,mz+nz*.3,r));if(!out){nx=-nx;nz=-nz}
    const A=[a[0],top-ch,a[1]],B=[q[0],top-ch,q[1]],Ao=[a[0]+nx*pr,top-ch*.4,a[1]+nz*pr],Bo=[q[0]+nx*pr,top-ch*.4,q[1]+nz*pr],At=[a[0]+nx*pr,top,a[1]+nz*pr],Bt=[q[0]+nx*pr,top,q[1]+nz*pr],Ai=[a[0],top+.02,a[1]],Bi=[q[0],top+.02,q[1]];
    quad(A,B,Bo,Ao);quad(Ao,Bo,Bt,At);quad(At,Bt,Bi,Ai);
    if(k!=='oadby'&&!hipB){const P1=[a[0]+nx*.05,top+.02,a[1]+nz*.05],P2=[q[0]+nx*.05,top+.02,q[1]+nz*.05],P3=[q[0]+nx*.05,top+.75,q[1]+nz*.05],P4=[a[0]+nx*.05,top+.75,a[1]+nz*.05];quad(P1,P2,P3,P4);quad(P4,P3,P2,P1)}}}}
 if(!pos.length)return;const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.computeVertexNormals();
 const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.85,side:THREE.DoubleSide}));m.castShadow=m.receiveShadow=true;cityGroup.add(m)}
// slate (or clay tile) shading for pitched and mansard roofs, in world space
function slateify(m){m.onBeforeCompile=sh=>{
 sh.vertexShader='varying vec3 sW;varying vec3 sN;\n'+sh.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nsW=(modelMatrix*vec4(transformed,1.)).xyz;sN=normalize(mat3(modelMatrix)*objectNormal);');
 sh.fragmentShader='varying vec3 sW;varying vec3 sN;\nfloat sh1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}\nfloat sn2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(sh1(i),sh1(i+vec2(1,0)),f.x),mix(sh1(i+vec2(0,1)),sh1(i+vec2(1,1)),f.x),f.y);}\n'+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 {vec3 n=normalize(sN);if(abs(n.y)<.985){float hl=max(length(n.xz),.2);vec2 hz=n.xz/max(length(n.xz),1e-4);vec2 tg=vec2(-hz.y,hz.x);
  float al=dot(sW.xz,tg),s=sW.y/hl;float aa=max(fwidth(al),fwidth(s))+1e-4;float det=1.-smoothstep(.02,.06,aa);
  float row=floor(s/.2),fy=fract(s/.2),cx=al/.3+mod(row,2.)*.5,fx=fract(cx);float t=sh1(vec2(floor(cx),row));
  float pat=(.82+.3*t)*mix(.62,1.,smoothstep(0.,.22,fy))*mix(.7,1.,smoothstep(0.,.06,min(fx,1.-fx)));
  float moss=smoothstep(.55,.8,sn2(sW.xz*.35+s*.2))*.35;
  vec3 c=diffuseColor.rgb*mix(.95,pat,det);c=mix(c,c*vec3(.85,1.05,.7)+vec3(.0,.01,0.),moss);
  c*=.85+.3*sn2(vec2(al*.25,s*.4));diffuseColor.rgb=c;}}`)};
 m.customProgramCacheKey=()=>'slateV15';
 m.clone=function(){const c=THREE.MeshStandardMaterial.prototype.clone.call(this);return slateify(c)};return m}
// a real chimney stack: brick stack, stone coping and terracotta pots
function chimGeo(){const parts=[];const add=(g,r,gr,b)=>{g=g.toNonIndexed();const n=g.attributes.position.count,c=new Float32Array(n*3);for(let i=0;i<n;i++){c[i*3]=r;c[i*3+1]=gr;c[i*3+2]=b}g.setAttribute('color',new THREE.BufferAttribute(c,3));g.deleteAttribute('uv');parts.push(g)};
 add(new THREE.BoxGeometry(1.6,2.6,.9),.74,.7,.72);add(new THREE.BoxGeometry(1.8,.18,1.1).translate(0,1.3,0),1.7,1.75,1.8);add(new THREE.BoxGeometry(1.7,.12,1.0).translate(0,.95,0),1.5,1.5,1.55);
 for(const x of[-.5,0,.5]){add(new THREE.CylinderGeometry(.13,.16,.55,8).translate(x,1.66,0),1.25,.85,.62);add(new THREE.CylinderGeometry(.15,.15,.06,8).translate(x,1.96,0),1.2,.8,.6)}
 return oldMerge(parts)}
function oldMerge(gs){let n=0;for(const g of gs)n+=g.attributes.position.count;const P=new Float32Array(n*3),N=new Float32Array(n*3),C=new Float32Array(n*3);let o=0;
 for(const g of gs){P.set(g.attributes.position.array,o*3);N.set(g.attributes.normal.array,o*3);C.set(g.attributes.color.array,o*3);o+=g.attributes.position.count;g.dispose()}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));g.setAttribute('color',new THREE.BufferAttribute(C,3));return g}
// a slate dormer with a white sash window, facing +z
function dormerGeo(){const parts=[];const add=(g,r,gr,b)=>{g=g.toNonIndexed();const n=g.attributes.position.count,c=new Float32Array(n*3);for(let i=0;i<n;i++){c[i*3]=r;c[i*3+1]=gr;c[i*3+2]=b}g.setAttribute('color',new THREE.BufferAttribute(c,3));g.deleteAttribute('uv');parts.push(g)};
 add(new THREE.BoxGeometry(1.3,1.5,1.7).translate(0,.75,-.85),.3,.33,.36);
 const roofG=new THREE.BufferGeometry();const v=[-.8,1.5,.12, .8,1.5,.12, 0,2.15,.12, -.8,1.5,-1.7, 0,2.15,-1.7, .8,1.5,-1.7];
 const idx=[0,1,2, 0,2,4, 0,4,3, 1,5,4, 1,4,2];const pp=[];for(const i of idx)pp.push(v[i*3],v[i*3+1],v[i*3+2]);roofG.setAttribute('position',new THREE.Float32BufferAttribute(pp,3));roofG.computeVertexNormals();add(roofG,.27,.3,.33);
 add(new THREE.BoxGeometry(1.0,1.15,.06).translate(0,.78,.01),2.2,2.2,2.15);
 add(new THREE.BoxGeometry(.84,.99,.04).translate(0,.78,.05),.05,.06,.08);
 add(new THREE.BoxGeometry(.84,.05,.06).translate(0,.78,.06),2.2,2.2,2.15);add(new THREE.BoxGeometry(.04,.99,.06).translate(0,.78,.06),2.2,2.2,2.15);
 return oldMerge(parts)}
function oldNight(on){OLDU.uNight.value=on?1:0}
// pitched slate roofs and chimneys for London's rectangular buildings
function hipFit(b){if(b.v===13||b.h>45||b.h<6)return null;const r=b.p[0];const ang=footAng(r),c=Math.cos(ang),s=Math.sin(ang);
 let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(const [x,z] of r){const u=x*c+z*s,v=-x*s+z*c;x0=Math.min(x0,u);x1=Math.max(x1,u);z0=Math.min(z0,v);z1=Math.max(z1,v)}
 let a=0;for(let i=0;i<r.length;i++){const p=r[i],q=r[(i+1)%r.length];a+=p[0]*q[1]-q[0]*p[1]}a=Math.abs(a/2);
 const W=x1-x0,D=z1-z0;if(W*D<30||a/(W*D)<.72||Math.min(W,D)>26)return null;return {ang,c,s,x0,x1,z0,z1,W,D}}
function ukRoofs(city){const pos=[],chim=[],dorm=[],done=new Set();
 for(const b of city.buildings){const hf=hipFit(b);if(!hf)continue;const {ang,c,s,x0,x1,z0,z1,W,D}=hf;
  done.add(b);const H=Math.min(W,D)*.42,y=b.h+(b.y0||0)+.01,cu=(x0+x1)/2,cv=(z0+z1)/2,cx=cu*c-cv*s,cz=cu*s+cv*c;
  const ridge=Math.max(0,(Math.max(W,D)-Math.min(W,D))/2),ax=W>=D;
  const P=(u,v,h)=>[cx+(u*c-v*s),y+h,cz+(u*s+v*c)];const w2=W/2+.3,d2=D/2+.3;
  const A=P(-w2,-d2,0),B=P(w2,-d2,0),C=P(w2,d2,0),Dd=P(-w2,d2,0),R1=ax?P(-ridge,0,H):P(0,-ridge,H),R2=ax?P(ridge,0,H):P(0,ridge,H);
  const tri=(p,q,t)=>pos.push(...p,...q,...t);
  if(ax){tri(A,R1,R2);tri(A,R2,B);tri(C,R2,R1);tri(C,R1,Dd);tri(B,R2,C);tri(Dd,R1,A)}else{tri(B,R1,R2);tri(B,R2,C);tri(Dd,R2,R1);tri(Dd,R1,A);tri(A,R1,B);tri(C,R2,Dd)}
  for(const k of[-.32,.32]){const u=ax?k*W:0,v=ax?0:k*D;const [px,py,pz]=P(u,v,H*.55);chim.push(new THREE.Matrix4().compose(new THREE.Vector3(px,py+1.2,pz),new THREE.Quaternion().setFromAxisAngle(UP,-ang),new THREE.Vector3(1,1,1)))}
  // dormers on the long slopes of big roofs
  const Lg=Math.max(W,D),Sh=Math.min(W,D);if(Lg>9&&Sh>7&&b.h>8){const nd=Math.floor((Lg-4)/3.6);for(const side of[-1,1])for(let i=0;i<nd;i++){const t=(i+.5)/nd-.5,al=t*(Lg-4),inw=Sh/2+.3-1.1;
   const u=ax?al:side*inw,v=ax?side*inw:al;const [px,py,pz]=P(u,v,(1.1/(Sh/2+.3))*H-.25);const yaw=-ang+(ax?(side>0?0:Math.PI):(side>0?Math.PI/2:-Math.PI/2));
   dorm.push(new THREE.Matrix4().compose(new THREE.Vector3(px,py,pz),new THREE.Quaternion().setFromAxisAngle(UP,yaw),new THREE.Vector3(1,1,1)))}}}
 mansards(city,done,chim,dorm);
 if(pos.length){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.computeVertexNormals();
  const m=new THREE.Mesh(g,slateify(new THREE.MeshStandardMaterial({color:0x4a5258,roughness:.7,metalness:.1,side:THREE.DoubleSide})));m.castShadow=m.receiveShadow=true;m.userData.ukRoof=1;cityGroup.add(m)}
 if(chim.length){const im=instances(chimGeo(),new THREE.MeshStandardMaterial({color:0x8a4a34,roughness:.85,vertexColors:true}),chim);im.userData.ukRoof=1}
 if(dorm.length){const im=instances(dormerGeo(),new THREE.MeshStandardMaterial({vertexColors:true,roughness:.5,metalness:.05}),dorm);im.userData.ukRoof=1}}
// mansard roofs: a steep slate band around every London roofline that didn't get a hip roof, with dormers, a lead flat and party-wall chimneys
function mansards(city,done,chim,dorm){const pos=[],cap=[];chim=chim||[];dorm=dorm||[];
 for(const b of city.buildings){if(done.has(b)||b.h>60||b.h<6)continue;const goth=b.v===13,inset=goth?5:2.6,rise=goth?7:3.4;
  for(const r of b.p){const n=r.length;if(n<3)continue;const ins=[];
   for(let i=0;i<n;i++){const a=r[i],q=r[(i+1)%n],dx=q[0]-a[0],dz=q[1]-a[1],l=Math.hypot(dx,dz)||1;let nx=-dz/l,nz=dx/l;const mx=(a[0]+q[0])/2,mz=(a[1]+q[1])/2;
    const inside=inRing(mx+nx*.6,mz+nz*.6,b.p[0])&&!(r!==b.p[0]&&inRing(mx+nx*.6,mz+nz*.6,r));if(!inside){nx=-nx;nz=-nz}const k=Math.min(inset,l*.45);ins.push({a,q,l,nx,nz,k,ia:[a[0]+nx*k,a[1]+nz*k],iq:[q[0]+nx*k,q[1]+nz*k]})}
   const y=b.h+(b.y0||0)+.02,Y=b.h+(b.y0||0)+rise;for(let i=0;i<n;i++){const e=ins[i],f=ins[(i+1)%n];
    pos.push(e.a[0],y,e.a[1],e.q[0],y,e.q[1],e.iq[0],Y,e.iq[1], e.a[0],y,e.a[1],e.iq[0],Y,e.iq[1],e.ia[0],Y,e.ia[1]);
    pos.push(e.q[0],y,e.q[1],f.ia[0],Y,f.ia[1],e.iq[0],Y,e.iq[1]);
    if(!goth&&r===b.p[0]&&e.k>2.2){const nd=Math.floor((e.l-2)/3.4),yaw=Math.atan2(-e.nx,-e.nz);for(let j=0;j<nd;j++){const t=(j+.5)/nd*(1-2/e.l)+1/e.l;const px=e.a[0]+(e.q[0]-e.a[0])*t+e.nx*.55,pz=e.a[1]+(e.q[1]-e.a[1])*t+e.nz*.55;
     dorm.push(new THREE.Matrix4().compose(new THREE.Vector3(px,y+.55*rise/inset,pz),new THREE.Quaternion().setFromAxisAngle(UP,yaw),new THREE.Vector3(1,1,1)))}}
    if(!goth&&r===b.p[0]&&e.l>5){const nc=Math.max(1,Math.floor(e.l/9));for(let j=0;j<nc;j++){const t=(j+.5)/nc;const px=e.ia[0]+(e.iq[0]-e.ia[0])*t,pz=e.ia[1]+(e.iq[1]-e.ia[1])*t;
     if((i+j)%2===0)chim.push(new THREE.Matrix4().compose(new THREE.Vector3(px,Y+1.1,pz),new THREE.Quaternion().setFromAxisAngle(UP,Math.atan2(e.q[0]-e.a[0],e.q[1]-e.a[1])+Math.PI/2),new THREE.Vector3(1,1,1)))}}}
   if(r===b.p[0]&&n>=3){const sh=new THREE.Shape(ins.map(e=>new THREE.Vector2(e.ia[0],-e.ia[1])));const g=new THREE.ShapeGeometry(sh);g.rotateX(-Math.PI/2);g.translate(0,Y-.05,0);const nn=g.toNonIndexed().attributes.position.array;for(let i=0;i<nn.length;i++)cap.push(nn[i]);g.dispose()}}}
 if(pos.length){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.computeVertexNormals();
  const m=new THREE.Mesh(g,slateify(new THREE.MeshStandardMaterial({color:0x48535a,roughness:.65,metalness:.15,side:THREE.DoubleSide})));m.castShadow=m.receiveShadow=true;m.userData.ukRoof=1;cityGroup.add(m)}
 if(cap.length){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(cap,3));g.computeVertexNormals();
  const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:0x6c7276,roughness:.55,metalness:.2,side:THREE.DoubleSide}));m.receiveShadow=true;m.userData.ukRoof=1;cityGroup.add(m)}}
