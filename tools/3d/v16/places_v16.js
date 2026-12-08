// ---------- v16 places: Dean river & roofs, Amman terraces, Oadby back gardens, Frankfurt nave & Steg lamps, Ross Fountain, Castle Rock crags, Westminster balustrade ----------
const PV16={rf:null,fr:0,night:0,U:{uNight:{value:0},uT:{value:0}}};
function pvRnd(seed){let s=seed>>>0||1;return()=>(s=(s*16807)%2147483647)/2147483647}
function pvMerge(parts){let n=0;for(const g of parts)n+=g.attributes.position.count;const P=new Float32Array(n*3),N=new Float32Array(n*3),C=new Float32Array(n*3);let o=0;
 for(const g of parts){P.set(g.attributes.position.array,o*3);N.set(g.attributes.normal.array,o*3);C.set(g.attributes.color.array,o*3);o+=g.attributes.position.count;g.dispose()}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));g.setAttribute('color',new THREE.BufferAttribute(C,3));return g}
// one part of a vertex-coloured merged mesh; col is [r,g,b] in linear-ish 0..1 (multiplied by the material white)
function pvPart(parts,g,col,m4){g=g.index?g.toNonIndexed():g;if(m4)g.applyMatrix4(m4);if(!g.attributes.normal)g.computeVertexNormals();const n=g.attributes.position.count,c=new Float32Array(n*3);
 const C=new THREE.Color(col).convertSRGBToLinear();for(let i=0;i<n;i++){c[i*3]=C.r;c[i*3+1]=C.g;c[i*3+2]=C.b}g.setAttribute('color',new THREE.BufferAttribute(c,3));if(g.attributes.uv)g.deleteAttribute('uv');parts.push(g)}
