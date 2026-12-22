// ---------- v22: Kite Beach, style B (Dec 2026) ----------
// With Look = Cartoon, kite_beach_in (anniversary stage 1) loads models/kite_B.glb (Blender scene kite_B, tools/3d/kit/kite_B/p*.py).
// It wins over the first Blender beach (a2FnBeach, models/kitebeach_fn.glb, file kept): that loader is switched off here, so the plain beach
// stays underneath, hidden by fnPlace, and comes back when the look changes. No collision, ground height or walk area is touched.
// In the GLB, in GAME coordinates: kiB_sand, kiB_sea, kiB_s_<cell> the still things, kiB_far the coast, P_<kind>_<lod> prototypes with their spots in
// kiB_inst (extras {kind:[[x,y,z,rot,scale]]}), K_<name> things that move (kites, riders, boats).
// The wave the player sees is drawn by the sea shader from A2.wave.front, the same number a2WaveTick tests, so picture and splash agree.
a2FnBeach=function(){};
const KIB={root:null,K:[],mats:[],mv:[],lines:null,sea:null,night:-1,cam:new THREE.Vector3(1e9,0,1e9),dir:new THREE.Vector3(),f:0,t0:0,az:[-.86,.51],el:36,keep:null,
 U:{uKT:{value:0},uKF:{value:0},uKW:{value:-1.2},uKN:{value:0},uKM:{value:new THREE.Vector3(0,1,0)}}};
const KIB_LOD={palm:[17,42,100],lounger:[16,40],parasol:[18,45],bush:[13,40],bushf:[13,40],grass:[14],pot:[14]};
const KIB_CULL={palm:420,bush:150,bushf:150,grass:60,pot:80,lounger:150,parasol:170};
const KIB_NEAR={parasol:2.1,palm:.9};// not drawn this close to the camera: nothing here is solid, so the camera can stand inside them
const KIB_GLOW={kiB_glow:[.15,2.6],kiB_letters:[.10,1.5],kiB_tower:[0,1.15]};
const KIB_GLSL=`
uniform float uKT,uKF,uKW,uKN;uniform vec3 uKM;varying vec3 vKp;
float kiH(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float kiN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(kiH(i),kiH(i+vec2(1,0)),f.x),mix(kiH(i+vec2(0,1)),kiH(i+vec2(1,1)),f.x),f.y);}
float kiBay(float x){float a=max(abs(x)-34.,0.);return (x>0.?.0011:.0007)*a*a;}
float kiFront(vec2 p){return uKF*mix(.6,1.,1.-smoothstep(30.,44.,abs(p.x)))+(kiN(vec2(p.x*.22,uKT*.10))-.5)*.5+(kiN(vec2(p.x*1.3,uKT*.2))-.5)*.16;}
vec3 kiLamp(vec3 p){float z=p.z+13.4-.8*kiBay(p.x);float a=exp(-z*z/30.)*(1.-smoothstep(80.,110.,abs(p.x)))*(.72+.28*cos(p.x*.8378));// under the bulbs
 float b=exp(-pow(p.x-52.,2.)/14.)*smoothstep(8.,14.,p.z)*(1.-smoothstep(62.,68.,p.z));// along the pier
 return vec3(1.,.50,.19)*uKN*(a*.95+b*.5)*exp(-max(p.y-3.4,0.)*.5);}`;
