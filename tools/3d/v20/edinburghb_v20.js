// ---------- v20: Edinburgh Old Town, style B (Dec 2026) ----------
// With Look = Cartoon, edinburgh_oldtown loads models/oldtown_B.glb (kit/oldtown_B/p*.py; brief in assets_plan/oldtown/)
// instead of edioldtown_fn.glb. Loaded after edinburgh_v20.js: takes over fnPlace('edinburgh_oldtown') and reuses its
// eoKeep. Collision (blds), groundAt, lands and everything the missions make are untouched. In the GLB (game coordinates):
//   otB_b_i_j         walls, roofs, ground per 190 m map square (always drawn)
//   otB_m_i_j         turrets, dormer roofs, bunting per 95 m square (within OTB.R.m)
//   otB_d_i_j         kerbs, awnings, flower beds per 47.5 m square (within OTB.R.d)
//   otB_h_0_0         castle rock, castle, spires (always); fountain (the game's animated water veils stay)
//   P_<kind>_<lod>    prototypes, instanced here with a LOD each (trees, bushes, lamps, chimney pots, flower boxes, lanterns)
//   otB_inst          extras: names, distances and dir; the packed numbers are the raw bytes of otB_data. box = every upright stone/painted block and picture pane of the town, win = the
//                     stone dressings and sashes of the windows, quo = quoins. otbCell() builds the meshes of a square the
//                     first time she comes near it and frees the small ones again when she is far away.
// House colours are vertex tints. Night: window maps (16 x 16 windows before they repeat), the atlas' own glow map, warm
// lights that follow her. Wet setts: puddles in the shader.
const OTB={root:null,cells:[],kinds:{},mats:{},lights:[],hid:[],night:null,cam:new THREE.Vector3(1e9,0,1e9),dir:new THREE.Vector3(),last:[9,9,9,null,0,0],job:null,ms:1.5,pre:30,box:null,win:null,quo:null,R:{b:1e9,h:1e9,m:165,d:46},az:[-.80,-.60],el:33,lt:0,lan:[],U:{uN:{value:0},uT:{value:0}}};
const OTB_CELL=[190,95,47.5,1e6];
const OTB_TINT={otB_stone:.80,otB_ashlar:.80,otB_harl:.76,otB_facA:.80,otB_facB:.76,otB_facC:.80,otB_flags:[.70,.655,.575],otB_setts:[.86,.78,.66],otB_slate:[1.0,.86,.64],otB_rock:.80,otB_lawn:[1.05,.86,.80],otB_leaf:[.92,.86,.66],otB_atlas:.86,otB_metal:1};
function otbRaw(ex,k,T){const d=ex.dir[k];return new T(ex.raw.slice(d[0],d[0]+d[1]).buffer)}
function otbMat(mt){const n=mt.name=mt.name.replace(/\.\d+$/,'');if(mt.userData.otb)return;mt.userData.otb=1;
 {const t=OTB_TINT[n]||1;if(t.length)mt.color.setRGB(mt.color.r*t[0],mt.color.g*t[1],mt.color.b*t[2]);else mt.color.multiplyScalar(t)}if(mt.emissiveMap){mt.emissive.setRGB(1,1,1);mt.emissiveIntensity=0;
  if(/fac[ABC]/.test(n)){const t=mt.emissiveMap;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(.25,.25);t.needsUpdate=true}}
 if(mt.map)mt.map.anisotropy=4;
 if(n==='otB_setts'||n==='otB_flags')otbWet(mt,n==='otB_setts'?1:.45);if(n==='otB_lawn'||n==='otB_leaf')otbPatch(mt,n);if(n==='otB_rock')otbCrag(mt);if(n==='otB_stone')otbCalm(mt,.2)
 if(n==='otB_water'){mt.envMapIntensity=1.3}else mt.envMapIntensity=n==='otB_metal'?1.1:.55}