const pvM=(x,y,z,ry=0,sx=1,sy=1,sz=1,rx=0,rz=0)=>new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz,'YXZ')),new THREE.Vector3(sx,sy,sz));
function pvObbAt(r,ang){const c=Math.cos(ang),s=Math.sin(ang);let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(const [x,z] of r){const u=x*c+z*s,v=-x*s+z*c;x0=Math.min(x0,u);x1=Math.max(x1,u);z0=Math.min(z0,v);z1=Math.max(z1,v)}return{ang,c,s,x0,x1,z0,z1,W:x1-x0,D:z1-z0}}
function pvArea(r){let a=0;for(let i=0;i<r.length;i++){const p=r[i],q=r[(i+1)%r.length];a+=p[0]*q[1]-q[0]*p[1]}return Math.abs(a/2)}
// stone that matches the facade variants (for gable ends and church walls)
function pvAshlar(color,opts={}){const m=new THREE.MeshStandardMaterial({color,roughness:.88,vertexColors:!!opts.vc,side:opts.side||THREE.FrontSide});
 m.onBeforeCompile=sh=>{sh.vertexShader='varying vec3 pW;varying vec3 pN;\n'+sh.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n#ifdef USE_INSTANCING\npW=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;pN=normalize(mat3(modelMatrix*instanceMatrix)*objectNormal);\n#else\npW=(modelMatrix*vec4(transformed,1.)).xyz;pN=normalize(mat3(modelMatrix)*objectNormal);\n#endif');
  sh.fragmentShader='varying vec3 pW;varying vec3 pN;\nfloat pvh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}\n'+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
{vec3 n=normalize(pN);vec2 tg=normalize(vec2(-n.z,n.x)+1e-4);float u=dot(pW.xz,tg);float row=floor(pW.y/.42);float uu=u/.9+mod(row,2.)*.5;
 float j=max(step(.93,fract(pW.y/.42)),step(.96,fract(uu)));float aa=clamp(1.-max(fwidth(pW.y/.42),fwidth(uu))*1.4,0.,1.);float hs=pvh(vec2(floor(uu),row));
 float side=1.-step(.6,abs(n.y));diffuseColor.rgb*=mix(1.,(.86+.24*hs)*mix(1.,.62,j),side*aa);diffuseColor.rgb*=mix(1.,.8,side*smoothstep(3.,0.,pW.y-${(opts.y0||0).toFixed(2)}));}`)};
 m.customProgramCacheKey=()=>'pvAsh'+(opts.vc?1:0);return m}

// ===== roofs: a gabled roof for an oblong building, or a hipped roof following any footprint (distance field) =====
function pvGable(b,o,y,pitch,out){// o: frame with u along the long axis
 const hw=o.D/2,H=hw*Math.tan(pitch),cu=(o.x0+o.x1)/2,cv=(o.z0+o.z1)/2,c=o.c,s=o.s;const P=(u,v,h)=>[(u)*c-(v)*s,y+h,(u)*s+(v)*c];
 const ov=.35,ue0=o.x0-.15,ue1=o.x1+.15,drop=ov*Math.tan(pitch);
 const A0=P(ue0,o.z0-ov,-drop),A1=P(ue1,o.z0-ov,-drop),B0=P(ue0,o.z1+ov,-drop),B1=P(ue1,o.z1+ov,-drop),R0=P(ue0,cv,H),R1=P(ue1,cv,H);
 const t=(p,q,r)=>out.roof.push(...p,...q,...r);t(A0,A1,R1);t(A0,R1,R0);t(B1,B0,R0);t(B1,R0,R1);
 // gable ends in stone
 for(const [u,sg] of[[o.x0,-1],[o.x1,1]]){const g0=P(u,o.z0,0),g1=P(u,o.z1,0),gr=P(u,cv,H-.05);if(sg<0)out.gab.push(...g0,...gr,...g1);else out.gab.push(...g1,...gr,...g0);for(let k=0;k<3;k++)out.gc.push(...out.col)}
 return{H,cv,cu}}
function pvDfRoof(ring,y,k,dmax,st,out,eave=.3){// hipped roof: height grows with the distance from the eaves
 let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(const [x,z] of ring){x0=Math.min(x0,x);x1=Math.max(x1,x);z0=Math.min(z0,z);z1=Math.max(z1,z)}
 const nx=Math.ceil((x1-x0)/st)+1,nz=Math.ceil((z1-z0)/st)+1,H=new Float32Array(nx*nz),IN=new Uint8Array(nx*nz);
 for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const x=x0+i*st,z=z0+j*st,ins=inRing(x,z,ring);IN[j*nx+i]=ins?1:0;const d=ins?ringDist(x,z,ring):0;H[j*nx+i]=y+Math.min(d,dmax)*k}
 const V=(i,j)=>[x0+i*st,H[j*nx+i],z0+j*st];
 for(let j=0;j<nz-1;j++)for(let i=0;i<nx-1;i++){const a=j*nx+i,b=a+1,c=a+nx,d=c+1;if(!(IN[a]&&IN[b]&&IN[c]&&IN[d]))continue;
  const pa=V(i,j),pb=V(i+1,j),pc=V(i,j+1),pd=V(i+1,j+1);// split along the diagonal that follows the ridge
  if(Math.abs(H[a]-H[d])<Math.abs(H[b]-H[c])){out.roof.push(...pa,...pc,...pd,...pa,...pd,...pb)}else{out.roof.push(...pa,...pc,...pb,...pb,...pc,...pd)}}
 // eave skirt: a strip from the wall line up the slope, so the roof edge is a clean line
 let A2=0;for(let i=0;i<ring.length;i++){const p=ring[i],q=ring[(i+1)%ring.length];A2+=p[0]*q[1]-q[0]*p[1]}const sg=A2>0?1:-1;
 for(let i=0;i<ring.length;i++){const a=ring[i],q=ring[(i+1)%ring.length],dx=q[0]-a[0],dz=q[1]-a[1],L=Math.hypot(dx,dz);if(L<.2)continue;const ix=-dz/L*sg,iz=dx/L*sg,w=Math.min(st*1.6,dmax);// inward normal
  const o0=[a[0]-ix*eave,y-eave*k,a[1]-iz*eave],o1=[q[0]-ix*eave,y-eave*k,q[1]-iz*eave],i0=[a[0]+ix*w+dx/L*w*.0,y+w*k,a[1]+iz*w],i1=[q[0]+ix*w,y+w*k,q[1]+iz*w];
  out.roof.push(...o0,...i0,...o1,...o1,...i0,...i1)}}
function pvRoofMesh(pos,color,red){if(!pos.length)return null;const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.computeVertexNormals();
 const m=new THREE.MeshStandardMaterial({color,roughness:red?.85:.7,metalness:red?0:.1,side:THREE.DoubleSide});const mm=new THREE.Mesh(g,typeof slateify==='function'?slateify(m):m);mm.castShadow=mm.receiveShadow=true;mm.userData.ukRoof=1;cityGroup.add(mm);return mm}

// ===== Dean Village =====
const PV_DEAN_STONE={15:'#8f4f3e',16:'#b39a74',d:'#6f685e'};
function deanRoofs(city){const D=DNC;const red={roof:[]},slate={roof:[]},gab={gab:[],gc:[]},chim=[],dorm=[],steps={15:[],16:[],d:[]};
 const areas=city.buildings.map(b=>pvArea(b.p[0]));
 city.buildings.forEach((b,bi)=>{const r=b.p[0];if(r.length<3)return;const y=b.h+(b.y0||0)+.01;
  // a building that sits inside a bigger, taller one gets no roof of its own
  const c=centroid(r);for(let k=0;k<city.buildings.length;k++){const o=city.buildings[k];if(o===b||areas[k]<=areas[bi]||o.h+(o.y0||0)<y-.5)continue;const q=o.p[0];if(inRing(c[0],c[1],q))return}
  const isRed=D.red.has(b),tgt=isRed?red:slate,key=b.v===15?15:b.v===16?16:'d';const sc=new THREE.Color(PV_DEAN_STONE[key]).convertSRGBToLinear();gab.col=[sc.r,sc.g,sc.b];
  const o0=deanOBB(r);let o=pvObbAt(r,o0.D>o0.W?o0.ang+Math.PI/2:o0.ang);const fill=pvArea(r)/((o.W*o.D)||1);
  if(fill<.72||o.D>22||o.W<4){pvDfRoof(r,y,Math.tan(.78),Math.min(9,o.D*.5),1,{roof:tgt.roof});return}
  const pitch=isRed?.86:.8,{H,cv}=pvGable(b,o,y,pitch,{roof:tgt.roof,gab:gab.gab,gc:gab.gc,col:gab.col});
  const hv=((bi*2654435761)>>>0)%1000/1000,yaw=Math.atan2(-o.c,-o.s);
  for(const [u,sg] of[[o.x0,1],[o.x1,-1]]){const wx=u*o.c-cv*o.s,wz=u*o.s+cv*o.c,ox=wx-o.c*sg*1.2,oz=wz-o.s*sg*1.2;const free=!inBuilding(wx-o.c*sg*1.4,wz-o.s*sg*1.4);
   const step=(hv<.6||isRed)&&o.D>=5&&o.D<=14&&b.h<20;
   if(step&&(free||hv<.3)){const px=wx+o.c*sg*.18,pz=wz+o.s*sg*.18;steps[key].push(new THREE.Matrix4().compose(new THREE.Vector3(px,y-.01,pz),new THREE.Quaternion().setFromAxisAngle(UP,yaw),new THREE.Vector3((o.D+.4)/8.12,(H+.45)/6.45,1)))}
   else{const px=wx+o.c*sg*.55,pz=wz+o.s*sg*.55;chim.push(new THREE.Matrix4().compose(new THREE.Vector3(px,y+H-.3,pz),new THREE.Quaternion().setFromAxisAngle(UP,yaw),new THREE.Vector3(1,1,1)))}}
  // small slate dormers on the long slopes of the bigger houses
  if(!D.ring.has(b)&&o.W>9&&o.D>7&&hv>.45){const nd=Math.min(4,Math.floor((o.W-3)/3.4)),inw=o.D/2-1.1;for(const side of[-1,1]){if(side>0&&hv<.7)continue;for(let i=0;i<nd;i++){const u=o.x0+1.7+(i+.5)*(o.W-3.4)/nd,v=cv+side*inw;
   const px=u*o.c-v*o.s,pz=u*o.s+v*o.c;dorm.push(new THREE.Matrix4().compose(new THREE.Vector3(px,y+H*(1.1/(o.D/2))-.25,pz),new THREE.Quaternion().setFromAxisAngle(UP,-o.ang+(side>0?0:Math.PI)),new THREE.Vector3(1,1,1)))}}}});
 pvRoofMesh(slate.roof,0x4a5258,false);pvRoofMesh(red.roof,0x8a4632,true);
 if(gab.gab.length){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(gab.gab,3));g.setAttribute('color',new THREE.Float32BufferAttribute(gab.gc,3));g.computeVertexNormals();const m=new THREE.Mesh(g,pvAshlar(0xffffff,{vc:true,side:THREE.DoubleSide}));m.castShadow=m.receiveShadow=true;m.userData.ukRoof=1;cityGroup.add(m)}
 if(chim.length&&typeof chimGeo==='function'){const im=instances(chimGeo(),new THREE.MeshStandardMaterial({color:0x8a7a68,roughness:.85,vertexColors:true}),chim);im.userData.ukRoof=1}
 if(dorm.length&&typeof dormerGeo==='function'){const im=instances(dormerGeo(),new THREE.MeshStandardMaterial({vertexColors:true,roughness:.5,metalness:.05}),dorm);im.userData.ukRoof=1}
 // crow-stepped gables, tinted to each building's stone
 const base=deanObj('dn_crowstep');if(base)for(const k of[15,16,'d']){if(!steps[k].length)continue;const cl=base.clone(true);const col=new THREE.Color(PV_DEAN_STONE[k]);
  cl.traverse(o=>{if(o.isMesh){o.material=o.material.clone();if(/DN_Red/.test(o.material.name))o.material.color.copy(col).multiplyScalar(/Red2/.test(o.material.name)?.85:1)}});instanceGLTF(cl,steps[k])}}
// the Water of Leith: dark peaty water, quiet ripples, a weir with white water, and reflections of the houses
function deanRiver(city){const D=DNC;if(!D)return;
 // the weir: across the river a little upstream of the bridge, where the shoreline pairs up
 if(D.br){const sh=shoreline(city,D.br.x,D.br.z,120);let best=null;for(const p of sh){const d=Math.hypot(p.x-D.br.x,p.z-D.br.z);if(d<35||d>90)continue;
   // find the opposite bank along the inward normal
   let w=0;for(let t=1;t<40;t+=.5){if(onLand(p.x+p.nx*t,p.z+p.nz*t)){w=t;break}}if(w<4||w>26)continue;const sc=Math.abs(d-55);if(!best||sc<best.sc)best={sc,p,w}}
  if(best){const {p,w}=best,yaw=Math.atan2(-p.nz,p.nx),cx=p.x+p.nx*w/2,cz=p.z+p.nz*w/2;D.weir={x:cx,z:cz,w,yaw};
   const parts=[];const L=w+1.2;// stepped stone sill plus a sheet of falling white water
   pvPart(parts,new THREE.BoxGeometry(L,.4,1.4),'#5f5950',pvM(0,-.82,0));pvPart(parts,new THREE.BoxGeometry(L,.12,.3),'#6f685d',pvM(0,-.62,-.55));
   const g=pvMerge(parts),m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.9}));m.position.set(cx,0,cz);m.rotation.y=yaw;m.receiveShadow=true;cityGroup.add(m);
   const fm=new THREE.MeshStandardMaterial({color:0xdfe8ea,roughness:.6,transparent:true,opacity:.8,depthWrite:false,emissive:0x8fa0a8,emissiveIntensity:.08});
   fm.onBeforeCompile=sh=>{sh.uniforms.uT=PV16.U.uT;sh.uniforms.uNoise={value:noiseTex};sh.vertexShader='varying vec2 vU;\n'+sh.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\nvU=uv;');
    sh.fragmentShader='uniform float uT;uniform sampler2D uNoise;varying vec2 vU;\n'+sh.fragmentShader.replace('#include <alphamap_fragment>','#include <alphamap_fragment>\n{float n=texture2D(uNoise,vec2(vU.x*3.,vU.y*.6+uT*.55)).r;float n2=texture2D(uNoise,vec2(vU.x*9.+.3,vU.y*1.5-uT*1.2)).g;diffuseColor.a*=smoothstep(.45,.85,n*.65+n2*.55)*(.25+.75*vU.y);}')};
   const fall=new THREE.Mesh(new THREE.PlaneGeometry(L,.5,1,1),fm);fall.position.set(cx,-.68,cz);fall.rotation.order='YXZ';fall.rotation.y=yaw;fall.rotation.x=-1.1;fall.translateZ(.35);fall.renderOrder=3;cityGroup.add(fall);
   const foam=new THREE.Mesh(new THREE.PlaneGeometry(L,3.2).rotateX(-Math.PI/2),fm.clone());foam.material.onBeforeCompile=fm.onBeforeCompile;foam.material.opacity=.55;foam.position.set(cx,-.72,cz);foam.rotation.y=yaw;foam.translateZ(2.6);foam.renderOrder=3;cityGroup.add(foam)}}}
// ===== planar reflection for still water (Dean's river, the Heriot-Watt loch) =====
function pvReflOn(){return LOC==='edinburgh_dean'||LOC==='edinburgh_uni'}
function pvReflSetup(){if(PV16.rf||!water)return;const lo=SKY&&SKY.tier==='phone';
 const rt=new THREE.WebGLRenderTarget(16,16,{type:THREE.HalfFloatType,samples:0});rt.texture.generateMipmaps=false;
 PV16.rf={rt,cam:new THREE.PerspectiveCamera(),tm:new THREE.Matrix4(),U:{uRefl:{value:rt.texture},uRM:{value:new THREE.Matrix4()},uRK:{value:0}},scale:lo?.33:.5,every:lo?3:2};
 const m=water.material,ob=m.onBeforeCompile;m.onBeforeCompile=(sh,r)=>{ob(sh,r);Object.assign(sh.uniforms,PV16.rf.U);
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D uRefl;uniform mat4 uRM;uniform float uRK;')
   .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
if(uRK>0.){vec4 rc=uRM*vec4(vWPos,1.);vec2 ruv=rc.xy/max(rc.w,1e-3)+normal.xz*.028;vec3 rf=texture2D(uRefl,clamp(ruv,.001,.999)).rgb;vec3 vv=normalize(vViewPosition);float fr=.025+.975*pow(1.-clamp(dot(normal,vv),0.,1.),5.);totalEmissiveRadiance+=min(rf,vec3(2.))*vec3(.62,.66,.6)*uRK*fr;}`)};
 m.customProgramCacheKey=()=>'water16';m.needsUpdate=true}