function kibShader(mt,key,frag,vert){const U=KIB.U;mt.onBeforeCompile=sh=>{Object.assign(sh.uniforms,U);
  sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vKp;uniform float uKT;').replace('#include <begin_vertex>',`#include <begin_vertex>
${vert||''}
{vec4 kw=vec4(transformed,1.);
#ifdef USE_INSTANCING
kw=instanceMatrix*kw;
#endif
vKp=(modelMatrix*kw).xyz;}`);frag(sh)};mt.customProgramCacheKey=()=>'kib_'+key;mt.needsUpdate=true}
const KIB_WARM=sh=>{sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>'+KIB_GLSL).replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*kiLamp(vKp);')};
function kibSand(mt){kibShader(mt,'sand',sh=>{KIB_WARM(sh);sh.fragmentShader=sh.fragmentShader.replace('#include <map_fragment>',`#ifdef USE_MAP
vec2 kq=vKp.xz;float kd=kq.y-12.-kiBay(kq.x);
{vec3 a=texture2D(map,kq*vec2(.25,-.25)).rgb,b=texture2D(map,vec2(kq.x*.8+kq.y*.6,kq.x*.6-kq.y*.8)*.083+.37).rgb;
 float n=kiN(kq/19.)*.55+kiN(kq/6.3+7.)*.3+kiN(kq/1.7)*.15;vec3 c=mix(a,b,.30+.35*smoothstep(.35,.75,kiN(kq/8.+3.)));c*=.86+.28*n;c=mix(c,c*vec3(1.05,.95,.83),smoothstep(.45,.8,kiN(kq/27.+11.)));
 // trodden sand: soft dimples where people walk, between the loungers and the water
 float tr=(1.-smoothstep(-3.5,-1.5,kd))*(1.-smoothstep(16.,21.,-kd));vec2 g=kq*1.55,gi=floor(g),gf=fract(g)-.5;vec2 jo=vec2(kiH(gi),kiH(gi+17.))-.5;float r=length((gf-jo*.5)*vec2(1.,1.45+.5*jo.x));
 float dm=smoothstep(.34,.12,r)*step(.42,kiH(gi+5.)),rm=smoothstep(.10,0.,abs(r-.36))*step(.42,kiH(gi+5.));c*=1.-.17*dm*tr*(1.-smoothstep(18.,40.,vFogDepth))+.10*rm*tr*(1.-smoothstep(18.,40.,vFogDepth))*step(0.,gf.y-jo.y*.5);
 diffuseColor.rgb*=c;}
float kwl=min(uKW,-1.1)+(kiN(kq*.45)-.5)*1.1;float kwet=smoothstep(kwl-1.1,kwl+.5,kd);diffuseColor.rgb*=mix(vec3(1.),vec3(.60,.545,.50),kwet);
#endif`).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.46,kwet*(1.-.5*uKN));')})}
function kibWarm(mt,key,vert){kibShader(mt,key||'warm',KIB_WARM,vert)}
// cloth and tails: uv.x = how much a vertex moves, uv.y = where along the wave it is
const KIB_SWAY='{float k=uv.x;if(k>.001){transformed.x+=sin(uKT*3.1+uv.y*7.)*k*.42;transformed.y+=sin(uKT*2.3+uv.y*5.+1.)*k*.30;transformed.z+=cos(uKT*2.7+uv.y*6.)*k*.30;}}';
const KIB_PALMSWAY=`{vec2 o=vec2(0.);
#ifdef USE_INSTANCING
o=instanceMatrix[3].xz;
#endif
float h=max(transformed.y-5.,0.)*.33;float r=length(transformed.xz-vec2(.45,0.));float a=uKT*1.1+o.x*.7+o.y*.4;transformed.x+=sin(a)*.05*h+sin(a*2.3+r*2.)*.05*r*step(5.5,transformed.y);transformed.y+=sin(a*1.9+r*1.6+transformed.x)*.05*r*step(5.5,transformed.y);}`;
function kibSea(mt){mt.transparent=true;mt.depthWrite=false;kibShader(mt,'sea',sh=>{sh.uniforms.uKNs=SKYU.uNoise;
 sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>'+KIB_GLSL+'\nuniform sampler2D uKNs;').replace('#include <map_fragment>',`
vec2 p=vKp.xz;float d=p.y-12.-kiBay(p.x),fr=kiFront(p),e=d-fr;if(e<-.02)discard;float dp=max(d,0.),D=length(cameraPosition-vKp);
float near=1.-smoothstep(25.,120.,D);
vec2 q=p*.055;vec2 n1=texture2D(uKNs,q+uKT*vec2(.006,-.011)).rg,n2=texture2D(uKNs,q*2.7+uKT*vec2(-.013,-.008)).gb;vec2 nn=(n1+n2-1.);
float n3=kiN(p*vec2(.35,1.1)+vec2(uKT*.35,uKT*.9));nn+=(vec2(n3,kiN(p*vec2(.4,1.2)+31.-uKT*.6))-.5)*.35*near;
vec3 N=normalize(vec3(nn.x*.34,1.,nn.y*.42)),V=normalize(cameraPosition-vKp),R=reflect(-V,N);R.y=abs(R.y)+.02;R=normalize(R);
float bn=kiN(p*.021+uKT*.01);
vec3 c=mix(vec3(.30,.70,.60),vec3(.055,.50,.52),smoothstep(.5,13.,dp));c=mix(c,vec3(.012,.25,.42),smoothstep(12.,60.,dp+bn*16.-8.));c=mix(c,vec3(.006,.115,.29),smoothstep(60.,260.,dp+bn*70.-35.));
c*=.92+.22*(n1.x-.5)*2.;
// light net on the shallow bottom
float ca=1.-abs(kiN(p*.9+vec2(uKT*.30,uKT*.22))-kiN(p*.9+vec2(5.-uKT*.27,9.+uKT*.18)))*3.2;ca=pow(clamp(ca,0.,1.),5.);c+=vec3(.20,.26,.20)*ca*(1.-smoothstep(3.,20.,dp))*near*.75;
// breakers rolling in: a clear green face, a foam crest, lace behind it
float wv=(d+uKT*1.25)/8.5+(kiN(vec2(p.x*.035,uKT*.03))-.5)*1.5,f=fract(wv),id=floor(wv);float zn=smoothstep(1.2,4.5,d)*(1.-smoothstep(19.,30.,d));float bk=smoothstep(.30,.62,kiN(vec2(p.x*.045+id*7.3,id*3.1)));
float lace=1.-abs(kiN(p*1.5+vec2(0.,uKT*.5))-.5)*2.,lac2=1.-abs(kiN(p*3.9+4.)-.5)*2.;float lc=clamp(smoothstep(.62,.92,lace)*.85+smoothstep(.66,.95,lac2)*.7,0.,1.);
c=mix(c,vec3(.10,.62,.56),smoothstep(.80,.97,f)*zn*.75);c*=1.-.18*smoothstep(.55,.80,f)*(1.-smoothstep(.80,.95,f))*zn;
float cr=smoothstep(0.,.03,f)*(1.-smoothstep(.05,.13,f+.05*lac2)),tl=smoothstep(.04,.10,f)*(1.-smoothstep(.16,.50,f))*lc;float fo=zn*bk*clamp(cr+tl*.8,0.,1.);
// the edge that runs up the sand
float ed=(1.-smoothstep(.10,.26,e+.12*lac2))+(1.-smoothstep(.3,2.6,e))*lc*.75;fo=clamp(fo+ed,0.,1.);
float whit=smoothstep(.78,.90,kiN(p*vec2(.045,.16)+vec2(0.,uKT*.12)))*smoothstep(35.,70.,dp)*(1.-smoothstep(250.,700.,dp))*smoothstep(.45,.8,lace);fo=max(fo,whit*.55);
vec3 night=c*vec3(.030,.050,.085);c=mix(c*1.02,night,uKN);
float F=.02+.98*pow(1.-max(dot(vec3(N.x*.5,1.,N.z*.5)/length(vec3(N.x*.5,1.,N.z*.5)),V),0.),5.);
#ifdef USE_FOG
c=mix(c,skyCol(R,.0)*mix(.92,1.25,uKN),clamp(F,0.,mix(.52,.75,uKN))*smoothstep(0.,5.,e));
float g=max(dot(R,mix(uSunDir,uKM,uKN)),0.);float tw=smoothstep(.55,.85,kiN(p*2.2+uKT*1.7));
c+=mix(vec3(1.,.86,.62)*min(pow(g,260.)*2.2*(.25+tw)+pow(g,40.)*.10,1.1),vec3(.62,.74,1.)*min(pow(g,46.)*.30*(.45+.55*tw)+pow(g,10.)*.035,.34),uKN);
#endif
c+=vec3(1.,.50,.19)*uKN*exp(-pow((p.x-52.)/(3.5+2.*n3),2.))*(1.-smoothstep(60.,75.,p.y))*.16*(.6+.8*n3);
c=mix(c,mix(vec3(.93,.965,.95),vec3(.15,.20,.29)+kiLamp(vKp)*.3,uKN),fo*.93);
float a=smoothstep(0.,.10,e)*mix(.42,.97,smoothstep(.0,9.,dp));a=max(a,fo*.95);
diffuseColor=vec4(c,a);`)})}
function kibHide(c){return !c.isLight}
function kibParts(o){const L=[];o.traverse(c=>{if(c.isMesh)L.push(c)});return L}
function kibPut(m){KIB.root=m;KIB.K=[];KIB.mats=[];KIB.mv=[];KIB.sea=null;const seen=new Set(),P={};let ins={};
 m.traverse(o=>{if(o.userData&&o.userData.inst)ins=JSON.parse(o.userData.inst)});
 const add=mt=>{if(!seen.has(mt)){seen.add(mt);KIB.mats.push(mt)}};
 for(const o of m.children.slice()){const p=/^P_([a-z]+)_(\d)$/.exec(o.name);for(const c of kibParts(o))add(c.material);
  if(p){(P[p[1]]=P[p[1]]||[])[+p[2]]=kibParts(o);m.remove(o);continue}
  for(const c of kibParts(o)){if(/^kiB_(sand|sea|far)/.test(o.name))c.castShadow=false;if(o.name==='kiB_sea'){c.receiveShadow=false;c.renderOrder=2;KIB.sea=c}}
  if(/^K_/.test(o.name)){m.remove(o);KIB.mv.push(o)}}
 for(const mt of KIB.mats){const n=mt.name;mt.envMapIntensity=.55;if(mt.userData.kib)continue;mt.userData.kib=1;
  if(n==='kiB_sand'){mt.color.multiplyScalar(.80);kibSand(mt)}
  else if(n==='kiB_sea')continue;
  else if(n==='kiB_kite'||n==='kiB_cloth'){mt.side=THREE.DoubleSide;mt.color.multiplyScalar(.9);kibShader(mt,n,sh=>{KIB_WARM(sh);if(n==='kiB_kite')sh.fragmentShader=sh.fragmentShader.replace('kiLamp(vKp);','(kiLamp(vKp)+vec3(.85)*uKN);')},KIB_SWAY)}
  else if(n==='kiB_inside'){mt.color.multiplyScalar(.85);kibShader(mt,'inside',sh=>{KIB_WARM(sh);sh.fragmentShader=sh.fragmentShader.replace('kiLamp(vKp);','(kiLamp(vKp)+vec3(1.,.68,.40)*uKN*1.1);')})}
  else if(n==='kiB_glass'){mt.depthWrite=false;mt.roughness=.15;mt.envMapIntensity=1}
  else if(n==='kiB_palm'){mt.color.multiplyScalar(.92);kibWarm(mt,'palm',KIB_PALMSWAY)}
  else if(n==='kiB_tower'){mt.color.multiplyScalar(.62);mt.emissive.setRGB(1,.92,.8)}
  else if(n!=='kiB_glow'&&n!=='kiB_letters'){mt.color.multiplyScalar(n==='kiB_paint'?.80:.78);kibWarm(mt)}}
 if(KIB.sea){const s=new THREE.MeshBasicMaterial({name:'kiB_sea'});KIB.sea.material=s;kibSea(s)}
 const q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0);
 for(const k in ins){const pr=P[k],S=ins[k];if(!pr)continue;const K={k,d:KIB_LOD[k]||[],cull:KIB_CULL[k]||1e9,near:KIB_NEAR[k]||0,r:k==='palm'?5:2,S,
   M:S.map(s=>new THREE.Matrix4().compose(new THREE.Vector3(s[0],s[1],s[2]),q.setFromAxisAngle(Y,s[3]),new THREE.Vector3(s[4],s[4],s[4])))};
  K.L=pr.map((ps,l)=>ps.map(c=>{c.updateWorldMatrix(true,false);const g=c.geometry.clone();g.applyMatrix4(c.matrixWorld);const im=new THREE.InstancedMesh(g,c.material,S.length);
   im.count=0;im.frustumCulled=false;im.receiveShadow=true;im.castShadow=l<(k==='palm'?3:2)&&!/grass/.test(k);im.userData.keepGeo=im.userData.phSkip=true;/* culled here, not by phone_v20.js */im.name='kiB_'+k+'_'+l;m.add(im);return im}));
  KIB.K.push(K)}
 try{kibMoveInit(m)}catch(e){dbgNote('kites B',e)}
 KIB.cam.set(1e9,0,1e9);KIB.night=-1;SKY.envKey='';kibTick(0);try{skyApply()}catch(e){}}
function kibMoveInit(){}function kibMove(){}
const _kiV=new THREE.Vector3();
function kibLod(){const c=camera.position;camera.getWorldDirection(_kiV);const hq=high?1.6:1;
 if(c.distanceToSquared(KIB.cam)<.6&&_kiV.dot(KIB.dir)>.9985&&KIB.hq===hq&&KIB.fa===camera.fov*camera.aspect)return;KIB.cam.copy(c);KIB.dir.copy(_kiV);KIB.hq=hq;KIB.fa=camera.fov*camera.aspect;
 const hv=camera.fov*Math.PI/360,half=Math.atan(Math.tan(hv)*Math.hypot(1,camera.aspect))+.16,fl=Math.hypot(_kiV.x,_kiV.z),cone=fl>.35&&half<1.35,cs=Math.cos(Math.min(1.5,half/Math.max(fl,.6))),ux=_kiV.x/(fl||1),uz=_kiV.z/(fl||1),up=Math.max(0,c.y-10);
 for(const K of KIB.K){const n=K.L.map(()=>0);
  for(let i=0;i<K.S.length;i++){const s=K.S[i],x=s[0]-c.x,z=s[2]-c.z,h=Math.hypot(x,z),d=Math.hypot(h,up);if(d>K.cull*hq)continue;if(K.near&&h<K.near*s[4]&&c.y<9)continue;
   if(cone&&h>14+K.r&&x*ux+z*uz<cs*h-K.r-3)continue;
   let l=0;while(l<K.d.length&&d>=K.d[l]*hq)l++;l=Math.min(l,K.L.length-1);for(const im of K.L[l])im.setMatrixAt(n[l],K.M[i]);n[l]++}
  K.L.forEach((L,l)=>{for(const im of L){im.count=n[l];im.visible=n[l]>0;im.instanceMatrix.clearUpdateRanges();im.instanceMatrix.addUpdateRange(0,n[l]*16);im.instanceMatrix.needsUpdate=true}})}}
function kibTick(){if(!KIB.root||FNP.root!==KIB.root)return;const t=performance.now()/1000,dt=Math.min(.1,Math.max(0,t-KIB.t0));KIB.t0=t;const U=KIB.U;U.uKT.value=t%3600;
 const f=A2.wave?Math.min(0,A2.wave.front-12):0;U.uKF.value=f;// the sand stays wet where the last wave reached, and dries from the top in about 4 s
 U.uKW.value=f<U.uKW.value?f:Math.min(-1.1,U.uKW.value+dt*1.1);U.uKM.value.copy(SKY.moon);
 if(!((++KIB.f)%30))for(const c of cityGroup.children)if(c.visible&&c!==KIB.root&&kibHide(c)&&!(MS.objs&&MS.objs.includes(c))&&!people.includes(c)){c.visible=false;FNP.hidden.push(c)}// umbrellas of the old kit arrive late
 kibMove(dt,t);const n=night?1:0;if(n===KIB.night)return;KIB.night=n;U.uKN.value=n;for(const mt of KIB.mats){const g=KIB_GLOW[mt.name];if(g)mt.emissiveIntensity=g[n]}}
function kibUndo(){try{if(KIB.root)KIB.root.traverse(o=>{if(o.isInstancedMesh&&/^kiB_/.test(o.name)){o.geometry.dispose();o.dispose()}});if(KIB.lines)KIB.lines.geometry.dispose();if(KIB.sea)KIB.sea.material.dispose()}catch(e){dbgNote('kite B',e)}
 KIB.root=KIB.lines=KIB.sea=null;KIB.K=[];KIB.mats=[];KIB.mv=[];SKY.envKey='';setTimeout(()=>{try{skyApply()}catch(e){}},0)}
fnPlace('kite_beach_in',{url:'models/kite_B.glb',hide:kibHide,put:kibPut,undo:kibUndo});
// this beach's own sky while it is in: sun over the sea to the front right, 36 degrees up, a clean blue sky, light blue haze
const KIB_SKY={az:KIB.az,el:KIB.el,zen:[.055,.27,.80],hor:[.56,.76,.92],glow:[1.12,.98,.78],sun:[1.,.85,.64],sunI:3.2,cov:.46,exp:.62,hemi:[0xdfeaff,0xd9b98c,.72]};
{const _sa=skyApply;skyApply=function(){if(!(KIB.root&&FNP.root===KIB.root&&LOC==='kite_beach_in'))return _sa.apply(this,arguments);
  const p=SKYPRE[skyRegion()],k0={};for(const k in KIB_SKY){k0[k]=p[k];p[k]=KIB_SKY[k]}try{return _sa.apply(this,arguments)}finally{Object.assign(p,k0);scene.fog.density*=.9;KIB.cam.set(1e9,0,1e9)}}}
{const _lt=lookTick;lookTick=function(){_lt();if(KIB.root)try{kibTick()}catch(e){dbgNote('kite B',e)}}}
{const _r=composer.render;composer.render=function(){if(KIB.root&&FNP.root===KIB.root)try{kibLod()}catch(e){dbgNote('kite B',e)}return _r.apply(composer,arguments)}}