const OTB_NOISE=`float obH(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float obN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(obH(i),obH(i+vec2(1,0)),f.x),mix(obH(i+vec2(0,1)),obH(i+vec2(1,1)),f.x),f.y);}`;
function otbWorld(sh){sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vOb;').replace('#include <begin_vertex>','#include <begin_vertex>\n#ifdef USE_INSTANCING\nvOb=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;\n#else\nvOb=(modelMatrix*vec4(transformed,1.)).xyz;\n#endif');
 sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vOb;\n'+OTB_NOISE)}
// the ground's tile comes from the world position (no coordinates to download, no drift far from the middle)
function otbGround(sh,t){sh.fragmentShader=sh.fragmentShader.replace('#include <map_fragment>','{diffuseColor*=texture2D(map,vOb.xz/'+t.toFixed(3)+');}\n#include <map_fragment_>')}
// wet stone: broad damp patches (darker, smoother) and puddles that mirror the sky; large soft tone changes hide the tile
function otbWet(mt,k){mt.onBeforeCompile=sh=>{otbWorld(sh);otbGround(sh,k===1?2.88:3.6);
 sh.fragmentShader=sh.fragmentShader.replace('#include <map_fragment_>',`
float obw;{vec2 q=vOb.xz;float a=obN(q/17.)*.6+obN(q/5.)*.4;obw=smoothstep(.50,.74,a+.16*obN(q/1.1))*${k.toFixed(2)};
 diffuseColor.rgb*=(.80+.42*obN(q/9.+31.))*mix(1.,.62,obw);diffuseColor.rgb*=mix(vec3(1.),vec3(1.06,1.,.92),obN(q/26.));}`)
  .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor+.18,.16,obw);')};
 mt.customProgramCacheKey=()=>'otbWet'+k;mt.needsUpdate=true}
// the crag: faceted; the tile is projected on each facet, grass grows on whatever is flat enough
function otbCrag(mt){mt.flatShading=true;mt.side=THREE.DoubleSide;mt.onBeforeCompile=sh=>{otbWorld(sh);
 sh.fragmentShader=sh.fragmentShader.replace('#include <map_fragment>',`{vec3 gn=normalize(cross(dFdx(vOb),dFdy(vOb)));if(dot(gn,cameraPosition-vOb)<0.)gn=-gn;
 vec2 tg=normalize(vec2(-gn.z,gn.x)+1e-4);vec2 cu=gn.y>.62?vOb.xz/9.:vec2(dot(vOb.xz,tg),vOb.y)/11.;vec3 t=texture2D(map,cu).rgb;t=mix(t,vec3(.21,.185,.165),.5);t=mix(t,vec3(dot(t,vec3(.33))),.4)*.95;
 float n=obN(vOb.xz/6.+vOb.y/9.),m=obN(vOb.xz/1.7+vOb.y/2.3);t*=.80+.42*n;t=mix(t,t*vec3(.92,1.,1.10),smoothstep(.4,.8,obN(vOb.xz/19.+7.)));
 float g=smoothstep(.56,.70,gn.y+(m-.5)*.22+(n-.5)*.16)*smoothstep(-.2,.5,vOb.y);vec3 gr=mix(vec3(.055,.135,.020),vec3(.19,.29,.05),m*.6+n*.4);
 float ms=smoothstep(.62,.80,obN(vec2(dot(vOb.xz,tg)/2.6,vOb.y/7.)))*.45;t=mix(t,gr*.8,ms);diffuseColor.rgb*=mix(t,gr*1.25,g);}`)};mt.customProgramCacheKey=()=>'otbCrag';mt.needsUpdate=true}
// stone walls: less contrast from block to block (k), more slow change across a wall: warm and cool patches, darker foot of the wall
function otbCalm(mt,k){mt.onBeforeCompile=sh=>{otbWorld(sh);const T=(.10+k*.36).toFixed(3);
 sh.fragmentShader=sh.fragmentShader.replace('#include <map_fragment>',`{vec4 a=texture2D(map,vMapUv),b=texture2D(map,vMapUv,7.);a.rgb=mix(a.rgb,b.rgb,${k.toFixed(2)});
 vec2 q=vec2(vOb.x+vOb.z*.7,vOb.y*1.25+vOb.z*.3);float n=obN(q/10.)*.62+obN(q/3.6+5.)*.38;a.rgb*=1.+(n-.5)*2.*${T}*1.35;a.rgb*=mix(vec3(1.05,1.,.92),vec3(.95,.99,1.06),smoothstep(.25,.75,obN(q/16.+11.)));diffuseColor*=a;}`)};
 mt.customProgramCacheKey=()=>'otbCalm'+k;mt.needsUpdate=true}
function otbPatch(mt,n){const lawn=n==='otB_lawn',rock=n==='otB_rock';mt.onBeforeCompile=sh=>{otbWorld(sh);if(lawn)otbGround(sh,3);
 sh.fragmentShader=sh.fragmentShader.replace(lawn?'#include <map_fragment_>':'#include <map_fragment>',(lawn?'':'#include <map_fragment>\n')+'{vec2 q=vOb.xz;'+(lawn?
  'float n=obN(q/13.)*.6+obN(q/4.)*.4;float s=smoothstep(-.15,.15,sin((q.x*.8+q.y*.6)*1.4));diffuseColor.rgb*=(.70+.55*n)*(.90+.18*s);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.5,1.15,.5),smoothstep(.55,.85,obN(q/8.+9.))*.55);':
  rock?'diffuseColor.rgb=mix(diffuseColor.rgb,vColor.rgb*vec3(.30,.25,.20),.38);float n=obN(vec2(q.x+q.y,vOb.y*1.5)/7.)*.6+obN(vec2(q.x-q.y,vOb.y)/2.3)*.4;diffuseColor.rgb*=.72+.6*n;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.17,.27,.07)*(.6+.8*n),smoothstep(.60,.75,obN(q/6.+vOb.y/9.))*.55);':
  'diffuseColor.rgb*=.86+.3*obN(q/3.1);')+'}')};
 mt.customProgramCacheKey=()=>'otbPatch'+n;mt.needsUpdate=true}
// ---- packed blocks -> meshes -----------------------------------------------------------------------------------------
function otbOut(){return{p:[],u:[],c:[],i:[]}}
// a face: centre-frame corners (right-handed as seen from outside), uv in metres or an atlas rect
function otbFace(O,P,uv,r,g,b){const o=O.p.length/3;for(let k=0;k<4;k++){O.p.push(P[k*3],P[k*3+1],P[k*3+2]);O.u.push(uv[k*2],uv[k*2+1]);O.c.push(r,g,b)}O.i.push(o,o+1,o+2,o,o+2,o+3)}
const otbP=new Array(12),otbV=new Array(8);
function otbBox(O,cx,cy,cz,a,hu,hw,hn,r,g,b,s,ch,rect){const ux=Math.cos(a),uz=-Math.sin(a),nx=-uz,nz=ux,f=ch?Math.min(.035,hu*.4,hw*.4,hn):0,e=hn-f;
 const T=3.6,ou=((cx*.731+cz*.417)%1+1)%1,ow=((cy*.277+cx*.13)%1+1)%1;
 const F=(q,m,k)=>{for(let j=0;j<4;j++){const u=q[j*3],w=q[j*3+1],n=q[j*3+2];otbP[j*3]=cx+ux*u+nx*n;otbP[j*3+1]=cy+w;otbP[j*3+2]=cz+uz*u+nz*n;
   if(rect){otbV[j*2]=j===1||j===2?rect[2]:rect[0];otbV[j*2+1]=j>1?rect[1]:rect[3]}else{otbV[j*2]=(m===1?n:u)/T+ou;otbV[j*2+1]=-(m===2?n:w)/T+ow}}
  otbFace(O,otbP,otbV,r*k,g*k,b*k)};
 const U=hu,W=hw,N=hn;
 if(!(s&2))F([-U+f,-W+f,N,U-f,-W+f,N,U-f,W-f,N,-U+f,W-f,N],0,1);if(!(s&1))F([U,-W,-N,-U,-W,-N,-U,W,-N,U,W,-N],0,1);
 if(!(s&4))F([-U,W,e,U,W,e,U,W,-N,-U,W,-N],2,1);if(!(s&8))F([-U,-W,-N,U,-W,-N,U,-W,e,-U,-W,e],2,.8);
 if(!(s&16))F([-U,-W,-N,-U,-W,e,-U,W,e,-U,W,-N],1,1);if(!(s&32))F([U,-W,e,U,-W,-N,U,W,-N,U,W,e],1,1);
 if(f){const h=1.14;if(!(s&4))F([-U+f,W-f,N,U-f,W-f,N,U,W,e,-U,W,e],0,h);if(!(s&8))F([-U,-W,e,U,-W,e,U-f,-W+f,N,-U+f,-W+f,N],0,.9);
  if(!(s&16))F([-U,-W,e,-U+f,-W+f,N,-U+f,W-f,N,-U,W,e],0,h);if(!(s&32))F([U-f,-W+f,N,U,-W,e,U,W,e,U-f,W-f,N],0,h)}}
function otbAt(k){return OTB.at[k]}
function otbIndex(ex){const D=OTB.D={B:new Map()};// sort every record into its map square once
 const raw=otbRaw(ex,'box',Uint8Array),dv=new DataView(raw.buffer),n=raw.length/20;OTB.dv=dv;
 const put=(l,x,z,t,i)=>{const c=OTB_CELL[l],k=l+'_'+Math.floor((x+380)/c)+'_'+Math.floor((z+380)/c);let e=D.B.get(k);if(!e)D.B.set(k,e={l,b:[],w:[],q:[]});e[t].push(i)};
 for(let i=0;i<n;i++)put(dv.getUint8(i*20+18),dv.getInt16(i*20,true)/64,dv.getInt16(i*20+4,true)/64,'b',i);
 OTB.win=otbRaw(ex,'win',Int16Array);for(let i=0;i<OTB.win.length/8;i++)put(2,OTB.win[i*8]/50,OTB.win[i*8+2]/50,'w',i);
 OTB.quo=otbRaw(ex,'quo',Int16Array);for(let i=0;i<OTB.quo.length/6;i++)put(2,OTB.quo[i*6]/50,OTB.quo[i*6+2]/50,'q',i);
 OTB.at=JSON.parse(ex.atlas).map(a=>[(a[0]+.5)/2048,(a[1]+.5)/1536,(a[0]+a[2]-.5)/2048,(a[1]+a[3]-.5)/1536])}
function* otbCellJob(e){let work=0;const S=otbOut(),A=otbOut(),dv=OTB.dv,sq=v=>v/31*v/31;
 for(const i of e.b){if(++work%24===0)yield;const o=i*20,g=k=>dv.getInt16(o+k*2,true),c=dv.getUint16(o+14,true),t=dv.getUint8(o+16),s=dv.getUint8(o+17);
  otbBox(t===255?S:A,g(0)/64,g(1)/200,g(2)/64,g(3)/1e4,g(4)/400,g(5)/400,g(6)/1000,sq(c>>10),sq(c>>5&31),sq(c&31),s&63,s&128&&e.l===2,t===255?null:OTB.at[t])}
 const W=OTB.win,names=OTB.wn;
 for(const i of e.w){if(++work%6===0)yield;const o=i*8,a=W[o+3]/1000,b=a+Math.PI,w=W[o+4]/100,h=W[o+5]/100,k=W[o+7]/100,x=W[o]/50,y=W[o+1]/50,z=W[o+2]/50,ux=Math.cos(a),uz=-Math.sin(a),nx=uz,nz=-ux,t=.17;// N = (Uz,0,-Ux)
  const bx=(u,v,n0,n1,hu,hw,m,s)=>{const n=(n0+n1)/2;otbBox(S,x+ux*u+nx*n,y+v,z+uz*u+nz*n,b,hu,hw,(n1-n0)/2,k*m,k*m*.93,k*m*.80,s,0,null)};
  otbBox(A,x+nx*.035,y+h/2,z+nz*.035,b,w/2,h/2,0,1,1,1,61,0,OTB.at[names[W[o+6]]]);
  bx(-w/2-t/2+.01,h/2,0,.15,t/2,h/2,1,13);bx(w/2+t/2-.01,h/2,0,.15,t/2,h/2,1,13);bx(0,h+t*.75,0,.2,w/2+t*1.25,t*.76,1.06,1);bx(0,-.075,0,.26,w/2+t*1.3,.085,1.06,1)}
 const Q=OTB.quo;for(const i of e.q){yield;const o=i*6,x=Q[o]/50,y0=Q[o+1]/50,z=Q[o+2]/50,hh=Q[o+5]/100,m=Math.max(1,Math.floor(hh/.62)),st=(hh-.52)/m;
  for(let j=0;j<m;j++){const y=y0+.52+j*st+st/2,l1=j%2?.62:.38,l2=j%2?.38:.62,k=.86+.07*((j*7)%3);
   for(const [a,u0,u1,s] of[[Q[o+3]/1000,-l1,.10,1],[Q[o+4]/1000,-.10,l2,1]]){const ux=Math.cos(a),uz=-Math.sin(a),nx=uz,nz=-ux,u=(u0+u1)/2;otbBox(S,x+ux*u+nx*.05,y,z+uz*u+nz*.05,a+Math.PI,(u1-u0)/2,st/2-.025,.05,k,k*.93,k*.80,s,1,null)}}}
 const out=[];for(const [O,m] of[[S,e.l===3?OTB.mats.hstone:OTB.mats.fstone],[A,OTB.mats.fatlas]]){if(!O.i.length)continue;yield;const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(O.p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(O.u,2));
  yield;const c=new Uint8Array(O.c.length);for(let i=0;i<c.length;i++)c[i]=Math.min(255,O.c[i]*255);g.setAttribute('color',new THREE.BufferAttribute(c,3,true));g.setIndex(O.i);g.computeBoundingSphere();
  const me=new THREE.Mesh(g,m);me.name='otB_gen';me.userData.keepGeo=true;me.castShadow=e.l<1||e.l>2;me.receiveShadow=true;out.push(me)}
 return out}
function otbCell(e){const G=otbCellJob(e);let r;do r=G.next();while(!r.done);return r.value}
function otbShow(s,gen){s.gen=gen;for(const g of gen){g.visible=s.on;OTB.root.add(g);s.o.push(g)}}
// a little of the nearest waiting square every frame (OTB.ms per frame), never a whole one at once
function otbWork(){if(!OTB.job){let b=null;for(const s of OTB.cells)if(s.want&&!s.gen&&s.rec&&(!b||s.d<b.d))b=s;if(!b)return;OTB.job={s:b,G:otbCellJob(b.rec)}}
 const J=OTB.job,t=performance.now();if(!J.s.want){OTB.job=null;return}let r;do r=J.G.next();while(!r.done&&performance.now()-t<OTB.ms);if(r.done){otbShow(J.s,r.value);OTB.job=null}}
// ---- instanced props --------------------------------------------------------------------------------------------------
function otbKinds(m,ex){const pro={},I=JSON.parse(ex.inst),q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0);OTB.kinds={};
 for(const o of m.children.slice()){const p=/^P_([a-z]+)_(\d)$/.exec(o.name);if(p){(pro[p[1]]=pro[p[1]]||[])[+p[2]]=o;m.remove(o)}}
 for(const k in I){const P=pro[k];if(!P)continue;const a=otbRaw(ex,'i_'+k,Int16Array),n=a.length/7,K={d:I[k].d,M:[],x:[],y:[],z:[],ims:[]};
  for(let i=0;i<n;i++){const s=a.subarray(i*7,i*7+7),x=s[0]/50,y=s[1]/50,z=s[2]/50;K.M.push(new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),q.setFromAxisAngle(Y,s[3]/1000+(/^(fbox|lantern|awn)/.test(k)?Math.PI:0)),new THREE.Vector3(s[4]/100,s[5]/100,s[6]/100)));K.x.push(x);K.y.push(y);K.z.push(z)}K.cur=new Int8Array(n).fill(-2);K.r=0;
  P.forEach((pr,l)=>{const parts=[];pr.updateWorldMatrix(true,true);pr.traverse(c=>{if(c.isMesh)parts.push(c)});
   K.ims[l]=parts.map(c=>{const g=c.geometry.clone();g.applyMatrix4(c.matrixWorld);g.computeBoundingSphere();K.r=Math.max(K.r,(g.boundingSphere.radius+g.boundingSphere.center.length())*1.3+.5);const im=new THREE.InstancedMesh(g,c.material,n);im.count=0;im.frustumCulled=false;im.castShadow=/^(tree|treeb|lamp)$/.test(k)&&l<2;im.receiveShadow=l<2;im.userData.keepGeo=true;im.userData.phSkip=1;im.name='otB_i_'+k+l;m.add(im);return im})});
  OTB.kinds[k]=K}}