const _pvV=new THREE.Vector3(),_pvT=new THREE.Vector3(),_pvR=new THREE.Matrix4(),_pvL=new THREE.Vector3(),_pvP=new THREE.Plane(),_pvQ=new THREE.Vector4(),_pvC=new THREE.Vector4();
function pvReflRender(){const R=PV16.rf;if(!R)return;const on=pvReflOn();R.U.uRK.value=on?(night?.55:1.):0;if(!on)return;if((PV16.fr++)%R.every)return;
 const sz=renderer.getDrawingBufferSize(new THREE.Vector2()),w=Math.max(64,Math.round(sz.x*R.scale)),h=Math.max(64,Math.round(sz.y*R.scale));if(R.rt.width!==w||R.rt.height!==h)R.rt.setSize(w,h);
 const hY=water.position.y,N=new THREE.Vector3(0,1,0),rp=new THREE.Vector3(0,hY,0);camera.updateMatrixWorld();const cp=new THREE.Vector3().setFromMatrixPosition(camera.matrixWorld);if(cp.y<hY)return;
 _pvV.subVectors(rp,cp);_pvV.reflect(N).negate();_pvV.add(rp);_pvR.extractRotation(camera.matrixWorld);_pvL.set(0,0,-1).applyMatrix4(_pvR).add(cp);_pvT.subVectors(rp,_pvL);_pvT.reflect(N).negate();_pvT.add(rp);
 const vc=R.cam;vc.position.copy(_pvV);vc.up.set(0,1,0).applyMatrix4(_pvR).reflect(N);vc.lookAt(_pvT);vc.far=camera.far;vc.updateMatrixWorld();vc.projectionMatrix.copy(camera.projectionMatrix);
 R.tm.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);R.tm.multiply(vc.projectionMatrix);R.tm.multiply(vc.matrixWorldInverse);
 _pvP.setFromNormalAndCoplanarPoint(N,rp);_pvP.applyMatrix4(vc.matrixWorldInverse);_pvC.set(_pvP.normal.x,_pvP.normal.y,_pvP.normal.z,_pvP.constant);const pm=vc.projectionMatrix;
 _pvQ.x=(Math.sign(_pvC.x)+pm.elements[8])/pm.elements[0];_pvQ.y=(Math.sign(_pvC.y)+pm.elements[9])/pm.elements[5];_pvQ.z=-1;_pvQ.w=(1+pm.elements[10])/pm.elements[14];_pvC.multiplyScalar(2/_pvC.dot(_pvQ));
 pm.elements[2]=_pvC.x;pm.elements[6]=_pvC.y;pm.elements[10]=_pvC.z+1-.003;pm.elements[14]=_pvC.w;R.U.uRM.value.copy(R.tm);
 const vis=water.visible,su=renderer.shadowMap.autoUpdate,cur=renderer.getRenderTarget(),xr=renderer.xr.enabled;water.visible=false;renderer.shadowMap.autoUpdate=false;renderer.xr.enabled=false;
 renderer.setRenderTarget(R.rt);renderer.clear();renderer.render(scene,vc);renderer.setRenderTarget(cur);water.visible=vis;renderer.shadowMap.autoUpdate=su;renderer.xr.enabled=xr}
function pvWaterTone(){if(typeof WSH==='undefined'||!WSH.u)return;const c=(PLACES[LOC]||{}).crafted;
 if(c==='dean'||c==='hw'){const N=night?1:0;const deep=new THREE.Color(c==='dean'?'#0e1510':'#0f1a1e').convertSRGBToLinear(),sh=new THREE.Color(c==='dean'?'#26301f':'#24363a').convertSRGBToLinear();
  if(N){deep.multiplyScalar(.35);sh.multiplyScalar(.3)}WSH.u.uDeep.value.copy(deep);WSH.u.uShal.value.copy(sh);WSH.u.uShoreW.value=2.5;WSH.u.uFoamK.value=.18;water.material.envMapIntensity=.12;water.material.roughness=.06}
 else{water.material.envMapIntensity=.75;water.material.roughness=.1}}

// ===== Amman: terraced houses that step up the citadel slopes =====
function pvAmmanTerraces(cands,hf){const list=[],cols=[],pal=['#efe6d6','#e6dac4','#f4eee3','#dcd0b8','#ebe1cf','#e9dfca','#d8ccb4'].map(c=>new THREE.Color(c)),occ=[];let k=0;const par=[],rails=[];
 for(const [x,z,rot] of cands){k++;if(occ.some(([a,b])=>Math.hypot(a-x,b-z)<7.2))continue;occ.push([x,z]);const w=7+((k*37)%5),d=8+((k*53)%5),c=Math.cos(rot),s=Math.sin(rot);let lo=1e9,hi=-1e9;
  for(const [u,v] of[[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]]){const gh=hf(x+u*c+v*s,z-u*s+v*c);lo=Math.min(lo,gh);hi=Math.max(hi,gh)}
  const fl=1+((k*7)%3),y0=lo-1,t1=lo+Math.max(1,Math.round((hi-lo)/3.2))*3.2+3.2;// lower block: from the downhill foot up past the uphill ground
  const W=(lx,lz)=>[x+lx*c+lz*s,z-lx*s+lz*c];const col=pal[k%pal.length];
  list.push(new THREE.Matrix4().compose(new THREE.Vector3(x,(y0+t1)/2,z),new THREE.Quaternion().setFromAxisAngle(UP,rot),new THREE.Vector3(w,t1-y0,d)));cols.push(col);
  // upper block set back uphill, leaving a roof terrace on the downhill side
  const ud=d*.62,uz=(d-ud)/2,t2=t1+fl*3.2,[ux,uzz]=W(0,uz);list.push(new THREE.Matrix4().compose(new THREE.Vector3(ux,(t1+t2)/2,uzz),new THREE.Quaternion().setFromAxisAngle(UP,rot),new THREE.Vector3(w-.6,t2-t1,ud)));cols.push(col.clone().multiplyScalar(.97));
  // terrace parapet along the downhill edge, and a railing on the upper roof for some
  const [px,pz]=W(0,-d/2+.12);par.push(new THREE.Matrix4().compose(new THREE.Vector3(px,t1+.45,pz),new THREE.Quaternion().setFromAxisAngle(UP,rot),new THREE.Vector3(w,.9,.24)));
  for(const sx of[-1,1]){const [qx,qz]=W(sx*(w/2-.12),-d/2+(d-ud)/2);par.push(new THREE.Matrix4().compose(new THREE.Vector3(qx,t1+.45,qz),new THREE.Quaternion().setFromAxisAngle(UP,rot),new THREE.Vector3(.24,.9,d-ud)))}
  addSolid(rectRing({x,z,rot},-w/2,-d/2,w/2,d/2),t1);addSolid(rectRing({x:ux,z:uzz,rot},-(w-.6)/2,-ud/2,(w-.6)/2,ud/2),t2);(AMC.roofs=AMC.roofs||[]).push([ux,uzz,rot,t2]);
  if(k%3===0){const [tx,tz]=W(w*.25,-d/2+1.6);(AMC.terr=AMC.terr||[]).push([tx,tz,rot,t1])}}
 if(!list.length)return;const im=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),ammanHouseMat(),list.length);list.forEach((m,i)=>{im.setMatrixAt(i,m);im.setColorAt(i,cols[i])});im.castShadow=im.receiveShadow=true;cityGroup.add(im);
 if(par.length){const pm=new THREE.MeshStandardMaterial({color:0xe9dfcc,roughness:.8});keepGeo(instances(new THREE.BoxGeometry(1,1,1),pm,par))}}