// what to draw from here. Fast: the phone code's own view wedge (phIn/phShade, phone_v20.js); High: every direction, further out
function otbLod(force){const c=camera.position,L=OTB.last,f=camera.getWorldDirection(OTB.dir),jump=Math.hypot(c.x-OTB.cam.x,c.z-OTB.cam.z),fast=PH.on,now=performance.now();
 const moved=force||L[3]!==fast||L[4]!==camera.fov*camera.aspect||jump>1||Math.abs(c.y-OTB.cam.y)>1.5||fast&&Math.abs(f.x-L[0])+Math.abs(f.y-L[1])+Math.abs(f.z-L[2])>.05;
 if(!moved&&now-L[5]<500)return;const cut=force||jump>25;OTB.cam.copy(c);OTB.last=[f.x,f.y,f.z,fast,camera.fov*camera.aspect,now];
 if(fast)phCone0();const V=fast?PH.cone:null,q=high?1.5:1;
 for(const k in OTB.kinds){const K=OTB.kinds[k],n=K.ims.map(()=>0),cur=K.cur,D=K.d,sh=/^(tree|treeb|lamp)$/.test(k)?8:0;let ch=force;
  for(let i=0;i<K.M.length;i++){const ax=K.x[i]-c.x,az=K.z[i]-c.z,d=Math.hypot(ax,az,(K.y[i]-c.y)*.5);let l=0;while(l<D.length&&d>=D[l]*q*(cur[i]===l?1.08:1))l++;
   if(l>=K.ims.length)l=-1;else if(V&&d>16&&!phIn(V,ax,az,K.r)&&!(sh&&d<70&&phShade(V,ax,az,K.r,sh)))l=-1;if(l!==cur[i]){cur[i]=l;ch=true}}
  if(!ch)continue;for(let i=0;i<K.M.length;i++){const l=cur[i];if(l<0)continue;for(const im of K.ims[l])im.setMatrixAt(n[l],K.M[i]);n[l]++}
  K.ims.forEach((A,l)=>{for(const im of A){im.count=n[l];im.visible=n[l]>0;im.instanceMatrix.needsUpdate=true}})}
 // map squares: distance from the camera to the square. They are built ahead of time (OTB.pre metres before they show)
 for(const s of OTB.cells){const ax=Math.max(s.x0-c.x,0,c.x-s.x1),az=Math.max(s.z0-c.z,0,c.z-s.z1),d=s.d=Math.hypot(ax,az),R=OTB.R[s.l]*(s.l==='d'?q:1);
  s.on=d<R*(s.on?1.04:1);s.want=d<R+OTB.pre;
  if(cut&&s.on&&s.rec&&!s.gen){if(OTB.job&&OTB.job.s===s)OTB.job=null;otbShow(s,otbCell(s.rec))}
  if(s.gen&&s.l==='d'&&d>R+75){for(const g of s.gen){OTB.root.remove(g);g.geometry.dispose()}s.o=s.o.filter(o=>!s.gen.includes(o));s.gen=null}
  for(const o of s.o)o.visible=s.on}}