function pvAmmanPost(){const A=AMC;if(!A||!A.terr)return;const pot=[],chair=[];const parts=[];
 // terrace life: potted plants and a pair of chairs under a vine frame
 pvPart(parts,new THREE.CylinderGeometry(.32,.24,.55,10),'#b56a3e',pvM(0,.27,0));pvPart(parts,new THREE.SphereGeometry(.55,8,6),'#5f7a3a',pvM(0,.85,0,0,1,.9,1));const potG=pvMerge(parts);
 const cp=[];pvPart(cp,new THREE.BoxGeometry(2.6,.08,2.2),'#7a5a3a',pvM(0,2.4,0));for(const [sx,sz] of[[-1.2,-1],[1.2,-1],[-1.2,1],[1.2,1]])pvPart(cp,new THREE.BoxGeometry(.1,2.4,.1),'#6a4c30',pvM(sx,1.2,sz));
 pvPart(cp,new THREE.BoxGeometry(2.8,.3,2.4),'#6d8a3e',pvM(0,2.55,0));pvPart(cp,new THREE.BoxGeometry(.5,.45,.5),'#d8d3c8',pvM(-.5,.22,.2));pvPart(cp,new THREE.BoxGeometry(.5,.45,.5),'#d8d3c8',pvM(.5,.22,.2));pvPart(cp,new THREE.CylinderGeometry(.35,.35,.06,12),'#efe9dd',pvM(0,.6,-.4));
 const pergG=pvMerge(cp);
 for(const [x,z,rot,y] of A.terr){pot.push(place(x+1,z,rot,1,y));pot.push(place(x-1.2,z+.3,rot,.8,y));chair.push(place(x,z,rot,1,y))}
 const vm=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.85});keepGeo(instances(potG,vm,pot));keepGeo(instances(pergG,vm,chair))}

// ===== Oadby: back gardens behind every house =====
function pvGardenKit(){if(PV16.kit)return PV16.kit;const K={};
 {const p=[];// garden shed: walls, door, window, felt roof
  pvPart(p,new THREE.BoxGeometry(2.4,2.0,1.9),'#ffffff',pvM(0,1.0,0));pvPart(p,new THREE.BoxGeometry(.8,1.7,.05),'#ffffff',pvM(.5,.86,.97));pvPart(p,new THREE.BoxGeometry(.6,.45,.05),'#3a4650',pvM(-.6,1.35,.97));
  const r=new THREE.BufferGeometry();const v=[-1.35,2.0,1.15, 1.35,2.0,1.15, 0,2.55,0, -1.35,2.0,-1.15, 1.35,2.0,-1.15];const ix=[0,1,2, 4,3,2, 3,0,2, 1,4,2];const pp=[];for(const i of ix)pp.push(v[i*3],v[i*3+1],v[i*3+2]);
  r.setAttribute('position',new THREE.Float32BufferAttribute(pp,3));r.computeVertexNormals();pvPart(p,r,'#2e3236');// pyramid-ish felt roof
  K.shed=pvMerge(p)}
 {const p=[];// rotary washing line with a few clothes
  pvPart(p,new THREE.CylinderGeometry(.04,.05,2.1,6),'#b9bcc0',pvM(0,1.05,0));for(let a=0;a<4;a++)pvPart(p,new THREE.BoxGeometry(2.6,.03,.03),'#c9ccd0',pvM(0,2.0,0,a*Math.PI/4,1,1,1,0,-.08));
  const cl=['#f4f1ea','#4f7fbf','#d9534f','#f2c94c','#8fbf6a','#f0a6c8','#ffffff'];for(let i=0;i<6;i++){const a=i*1.05,rr=.55+(i%3)*.32;pvPart(p,new THREE.PlaneGeometry(.42+(i%2)*.2,.55+(i%3)*.12),cl[i%cl.length],pvM(Math.cos(a)*rr,1.65,Math.sin(a)*rr,-a+Math.PI/2))}
  K.line=pvMerge(p)}
 {const p=[];// patio set: table, parasol, chairs
  pvPart(p,new THREE.CylinderGeometry(.55,.55,.04,16),'#f2efe8',pvM(0,.74,0));pvPart(p,new THREE.CylinderGeometry(.04,.04,.74,6),'#d9d6cf',pvM(0,.37,0));
  for(let i=0;i<3;i++){const a=i*2.1+.4,x=Math.cos(a)*.9,z=Math.sin(a)*.9;pvPart(p,new THREE.BoxGeometry(.45,.05,.45),'#7a5a3e',pvM(x,.45,z,-a));pvPart(p,new THREE.BoxGeometry(.45,.5,.05),'#7a5a3e',pvM(x+Math.cos(a)*.22,.7,z+Math.sin(a)*.22,-a+Math.PI/2));
   for(const [lx,lz] of[[-.18,-.18],[.18,-.18],[-.18,.18],[.18,.18]])pvPart(p,new THREE.BoxGeometry(.04,.45,.04),'#6a4c33',pvM(x+lx,.22,z+lz))}
  K.patio=pvMerge(p);const q=[];pvPart(q,new THREE.CylinderGeometry(.03,.03,2.3,6),'#e8e4dc',pvM(0,1.15,0));pvPart(q,new THREE.ConeGeometry(1.3,.5,8,1,true),'#ffffff',pvM(0,2.25,0));K.parasol=pvMerge(q)}
 {const p=[];// flower border: a soil strip with clumps of flowers
  pvPart(p,new THREE.BoxGeometry(3.0,.12,.9),'#4a3626',pvM(0,.06,0));const fc=['#e85d8a','#9b6fd1','#f4d35e','#ffffff','#e74c3c','#f39c5a','#6ab0e0'];
  for(let i=0;i<9;i++){const x=-1.3+i*.33,z=((i*37)%5-2)*.12;pvPart(p,new THREE.SphereGeometry(.2+((i*13)%3)*.05,7,5),'#4f7a34',pvM(x,.2,z,0,1,.8,1));pvPart(p,new THREE.SphereGeometry(.11,6,4),fc[(i*5)%fc.length],pvM(x+.04,.36,z+.05));pvPart(p,new THREE.SphereGeometry(.09,6,4),fc[(i*3+2)%fc.length],pvM(x-.08,.32,z-.07))}
  K.border=pvMerge(p)}
 {const p=[];// close-board fence panel 1.8 m with posts, 2.4 m long
  pvPart(p,new THREE.BoxGeometry(2.4,1.55,.05),'#ffffff',pvM(0,.95,0));pvPart(p,new THREE.BoxGeometry(.1,1.8,.1),'#ffffff',pvM(-1.2,.9,0));pvPart(p,new THREE.BoxGeometry(2.4,.15,.07),'#ffffff',pvM(0,.08,0));pvPart(p,new THREE.BoxGeometry(2.42,.05,.09),'#ffffff',pvM(0,1.74,0));
  K.fence=pvMerge(p)}
 {const p=[];pvPart(p,new THREE.TorusGeometry(1.6,.07,6,28),'#1e1f22',pvM(0,.75,0,0,1,1,1,Math.PI/2));pvPart(p,new THREE.CircleGeometry(1.55,24),'#1b5a3a',pvM(0,.72,0,0,1,1,1,-Math.PI/2));
  for(let i=0;i<6;i++){const a=i/6*Math.PI*2;pvPart(p,new THREE.CylinderGeometry(.04,.04,.75,5),'#2a2b2e',pvM(Math.cos(a)*1.6,.37,Math.sin(a)*1.6))}K.tramp=pvMerge(p)}
 {const p=[];// greenhouse: glass box (drawn in the glass material) on a brick base
  pvPart(p,new THREE.BoxGeometry(2.4,.4,1.9),'#9a5038',pvM(0,.2,0));K.ghBase=pvMerge(p);const q=[];pvPart(q,new THREE.BoxGeometry(2.4,1.6,1.9),'#ffffff',pvM(0,1.2,0));const r=new THREE.CylinderGeometry(.01,1.35,.55,4,1);r.rotateY(Math.PI/4);pvPart(q,r,'#ffffff',pvM(0,2.27,0,0,1.25,1,1));K.ghGlass=pvMerge(q)}
 {const p=[];pvPart(p,new THREE.BoxGeometry(3.0,.05,2.4),'#ffffff',pvM(0,.03,0));K.patioSlab=pvMerge(p)}
 {const p=[];// vegetable patch: two raised timber beds with rows of greens
  for(const z of[-.75,.75]){pvPart(p,new THREE.BoxGeometry(2.6,.3,1.0),'#7a5a3a',pvM(0,.15,z));pvPart(p,new THREE.BoxGeometry(2.45,.04,.85),'#3e2c1e',pvM(0,.31,z));for(let i=0;i<5;i++)pvPart(p,new THREE.SphereGeometry(.17,6,4),i%2?'#6f9a3a':'#4f7f2e',pvM(-1+i*.5,.42,z,0,1,.7,1))}
  pvPart(p,new THREE.CylinderGeometry(.02,.02,1.4,4),'#8a6a40',pvM(1.15,.7,0));pvPart(p,new THREE.CylinderGeometry(.02,.02,1.4,4),'#8a6a40',pvM(1.35,.7,0));K.veg=pvMerge(p)}
 {const p=[];for(let i=0;i<6;i++)pvPart(p,new THREE.CylinderGeometry(.28,.3,.05,8),'#b8b0a0',pvM(((i*37)%3-1)*.12,.03,-i*.75));K.stones=pvMerge(p)}
 {const p=[];pvPart(p,new THREE.CylinderGeometry(.12,.18,.75,8),'#bdb7aa',pvM(0,.37,0));pvPart(p,new THREE.CylinderGeometry(.42,.2,.12,14),'#c8c2b6',pvM(0,.8,0));K.bath=pvMerge(p)}
 return PV16.kit=K}