// ---- put / undo -------------------------------------------------------------------------------------------------------
function otbHide(o){if(eoKeep(o)){const T=typeof MATS!=='undefined'&&MATS.tree;let t=false;if(T&&!o.isLight)o.traverse(c=>{if(c.isMesh){const g=fnkOrigGeo(c);if(g===T.trunk||g===T.crown)t=true}});if(nbIsLamp(o))t=true;return t}// the street trees and lamps: ours stand on the same spots, with a far version
 return true}
function otbPut(m){OTB.root=m;OTB.cells=[];OTB.mats={};OTB.night=null;let ex={},raw=null;const fl=new Map(),sq={};
 m.traverse(o=>{if(o.userData&&o.userData.dir)ex=Object.assign({},o.userData);if(o.geometry&&o.geometry.attributes._data)raw=o});ex.dir=JSON.parse(ex.dir);ex.raw=raw.geometry.attributes._data.array;raw.parent.remove(raw);otbIndex(ex);OTB.lan=JSON.parse(ex.lanterns||'[]');
 const flat=mt=>{let f=fl.get(mt);if(!f){f=mt.clone();f.onBeforeCompile=mt.onBeforeCompile;f.customProgramCacheKey=mt.customProgramCacheKey;f.userData={otb:1};f.flatShading=true;fl.set(mt,f)}return f};
 m.traverse(o=>{if(!o.isMesh)return;otbMat(o.material);const n=o.material.name;if(/setts|flags|lawn|water/.test(n))o.castShadow=false});
 for(const o of m.children){const p=/^otB_([bmdh])_(\d+)_(\d+)$/.exec(o.name);if(!p)continue;const l=p[1];
  if(l!=='h')o.traverse(c=>{if(c.isMesh){c.material=flat(c.material);if(l!=='b')c.castShadow=false}});if(l==='h')continue;(sq[l+'_'+p[2]+'_'+p[3]]=sq[l+'_'+p[2]+'_'+p[3]]||[]).push(o)}
 let st=null,at=null;m.traverse(o=>{if(o.isMesh){if(o.material.name==='otB_stone'&&!st)st=o.material;if(o.material.name==='otB_atlas'&&!at)at=o.material}});
 const base=x=>{for(const [k,v] of fl)if(v===x)return k;return x};OTB.mats.fstone=flat(base(st));OTB.mats.fatlas=flat(base(at));OTB.mats.hstone=OTB.mats.fstone.clone();otbCalm(OTB.mats.hstone,.55);OTB.mats.fatlas.polygonOffset=true;OTB.mats.fatlas.polygonOffsetFactor=OTB.mats.fatlas.polygonOffsetUnits=-1;
 const nm=ex.atlasn?JSON.parse(ex.atlasn):null;OTB.wn=[];for(let i=0;i<10;i++)OTB.wn.push(nm.indexOf('w'+i));for(let i=0;i<4;i++)OTB.wn.push(nm.indexOf('g'+i));
 const all=new Set([...Object.keys(sq),...[...OTB.D.B.keys()].map(k=>'bmdh'[+k[0]]+k.slice(1))]);
 for(const k of all){const [l,i,j]=k.split('_'),c=OTB_CELL['bmdh'.indexOf(l)];OTB.cells.push({l,x0:i*c-380,z0:j*c-380,x1:(+i+1)*c-380,z1:(+j+1)*c-380,o:sq[k]||[],rec:OTB.D.B.get('bmdh'.indexOf(l)+k.slice(1))||null,gen:null})}
 for(const o of m.children)if(/^(otB_h|fountain)/.test(o.name))o.traverse(c=>{if(c.isMesh&&/_(stone|ashlar|facA|facC)$/.test(c.material.name))otbCalm(c.material,/fac/.test(c.material.name)?.35:.55)});
 otbKinds(m,ex);OTB.set=new Set();m.traverse(o=>{if(o.isMesh)OTB.set.add(o.material)});OTB.set.add(OTB.mats.fstone);OTB.flood=new Set([OTB.mats.hstone]);for(const o of m.children)if(/^otB_h/.test(o.name))o.traverse(c=>{if(c.isMesh&&/stone|ashlar/.test(c.material.name))OTB.flood.add(c.material)});OTB.set.add(OTB.mats.fatlas);OTB.fl=fl;
 // the Ross Fountain: hide the game's solid parts and its dark water, keep the animated veils
 OTB.hid=[];if(EDC&&EDC.fGroup)for(const c of EDC.fGroup.children)if(c.visible&&c.material!==EDC.fMat){c.visible=false;OTB.hid.push(c)}
 OTB.lights=[];for(const [i,d] of[[7,20],[6,15],[6,15],[5,14]]){const l=new THREE.PointLight(0xffb866,0,d,1.5);l.userData.i=i;cityGroup.add(l);OTB.lights.push(l)}
 if(EDC&&EDC.fountain)OTB.lights[0].position.set(EDC.fountain[0]-3.4,3.1,EDC.fountain[1]-3.4);
 {const h=new THREE.HemisphereLight(0xa8ccff,0x9a7a54,0);h.userData.i=.75;h.userData.d=.55;cityGroup.add(h);OTB.lights.push(h)}
 OTB.cam.set(1e9,0,1e9);otbLod(true);otbTick(true);try{skyApply()}catch(e){}}