function pvOadbyGardens(city){const O=ODC;if(!O||!O.houses)return;const K=pvGardenKit(),R=pvRnd(9091);const SZ={semi_a:[6.9,4.6],semi_b:[6.9,4.6],semi_c:[6.9,4.6],semi_d:[6.9,4.6],semi_e:[6.9,4.6],det:[7.4,4.6],terr:[10.6,4.4]};
 const L={veg:[],stones:[],bath:[],shed:[],line:[],patio:[],parasol:[],border:[],fence:[],tramp:[],ghBase:[],ghGlass:[],patioSlab:[],tree:[],hedge:[],bush:[]},tint={shed:[],fence:[],patioSlab:[],border:[]};
 const shedC=['#5d7a5a','#8a6a48','#6f8fa0','#a4876a','#4e6a7a','#9a7b58'].map(c=>new THREE.Color(c)),fenceC=['#8a6a4a','#7a5c3e','#9c7d5a','#6e553c'].map(c=>new THREE.Color(c)),slabC=['#c8c0b0','#b8ad9a','#d4cdbf','#a89f90'].map(c=>new THREE.Color(c));
 const taken=[];const free=(x,z)=>onLand(x,z)&&!inRoad(x,z)&&!inBuilding(x,z,.3)&&!taken.some(t=>{const [lx,lz]=toLocal(t.o,x,z);return lx>t.a&&lx<t.b&&lz>t.c&&lz<t.d});
 const P=(h,lx,lz,ry=0,s=1)=>{const [x,z]=toWorld(h,lx,lz);return place(x,z,h.rot+ry,s)};
 for(const h of O.houses){const [hw,hd]=SZ[h.v]||[6.9,4.6];let GD=0;
  for(let gd=6;gd<=17;gd+=1.5){let ok=true;for(let lx=-hw+.4;lx<=hw-.4&&ok;lx+=1.6)for(const lz of[-hd-gd+.3,-hd-gd*.5]){if(!free(...toWorld(h,lx,lz))){ok=false;break}}if(!ok)break;GD=gd}
  if(GD<5)continue;taken.push({o:h,a:-hw,b:hw,c:-hd-GD,d:-hd+.5});const back=-hd-GD;
  const units=h.v==='terr'?[[-7.8,2.6],[-2.6,2.6],[2.6,2.6],[7.8,2.6]]:h.v==='det'?[[0,hw]]:[[-hw/2,hw/2],[hw/2,hw/2]];
  // fences: along the back and the sides of the plot, and between the gardens of semis and terraces
  const fc=fenceC[Math.floor(R()*fenceC.length)],hedgeBack=R()<.3;const runs=[];if(!hedgeBack)runs.push([-hw,back,hw,back]);else L.hedge.push(P(h,0,back+.5,0,1).multiply(new THREE.Matrix4().makeScale(2*hw,1.6,1.1)));
  runs.push([-hw,-hd,-hw,back],[hw,-hd,hw,back]);for(let i=1;i<units.length;i++){const ux=(units[i-1][0]+units[i][0])/2;runs.push([ux,-hd,ux,back])}
  for(const [ax,az,bx,bz] of runs){const len=Math.hypot(bx-ax,bz-az),n=Math.max(1,Math.round(len/2.4)),yaw=Math.atan2(bz-az,bx-ax);for(let k=0;k<n;k++){const t=(k+.5)/n,lx=ax+(bx-ax)*t,lz=az+(bz-az)*t;const m=P(h,lx,lz,-yaw).multiply(new THREE.Matrix4().makeScale(len/n/2.4,1,1));L.fence.push(m);tint.fence.push(fc)}}
  for(const [ux,uw] of units){const q=R(),q2=R(),q3=R(),side=ux<0?-1:1;
   // patio by the back door
   L.patioSlab.push(P(h,ux,-hd-1.4,0).multiply(new THREE.Matrix4().makeScale(uw*2*.92/3,1,1.1)));tint.patioSlab.push(slabC[Math.floor(q*4)]);
   if(q<.45){L.patio.push(P(h,ux+side*.4,-hd-1.6,q*6));if(q<.2)L.parasol.push(P(h,ux+side*.4,-hd-1.6,0))}
   // shed or greenhouse in the far corner
   if(q2<.55&&GD>8){L.shed.push(P(h,ux+side*(uw-1.6),back+1.4,side>0?Math.PI/2:-Math.PI/2));tint.shed.push(shedC[Math.floor(q3*shedC.length)])}
   else if(q2<.68&&GD>8){L.ghBase.push(P(h,ux-side*(uw-1.6),back+1.4,0));L.ghGlass.push(P(h,ux-side*(uw-1.6),back+1.4,0))}
   // flower borders along the side fences
   if(q3<.75){const n=Math.max(1,Math.floor((GD-3)/3.2));for(let k=0;k<n;k++){const lz=-hd-2.8-k*3.2;if(lz<back+1)break;L.border.push(P(h,ux+side*(uw-.55),lz,Math.PI/2));tint.border.push(new THREE.Color().setHSL(R()*.1,.0,1))}}
   if(q>.6&&q<.9)L.line.push(P(h,ux-side*uw*.3,-hd-GD*.55,q*5));
   if(q2>.9&&GD>9)L.tramp.push(P(h,ux,-hd-GD*.6,0));
   if(q3>.35&&GD>7)L.tree.push(P(h,ux+side*(uw*.4),back+2.4,q*6,.55+q2*.3));
   if(R()<.5)L.bush.push(P(h,ux-side*(uw-.9),back+.9,R()*6,.7+R()*.5));
   if(R()<.4&&GD>8)L.veg.push(P(h,ux-side*uw*.35,back+2.2,0));
   if(R()<.5)L.stones.push(P(h,ux+side*uw*.2,-hd-2.9,0));
   if(R()<.18)L.bath.push(P(h,ux-side*uw*.2,-hd-GD*.4,0));
   // border along the back fence too
   if(R()<.55){const n=Math.max(1,Math.floor((uw*2-1)/3.1));for(let k=0;k<n;k++){L.border.push(P(h,ux-uw+1.6+k*3.1,back+.55,0));tint.border.push(new THREE.Color(1,1,1))}}}}
 const vm=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.85});const tinted=(k)=>{if(!L[k].length)return;const im=instances(K[k],vm,L[k]);if(tint[k])tint[k].forEach((c,i)=>im.setColorAt(i,c));keepGeo(im)};
 for(const k of['shed','fence','patioSlab','border'])tinted(k);for(const k of['line','patio','tramp','ghBase','veg','stones','bath'])if(L[k].length)keepGeo(instances(K[k],vm,L[k]));
 if(L.parasol.length){const im=instances(K.parasol,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.8,side:THREE.DoubleSide}),L.parasol);const pc=['#e8dcc0','#3c6e91','#b8433a','#5e8c5a'].map(c=>new THREE.Color(c));L.parasol.forEach((_,i)=>im.setColorAt(i,pc[i%4]));keepGeo(im)}
 if(L.ghGlass.length){keepGeo(instances(K.ghGlass,new THREE.MeshStandardMaterial({color:0xd8e8ee,roughness:.05,metalness:.1,transparent:true,opacity:.32,depthWrite:false,vertexColors:true}),L.ghGlass,false))}
 if(L.tree.length&&MATS.tree){keepGeo(instances(MATS.tree.trunk,MATS.tree.trunkMat,L.tree));keepGeo(instances(MATS.tree.crown,MATS.tree.crownMat,L.tree))}
 const hm=MATS.hedgeV15||new THREE.MeshStandardMaterial({color:0x3f6a2e,roughness:.95});if(L.hedge.length)keepGeo(instances(new THREE.BoxGeometry(1,1,1).translate(0,.5,0),hm,L.hedge));
 if(L.bush.length){const b=new THREE.IcosahedronGeometry(.8,1);b.translate(0,.55,0);keepGeo(instances(b,new THREE.MeshStandardMaterial({color:0x4d7a36,roughness:.95,flatShading:true}),L.bush))}
 for(const t of taken){addSolid(rectRing(t.o,t.a-.05,t.c-.05,t.a+.05,t.d),1.8);addSolid(rectRing(t.o,t.b-.05,t.c-.05,t.b+.05,t.d),1.8)}}