function otbTick(force){if(!OTB.root)return;if(!force)otbWork();const n=night?1:0;
 if(OTB.night!==n){OTB.night=n;for(const mt of OTB.set){if(mt.emissiveMap)mt.emissiveIntensity=n?(/atlas/.test(mt.name)?1.35:1.25):0}
  for(const mt of OTB.flood){if(mt.emissiveMap!==mt.map){mt.emissiveMap=mt.map;mt.needsUpdate=true}mt.emissive.setRGB(1,.56,.24);mt.emissiveIntensity=n?.13:0}// the castle is floodlit at night
  for(const l of OTB.lights)l.intensity=n?l.userData.i:(l.userData.d||0)}
 const t=performance.now();if(!force&&t-OTB.lt<500)return;OTB.lt=t;const P=her.position;// three warm lights sit on the lamps and lanterns nearest to her
 if(!OTB.src)OTB.src=EO_SRC.slice(0,EO_LAMPS.length+EO_LAMPS2.length);const near=OTB.src.concat(OTB.lan).map(l=>[l,Math.hypot(l[0]-P.x,l[2]-P.z)]).sort((a,b)=>a[1]-b[1]);
 for(let i=1;i<4;i++){const l=near[i-1]&&near[i-1][0];if(l)OTB.lights[i].position.set(l[0],l[1]+.2,l[2])}}