// ===== Frankfurt: the Kaiserdom's nave, transepts and choir; lamps on the Eiserner Steg =====
function pvFraPre(city){if(LOC!=='germany'||!FRC)return;const i=city.buildings.findIndex(b=>/imperial cathedral|kaiserdom|st\.? bartholom/i.test(b.n||''));if(i<0)return;const b=city.buildings.splice(i,1)[0];FRC.nave={r:b.p[0],c:centroid(b.p[0])}}
function pvGothicMat(){const m=new THREE.MeshStandardMaterial({color:0xa65644,roughness:.86});
 m.onBeforeCompile=sh=>{sh.uniforms.uNight=PV16.U.uNight;sh.vertexShader='varying vec3 gW;varying vec3 gN;\n'+sh.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\ngW=(modelMatrix*vec4(transformed,1.)).xyz;gN=normalize(mat3(modelMatrix)*objectNormal);');
  sh.fragmentShader='varying vec3 gW;varying vec3 gN;uniform float uNight;float gWin;\nfloat gh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}\n'+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
gWin=0.;{vec3 n=normalize(gN);vec2 tg=normalize(vec2(-n.z,n.x)+1e-4);float u=dot(gW.xz,tg);float side=1.-step(.6,abs(n.y));
 float row=floor(gW.y/.5),uu=u/1.1+mod(row,2.)*.5;float j=max(step(.93,fract(gW.y/.5)),step(.96,fract(uu)));float aa=clamp(1.-max(fwidth(gW.y/.5),fwidth(uu))*1.4,0.,1.);
 diffuseColor.rgb*=mix(1.,(.84+.26*gh(vec2(floor(uu),row)))*mix(1.,.7,j),aa*side);
 // tall lancet windows with tracery, one per bay of 5.5 m
 float bx=fract(u/5.5)-.5,lx=abs(bx)*5.5,y=gW.y;float top=12.8,bot=3.6,hw=1.05;
 float arch=y<top?1.:step(length(vec2(lx+hw*.55,y-top)),hw*1.55);float inW=side*step(lx,hw)*step(bot,y)*step(y,top+hw*1.5)*arch;
 float mul=step(abs(lx-hw*.0),.07)+step(abs(fract((y-bot)/2.2)-.5),.035)*step(y,top);float fr=1.-smoothstep(hw-.16,hw,lx);
 gWin=inW*fr*(1.-clamp(mul,0.,1.));vec3 glass=mix(vec3(.08,.1,.13),vec3(.22,.16,.3)+.15*gh(floor(vec2(u*2.,y*1.5))),.5);
 diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*.55,inW*(1.-fr*(1.-clamp(mul,0.,1.))));diffuseColor.rgb=mix(diffuseColor.rgb,glass,gWin);
 // string course and plinth
 diffuseColor.rgb*=1.-.25*side*(step(abs(y-3.2),.18)+step(y,.9)*.6);}`)
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.18,gWin);')
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=gWin*uNight*vec3(1.,.72,.45)*.9;')};m.customProgramCacheKey=()=>'pvGoth';return m}
function pvFraNave(city){const F=FRC;if(!F||!F.nave)return;const r=F.nave.r,E=18.5;const wm=pvGothicMat();
 // walls
 let A2=0;for(let i=0;i<r.length;i++){const p=r[i],q=r[(i+1)%r.length];A2+=p[0]*q[1]-q[0]*p[1]}const sg=A2>0?1:-1;const wp=[],but=[],pin=[];
 for(let i=0;i<r.length;i++){const a=r[i],q=r[(i+1)%r.length],dx=q[0]-a[0],dz=q[1]-a[1],L=Math.hypot(dx,dz);if(L<.05)continue;
  const A0=[a[0],0,a[1]],B0=[q[0],0,q[1]],A1=[a[0],E,a[1]],B1=[q[0],E,q[1]];if(sg>0)wp.push(...A0,...A1,...B1,...A0,...B1,...B0);else wp.push(...A0,...B1,...A1,...A0,...B0,...B1);
  // buttresses between the bays on the longer walls, stepping back as they rise
  const ox=dz/L*sg,oz=-dx/L*sg;if(L>6){for(let s=5.5;s<L-1;s+=5.5){const x=a[0]+dx*s/L,z=a[1]+dz*s/L,yaw=-Math.atan2(dz,dx);for(const [h0,h1,dep] of[[0,8,1.6],[8,14,1.15],[14,E+.8,.7]]){but.push(new THREE.Matrix4().compose(new THREE.Vector3(x+ox*dep/2,(h0+h1)/2,z+oz*dep/2),new THREE.Quaternion().setFromAxisAngle(UP,yaw),new THREE.Vector3(.9,h1-h0,dep)))}
   pin.push(new THREE.Matrix4().compose(new THREE.Vector3(x+ox*.35,E+1.9,z+oz*.35),new THREE.Quaternion(),new THREE.Vector3(1,1,1)))}}}
 const wg=new THREE.BufferGeometry();wg.setAttribute('position',new THREE.Float32BufferAttribute(wp,3));wg.computeVertexNormals();const wmesh=new THREE.Mesh(wg,wm);wmesh.castShadow=wmesh.receiveShadow=true;cityGroup.add(wmesh);
 const sm=pvAshlar(0xa65644,{});keepGeo(instances(new THREE.BoxGeometry(1,1,1),sm,but));keepGeo(instances(new THREE.ConeGeometry(.42,2.6,4).rotateY(Math.PI/4),sm,pin));
 // pierced parapet along the eaves
 const pp=[];for(let i=0;i<r.length;i++){const a=r[i],q=r[(i+1)%r.length],dx=q[0]-a[0],dz=q[1]-a[1],L=Math.hypot(dx,dz);if(L<.3)continue;pp.push(new THREE.Matrix4().compose(new THREE.Vector3((a[0]+q[0])/2,E+.55,(a[1]+q[1])/2),new THREE.Quaternion().setFromAxisAngle(UP,-Math.atan2(dz,dx)),new THREE.Vector3(L+.25,1.1,.4)))}
 keepGeo(instances(new THREE.BoxGeometry(1,1,1),sm,pp));
 // steep slate roofs over nave, transepts and choir (hipped over the apses)
 const out={roof:[]};pvDfRoof(r,E+.05,Math.tan(1.0),9.5,.8,out,.0);const rm=pvRoofMesh(out.roof,0x3f474e,false);
 addSolid(r,E+12);
 // a slim copper ridge turret over the crossing
 {const o=deanOBB(r);const cx=F.nave.c[0],cz=F.nave.c[1];const g=new THREE.Group(),cu=new THREE.MeshStandardMaterial({color:0x4f8a78,roughness:.5,metalness:.55});
  const s1=new THREE.Mesh(new THREE.CylinderGeometry(1.2,1.4,4,8),cu);s1.position.y=E+15.8;g.add(s1);const s2=new THREE.Mesh(new THREE.ConeGeometry(1.4,9,8),cu);s2.position.y=E+22.3;g.add(s2);
  g.position.set(cx,0,cz);g.traverse(k=>{if(k.isMesh){k.castShadow=true}});cityGroup.add(g)}}
function pvFraSteg(){const F=FRC;if(!F||!F.stegL)return;const {a0,ux,uz,nx,nz,L}=F.stegL;const lm=[];
 for(let d=8;d<L-6;d+=13)for(const sd of[-1,1]){const x=a0[0]+ux*d+nx*1.85*sd,z=a0[1]+uz*d+nz*1.85*sd;lm.push(place(x,z,0,.95,.68))}
 if(lm.length&&typeof instLon==='function')instLon('vlamp',lm)}

// ===== Edinburgh: the Ross Fountain, and crags on Castle Rock =====
function pvLatheBowl(rIn,rOut,depth,lip,scal,n=48){// scalloped bowl: profile from the stem out to a rolled lip
 const pr=[new THREE.Vector2(rIn,-depth)];for(let k=1;k<=10;k++){const t=k/10;pr.push(new THREE.Vector2(rIn+(rOut-rIn)*Math.pow(t,.7),-depth+depth*Math.sin(t*Math.PI/2)))}pr.push(new THREE.Vector2(rOut+lip,0),new THREE.Vector2(rOut+lip,.12),new THREE.Vector2(rOut-.05,.16),new THREE.Vector2(rOut-.15,.05));
 const g=new THREE.LatheGeometry(pr,n);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),rr=Math.hypot(x,z);if(rr>rIn+.2){const a=Math.atan2(z,x),f=1+scal*Math.cos(a*12)*Math.min(1,(rr-rIn)/(rOut-rIn));p.setX(i,x*f);p.setZ(i,z*f)}}g.computeVertexNormals();return g}
function pvFigure(parts,col,sc,m4,pose){// a stylised cast figure: robe, torso, head, arms
 const M=(g,mm)=>pvPart(parts,g,col,new THREE.Matrix4().multiplyMatrices(m4,mm));
 M(new THREE.LatheGeometry([new THREE.Vector2(.0,0),new THREE.Vector2(.42*sc,0),new THREE.Vector2(.36*sc,.5*sc),new THREE.Vector2(.24*sc,1.0*sc),new THREE.Vector2(.2*sc,1.15*sc),new THREE.Vector2(0,1.15*sc)],12),pvM(0,0,0));
 M(new THREE.CapsuleGeometry(.16*sc,.36*sc,3,8),pvM(0,1.35*sc,0));M(new THREE.SphereGeometry(.13*sc,10,8),pvM(0,1.78*sc,0));
 M(new THREE.CapsuleGeometry(.05*sc,.42*sc,2,6),pvM(.2*sc,1.42*sc,0,0,1,1,1,0,pose?-.9:-.35));M(new THREE.CapsuleGeometry(.05*sc,.42*sc,2,6),pvM(-.2*sc,1.5*sc,0,0,1,1,1,0,pose?2.6:.35))}
function pvRossFountain(){const E=EDC;if(!E||!E.fountain)return;if(E.fGroup){cityGroup.remove(E.fGroup)}const [fx,fz]=E.fountain;const g=new THREE.Group();
 const teal=new THREE.MeshStandardMaterial({color:0x2e6e64,metalness:.55,roughness:.38}),gold=new THREE.MeshStandardMaterial({color:0xd4ad5a,metalness:.9,roughness:.26,emissive:0x2a1c06,emissiveIntensity:.0}),stone=pvAshlar(0x8c857a,{});
 // stone basin with a moulded kerb
 const bp=[new THREE.Vector2(6.6,0),new THREE.Vector2(7.3,0),new THREE.Vector2(7.35,.25),new THREE.Vector2(7.2,.35),new THREE.Vector2(7.25,.7),new THREE.Vector2(7.5,.78),new THREE.Vector2(7.5,.92),new THREE.Vector2(6.7,.92),new THREE.Vector2(6.6,.3)];
 const basin=new THREE.Mesh(new THREE.LatheGeometry(bp,64),stone);g.add(basin);const fl=new THREE.Mesh(new THREE.CircleGeometry(6.65,48).rotateX(-Math.PI/2),new THREE.MeshStandardMaterial({color:0x2c3a36,roughness:.9}));fl.position.y=.05;g.add(fl);
 const wat=new THREE.Mesh(new THREE.CircleGeometry(6.62,48).rotateX(-Math.PI/2),waterMat());wat.material.color.set(0x16302f);wat.material.envMapIntensity=.6;wat.position.y=.62;g.add(wat);E.fWater=wat;
 // pedestal, lower bowl, shaft, upper bowl, crowning figure
 const ped=new THREE.LatheGeometry([new THREE.Vector2(0,0),new THREE.Vector2(2.6,0),new THREE.Vector2(2.6,.35),new THREE.Vector2(2.2,.45),new THREE.Vector2(1.9,.9),new THREE.Vector2(1.5,1.2),new THREE.Vector2(1.25,2.2),new THREE.Vector2(1.45,2.5),new THREE.Vector2(1.0,2.8),new THREE.Vector2(.85,3.3),new THREE.Vector2(1.1,3.5),new THREE.Vector2(0,3.5)],32);
 g.add(new THREE.Mesh(ped,teal));const gb=new THREE.Mesh(new THREE.TorusGeometry(1.52,.09,6,32),gold);gb.rotation.x=Math.PI/2;gb.position.y=2.5;g.add(gb);
 const b1=new THREE.Mesh(pvLatheBowl(.8,3.6,.9,.12,.05),teal);b1.position.y=4.3;g.add(b1);const r1=new THREE.Mesh(new THREE.TorusGeometry(3.68,.1,6,64),gold);r1.rotation.x=Math.PI/2;r1.position.y=4.4;g.add(r1);
 const sh2=new THREE.LatheGeometry([new THREE.Vector2(0,0),new THREE.Vector2(.75,0),new THREE.Vector2(.55,.6),new THREE.Vector2(.45,1.8),new THREE.Vector2(.65,2.1),new THREE.Vector2(.4,2.5),new THREE.Vector2(0,2.5)],20);const s2=new THREE.Mesh(sh2,teal);s2.position.y=4.3;g.add(s2);
 const b2=new THREE.Mesh(pvLatheBowl(.4,1.9,.55,.08,.06),teal);b2.position.y=7.1;g.add(b2);const r2=new THREE.Mesh(new THREE.TorusGeometry(1.96,.07,6,48),gold);r2.rotation.x=Math.PI/2;r2.position.y=7.17;g.add(r2);
 const fin=new THREE.Mesh(new THREE.LatheGeometry([new THREE.Vector2(0,0),new THREE.Vector2(.45,0),new THREE.Vector2(.3,.4),new THREE.Vector2(.35,.8),new THREE.Vector2(0,.85)],16),gold);fin.position.y=7.1;g.add(fin);
 const fig=[];pvFigure(fig,'#ffffff',1.15,pvM(0,7.95,0),true);
 // four seated figures round the pedestal, and gilded scroll brackets under the lower bowl
 for(let k=0;k<4;k++){const a=k*Math.PI/2+Math.PI/4;pvFigure(fig,'#ffffff',.95,pvM(Math.cos(a)*2.05,.9,Math.sin(a)*2.05,-a+Math.PI/2),false)}
 const fm=new THREE.Mesh(pvMerge(fig),gold);g.add(fm);
 const sc=[];for(let k=0;k<8;k++){const a=k*Math.PI/4;pvPart(sc,new THREE.TorusGeometry(.35,.08,6,12,Math.PI*1.3),'#ffffff',pvM(Math.cos(a)*1.25,3.85,Math.sin(a)*1.25,-a,1,1,1,0,Math.PI/2))}g.add(new THREE.Mesh(pvMerge(sc),gold));
 // water: veils spilling over both bowls, a jet at the top, rings where it lands
 const wm=new THREE.MeshStandardMaterial({color:0xdfeef2,roughness:.3,transparent:true,opacity:.42,depthWrite:false,side:THREE.DoubleSide,emissive:0x9ecfe0,emissiveIntensity:.05});
 wm.onBeforeCompile=sh=>{sh.uniforms.uT=PV16.U.uT;sh.uniforms.uNoise={value:noiseTex};sh.vertexShader='varying vec2 vU;\n'+sh.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\nvU=uv;');
  sh.fragmentShader='uniform float uT;uniform sampler2D uNoise;varying vec2 vU;\n'+sh.fragmentShader.replace('#include <alphamap_fragment>','#include <alphamap_fragment>\n{float n=texture2D(uNoise,vec2(vU.x*9.,vU.y*.35+uT*.8)).r;float n2=texture2D(uNoise,vec2(vU.x*31.,vU.y*.9+uT*1.7)).g;float st=smoothstep(.55,.9,n*.45+n2*.75);diffuseColor.a*=st*(.25+.75*smoothstep(1.,.75,vU.y))*(.4+.6*smoothstep(0.,.25,vU.y));}')};
 E.fMat=wm;const v1=new THREE.Mesh(new THREE.CylinderGeometry(3.85,4.3,3.75,48,1,true),wm);v1.position.y=4.4-3.75/2;g.add(v1);
 const v2=new THREE.Mesh(new THREE.CylinderGeometry(2.05,2.55,2.6,32,1,true),wm);v2.position.y=7.17-1.3;g.add(v2);
 const jet=new THREE.Mesh(new THREE.CylinderGeometry(.06,.22,1.6,10,1,true),wm);jet.position.y=7.95+2.25+.8;g.add(jet);
 const rings=new THREE.Mesh(new THREE.RingGeometry(3.9,4.9,48).rotateX(-Math.PI/2),wm);rings.position.y=.66;g.add(rings);
 g.position.set(fx,0,fz);g.traverse(o=>{if(o.isMesh){o.castShadow=o.material!==wm;o.receiveShadow=true;o.userData.keepGeo=true}});v1.renderOrder=v2.renderOrder=jet.renderOrder=rings.renderOrder=4;cityGroup.add(g);E.fGroup=g;
 // a soft glow at night from lamps under the bowls
 const l=new THREE.PointLight(0xffd9a0,0,16,1.8);l.position.set(fx,3,fz);cityGroup.add(l);E.fLight=l}
function pvCastleRock(){const E=EDC;if(!E||!E.rockMesh)return;const m=E.rockMesh.material;
 m.onBeforeCompile=sh=>{sh.uniforms.uNoise={value:noiseTex};sh.vertexShader='varying vec3 cW;varying vec3 cN;\n'+sh.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\ncW=(modelMatrix*vec4(transformed,1.)).xyz;cN=normalize(mat3(modelMatrix)*objectNormal);');
  sh.fragmentShader='uniform sampler2D uNoise;varying vec3 cW;varying vec3 cN;float cSteep;\n'+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
{vec3 n=normalize(cN);cSteep=smoothstep(.82,.45,n.y);vec2 tg=normalize(vec2(-n.z,n.x)+1e-4);float u=dot(cW.xz,tg);
 float nz=texture2D(uNoise,vec2(u*.045,cW.y*.03)).r,nz2=texture2D(uNoise,vec2(u*.17,cW.y*.11)).g,nz3=texture2D(uNoise,cW.xz*.02).b;
 // columnar joints in the basalt: near-vertical dark cracks, ledges and pale lichen
 float col=fract(u/2.6+nz*1.7);float crack=smoothstep(.06,0.,col)+smoothstep(.94,1.,col);float ledge=smoothstep(.05,0.,abs(fract(cW.y/3.7+nz2*.6)-.5)-.44);
 vec3 bas=mix(vec3(.17,.16,.15),vec3(.33,.31,.28),nz2)*mix(.8,1.15,nz);bas=mix(bas,vec3(.48,.5,.42),smoothstep(.62,.8,nz3)*.5);bas*=1.-.55*crack;bas*=1.-.3*ledge;
 diffuseColor.rgb=mix(diffuseColor.rgb,bas*1.1,cSteep*.85);
 // gorse and heather speckle on the gentle slopes
 float sp=texture2D(uNoise,cW.xz*.31).r;diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.32,.36,.14),vec3(.62,.58,.2),step(.8,sp)),(1.-cSteep)*smoothstep(.55,.75,sp)*.5*step(.6,n.y)*step(n.y,.93));}`)
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
{float e=.6;vec2 tg2=normalize(vec2(-cN.z,cN.x)+1e-4);float u2=dot(cW.xz,tg2);float h0=texture2D(uNoise,vec2(u2*.09,cW.y*.06)).r;float hu=texture2D(uNoise,vec2((u2+e)*.09,cW.y*.06)).r;float hv=texture2D(uNoise,vec2(u2*.09,(cW.y+e)*.06)).r;
 vec3 tW=normalize(vec3(tg2.x,0.,tg2.y)),bW=vec3(0.,1.,0.);vec3 nW=normalize(cN+(-(hu-h0)*tW-(hv-h0)*bW)*3.5*cSteep);normal=normalize((viewMatrix*vec4(nW,0.)).xyz);}`)};
 m.customProgramCacheKey=()=>'pvRock';m.needsUpdate=true;
 // boulders at the foot of the cliffs and gorse bushes on the slopes
 const g=E.rockMesh.geometry,p=g.attributes.position,nr=g.attributes.normal,bo=[],gs=[];const R=pvRnd(77);
 for(let i=0;i<p.count;i+=3){const y=p.getY(i),ny=nr.getY(i),x=p.getX(i),z=p.getZ(i);if(y<.3)continue;const q=R();
  if(ny>.55&&ny<.86&&y<E.H-3&&q<.16&&!inRoad(x,z))gs.push(new THREE.Matrix4().compose(new THREE.Vector3(x,y-.1,z),new THREE.Quaternion().setFromAxisAngle(UP,q*40),new THREE.Vector3(.9+q*3,.7+q*2,.9+q*3)));
  else if(ny>.35&&ny<.75&&y<7&&q>.9)bo.push(new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(q*9,q*31,q*17)),new THREE.Vector3(.6+q,.45+q*.6,.7+q)))}
 const bg=new THREE.IcosahedronGeometry(1,0);keepGeo(instances(bg,new THREE.MeshStandardMaterial({color:0x58534c,roughness:.95,flatShading:true}),bo.slice(0,500)));
 const gg=new THREE.IcosahedronGeometry(.8,1);gg.translate(0,.5,0);const gm=new THREE.MeshStandardMaterial({color:0x4d5a26,roughness:.95,flatShading:true});const im=instances(gg,gm,gs.slice(0,900));const gc=['#4d5a26','#5f6a2c','#6d6a2a','#8a7a2a'].map(c=>new THREE.Color(c));for(let i=0;i<im.count;i++)im.setColorAt(i,gc[i%4]);keepGeo(im)}

// ===== Westminster Bridge: an open gothic balustrade instead of solid slabs =====
function balustradeMat(){const m=new THREE.MeshStandardMaterial({color:0x2f6048,roughness:.45,metalness:.35,side:THREE.DoubleSide});
 m.onBeforeCompile=sh=>{sh.vertexShader='varying vec3 bL;varying vec3 bNo;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nbL=position;bNo=normal;');
  sh.fragmentShader='varying vec3 bL;varying vec3 bNo;\n'+sh.fragmentShader.replace('#include <alphatest_fragment>',`{if(abs(bNo.z)>.5){float u=(bL.x+.5)*3.0,y=bL.y+.5;float cu=fract(u*2.)-.5;
 float solid=step(.86,y)+step(y,.14)+step(.44,abs(cu));// top rail, plinth and posts every half metre
 vec2 q=vec2(cu*1.1,(y-.6)*1.25);float qf=min(min(length(q-vec2(0.,.13)),length(q+vec2(0.,.13))),min(length(q-vec2(.13,0.)),length(q+vec2(.13,0.))));float quat=step(qf,.15);
 float lanc=step(abs(cu),.38)*step(.16,y)*step(y,.46);float open=max(quat*step(.47,y)*step(y,.8),lanc*(1.-step(.3,length(vec2(cu,max(y-.32,0.))*vec2(1.,1.9)))));
 if(solid<.5&&open>.5)discard;}}