function otbUndo(){OTB.job=null;for(const c of OTB.hid)c.visible=true;OTB.hid=[];for(const l of OTB.lights)l.parent&&l.parent.remove(l);OTB.lights=[];
 try{if(OTB.root)OTB.root.traverse(o=>{if(o.isInstancedMesh){o.geometry.dispose();o.dispose()}else if(o.name==='otB_gen')o.geometry.dispose()});for(const f of (OTB.fl||new Map()).values())f.dispose()}catch(e){dbgNote('old town B',e)}
 OTB.root=null;OTB.cells=[];OTB.kinds={};OTB.D=null;OTB.dv=null;setTimeout(()=>{try{skyApply()}catch(e){}},0)}
fnPlace('edinburgh_oldtown',{url:'models/oldtown_B.glb',hide:otbHide,put:otbPut,undo:otbUndo});
// the Old Town's own sun: from behind her when she arrives (west-north-west), so the fountain, the crag and the castle are lit
{const _sa=skyApply;let was=false;skyApply=function(){const on=!!(OTB.root&&FNP.root===OTB.root&&LOC==='edinburgh_oldtown');
  if(on!==was){was=on;SKY.envKey=''}if(!on)return _sa.apply(this,arguments);
  const p=SKYPRE[skyRegion()],a=p.az,e=p.el;p.az=OTB.az;p.el=OTB.el;try{return _sa.apply(this,arguments)}finally{p.az=a;p.el=e}}}
{const _lt=lookTick;lookTick=function(){_lt();if(OTB.root)try{otbTick(false)}catch(e){dbgNote('old town B',e)}}}
// just before a picture is drawn, so camera cuts are right (phone_v20.js wraps this one: its view wedge is fresh)
{const _r=composer.render;composer.render=function(){if(OTB.root)try{otbLod(false)}catch(e){dbgNote('old town B',e)}return _r.apply(composer,arguments)}}