#include <alphatest_fragment>`).replace('#include <color_fragment>','#include <color_fragment>\nif(abs(bNo.z)>.5){float y=bL.y+.5;diffuseColor.rgb*=mix(1.,1.35,step(.86,y)*step(y,.9));}')};
 m.customProgramCacheKey=()=>'pvBal';return m}

// ===== hooks =====
function placesPreV16(city){try{
 if(LOC==='edinburgh_dean'&&DNC){city.buildings.forEach((b,i)=>{if(DNC.ring.has(b))return;const hv=(i*2654435761>>>0)%997/997;b.v=hv<.12?15:hv<.68?16:undefined})}
 pvFraPre(city)}catch(e){console.warn('places16 pre',e)}}
function placesV16(city){try{
 if(LOC==='edinburgh_dean'&&DNC)deanRiver(city);
 if(LOC==='leicester')pvOadbyGardens(city);
 if(LOC==='germany'){pvFraNave(city);pvFraSteg()}
 if(LOC==='amman')pvAmmanPost();
 if(LOC==='edinburgh_oldtown'){pvRossFountain();pvCastleRock()}
 pvNightApply()}catch(e){console.warn('places16',e)}}
function placesFrame(dt){PV16.U.uT.value+=dt;if(pvReflOn()){if(!PV16.rf)pvReflSetup()}if(PV16.rf)pvReflRender();if(!PV16.toned||PV16.toned!==LOC+night){PV16.toned=LOC+night;pvWaterTone()}}
function pvNightApply(){const on=!!night;PV16.U.uNight.value=on?1:0;const E=EDC;if(E&&E.fLight)E.fLight.intensity=on?9:0;if(E&&E.fMat)E.fMat.emissiveIntensity=on?.18:.05;PV16.toned=null}
function placesNight(on){pvNightApply()}
