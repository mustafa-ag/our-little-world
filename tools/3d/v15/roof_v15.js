// ---------- v15 rooftops: parapets, plinths, canopies, crowns and roof clutter ----------
let RFM=null;
const rfH=(a,b=0)=>{let x=Math.sin(a*12.9898+b*78.233)*43758.5453;return x-Math.floor(x)};
function rfSkip(b){return b.v===5||b.v===10||b.v===11||(b.v!=null&&b.v>=13)}
function rfReg(){return(PLACES[LOC]||{}).region||'gulf'}
function rfWanted(b){const g=rfReg();if(rfSkip(b))return false;if(g==='gulf')return b.h>=5;if(g==='levant')return false;return b.h>60}
function rfA2(r){let a=0;for(let i=0;i<r.length;i++){const p=r[i],q=r[(i+1)%r.length];a+=p[0]*q[1]-q[0]*p[1]}return a}
function rfClean(r){const o=[];for(const p of r){const q=o[o.length-1];if(!q||Math.hypot(p[0]-q[0],p[1]-q[1])>.05)o.push(p)}while(o.length>2&&Math.hypot(o[0][0]-o[o.length-1][0],o[0][1]-o[o.length-1][1])<.05)o.pop();return o}
// offset a ring by d metres into the solid (d<0 pushes it outwards)
function rfOff(ring,d,hole){const n=ring.length,A2=rfA2(ring),N=[];
 for(let i=0;i<n;i++){const a=ring[i],c=ring[(i+1)%n],dx=c[0]-a[0],dz=c[1]-a[1],L=Math.hypot(dx,dz)||1;let nx=dz/L,nz=-dx/L;if(A2<0){nx=-nx;nz=-nz}if(hole){nx=-nx;nz=-nz}N.push([nx,nz])}
 return ring.map((p,i)=>{const n0=N[(i+n-1)%n],n1=N[i];let mx=n0[0]+n1[0],mz=n0[1]+n1[1];const k=1+n0[0]*n1[0]+n0[1]*n1[1];if(k<.2){mx=n1[0];mz=n1[1]}else{mx/=k;mz/=k}const ml=Math.hypot(mx,mz);if(ml>2.5){mx*=2.5/ml;mz*=2.5/ml}return[p[0]-mx*d,p[1]-mz*d]})}
function rfOkOff(r,o,d){const a=rfA2(r),b=rfA2(o);if(Math.sign(a)!==Math.sign(b))return false;if(d>0&&Math.abs(b)>Math.abs(a))return false;if(d>0&&Math.abs(b)<Math.abs(a)*.12)return false;
 // reject self-crossing insets (concave footprints)
 const n=o.length;for(let i=0;i<n;i++){const a1=o[i],a2=o[(i+1)%n];for(let j=i+2;j<n;j++){if(i===0&&j===n-1)continue;const b1=o[j],b2=o[(j+1)%n];const d1=(b2[0]-b1[0])*(a1[1]-b1[1])-(b2[1]-b1[1])*(a1[0]-b1[0]),d2=(b2[0]-b1[0])*(a2[1]-b1[1])-(b2[1]-b1[1])*(a2[0]-b1[0]),d3=(a2[0]-a1[0])*(b1[1]-a1[1])-(a2[1]-a1[1])*(b1[0]-a1[0]),d4=(a2[0]-a1[0])*(b2[1]-a1[1])-(a2[1]-a1[1])*(b2[0]-a1[0]);if(d1*d2<0&&d3*d4<0)return false}}return true}
function rfEdge(x,z,r){let m=1e9;for(let i=0;i<r.length;i++)m=Math.min(m,segDist(x,z,r[i],r[(i+1)%r.length]));return m}
function rfMats(){if(RFM)return RFM;
 const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;return t};
 // roof membrane: rolled strips with seams, scuffs and a sprinkle of gravel
 const mem=cv(512,512,(g,w,h)=>{g.fillStyle='#d6d2ca';g.fillRect(0,0,w,h);for(let i=0;i<64;i++){const x=(i%8)*64,y=(i>>3)*64,v=200+Math.random()*30|0;g.fillStyle=`rgb(${v},${v-3},${v-8})`;g.fillRect(x,y,64,64)}
  for(let i=0;i<9000;i++){const x=Math.random()*w,y=Math.random()*h,v=180+Math.random()*70|0;g.fillStyle=`rgba(${v},${v-4},${v-10},.35)`;g.fillRect(x,y,1.5,1.5)}
  for(let i=0;i<40;i++){const x=Math.random()*w,y=Math.random()*h,r=20+Math.random()*70;const gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,'rgba(120,110,95,.10)');gr.addColorStop(1,'rgba(120,110,95,0)');g.fillStyle=gr;g.fillRect(x-r,y-r,2*r,2*r)}
  for(let x=0;x<w;x+=64){g.fillStyle='rgba(90,85,78,.30)';g.fillRect(x,0,2,h);g.fillStyle='rgba(255,255,255,.25)';g.fillRect(x+2,0,1,h)}
  for(let y=0;y<h;y+=256){g.fillStyle='rgba(90,85,78,.18)';g.fillRect(0,y,w,1.5)}});
 const heli=cv(512,512,(g,w,h)=>{g.fillStyle='#3a3c40';g.fillRect(0,0,w,h);for(let i=0;i<5000;i++){const v=50+Math.random()*30|0;g.fillStyle=`rgb(${v},${v},${v+3})`;g.fillRect(Math.random()*w,Math.random()*h,2,2)}
  g.strokeStyle='#f2f2ee';g.lineWidth=14;g.beginPath();g.arc(256,256,226,0,7);g.stroke();g.strokeStyle='#e8c23a';g.lineWidth=10;g.beginPath();g.arc(256,256,198,0,7);g.stroke();
  g.fillStyle='#f4f4f0';g.fillRect(170,140,40,232);g.fillRect(302,140,40,232);g.fillRect(170,236,172,40)});
 const plaster=tex.white_plaster_02?mat('white_plaster_02',1,{vertexColors:true}):new THREE.MeshStandardMaterial({vertexColors:true,roughness:.9});
 plaster.roughness=1;plaster.envMapIntensity=.9;
 const lb=c=>new THREE.MeshBasicMaterial({color:c,toneMapped:true});
 RFM={plaster,
  membrane:new THREE.MeshStandardMaterial({map:mem,roughness:.92,metalness:0,vertexColors:true,envMapIntensity:.7,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1}),
  kit:new THREE.MeshStandardMaterial({vertexColors:true,roughness:.55,metalness:.35,envMapIntensity:1}),
  solar:new THREE.MeshStandardMaterial({color:0x1a2a4a,roughness:.18,metalness:.6,envMapIntensity:1.6}),
  fin:new THREE.MeshStandardMaterial({color:0xe6e9ec,roughness:.3,metalness:.7,envMapIntensity:1.3}),
  heli:new THREE.MeshStandardMaterial({map:heli,roughness:.8,metalness:0,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),
  led:new THREE.MeshBasicMaterial({vertexColors:true}),warn:lb(0xff2a1a),green:lb(0x9dff7a),down:lb(0xffe2b0)};
 RFM.deck=new THREE.MeshStandardMaterial({color:0x9a7452,roughness:.75,metalness:0});
 // reusable kit geometry (baked vertex colours so one material draws them all)
 const col=(g,c)=>{g=g.index?g.toNonIndexed():g;const C=new THREE.Color(c),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++){a[i*3]=C.r;a[i*3+1]=C.g;a[i*3+2]=C.b}g.setAttribute('color',new THREE.BufferAttribute(a,3));g.deleteAttribute('uv');return g};
 const T=(g,x,y,z)=>{g.translate(x,y,z);return g};
 const ac=mergeGeometries([col(T(new THREE.BoxGeometry(1.5,.95,1.05),0,.48,0),0xdcdcd8),col(T(new THREE.BoxGeometry(1.56,.06,1.1),0,.98,0),0xbfc0bd),col(T(new THREE.CylinderGeometry(.36,.36,.05,14),.32,1.02,0),0x3a3d42),col(T(new THREE.BoxGeometry(.06,.1,.9),.32,1.06,0),0x8a8d92),col(T(new THREE.BoxGeometry(.5,.55,.08),-.42,.45,.55),0x9a9c9e)]);
 const tank=mergeGeometries([col(T(new THREE.BoxGeometry(1.8,.3,1.8),0,.15,0),0x8d8f92),col(T(new THREE.CylinderGeometry(.78,.78,1.5,18),0,1.05,0),0xeeeeea),col(T(new THREE.CylinderGeometry(.6,.78,.22,18),0,1.9,0),0xe2e2de),col(T(new THREE.CylinderGeometry(.16,.16,.12,10),0,2.06,0),0x4a6a9a)]);
 const box=col(T(new THREE.BoxGeometry(1,1,1),0,.5,0),0xffffff);
 const mast=mergeGeometries([col(T(new THREE.CylinderGeometry(.05,.09,1,6),0,.5,0),0xb8bcc0),col(T(new THREE.BoxGeometry(.9,.03,.03),0,.75,0),0xb8bcc0),col(T(new THREE.BoxGeometry(.6,.03,.03),0,.9,0),0xb8bcc0)]);
 const dish=mergeGeometries([col(T(new THREE.CylinderGeometry(.05,.05,.8,6),0,.4,0),0x9a9c9e),col(T(new THREE.CylinderGeometry(.55,.12,.22,16).rotateX(-1.0),0,.95,.1),0xf0f0ec)]);
 const panel=mergeGeometries([col(T(new THREE.BoxGeometry(1.05,.04,1.7).rotateX(-.42),0,.65,0),0xffffff),col(T(new THREE.BoxGeometry(.06,.7,.06),-.45,.35,.45),0x9a9c9e),col(T(new THREE.BoxGeometry(.06,.7,.06),.45,.35,.45),0x9a9c9e)]);
 panel.deleteAttribute('color');
 const pad=col(T(new THREE.CylinderGeometry(1,1,1,28),0,.5,0),0x6c6e72);
 RFM.g={ac,tank,box,mast,dish,panel,pad,fin:new THREE.BoxGeometry(1,1,1).translate(0,.5,0),bulb:new THREE.SphereGeometry(1,8,6),disc:new THREE.CircleGeometry(1,10).rotateX(Math.PI/2),heliTop:new THREE.CircleGeometry(1,40).rotateX(-Math.PI/2)};
 for(const k in RFM.g)RFM.g[k].userData.rf=1;
 return RFM}
function rfAcc(){return{p:[],n:[],u:[],c:[]}}
function rfQuad(g,a,b,c,d,nn,col){const e1=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],e2=[c[0]-a[0],c[1]-a[1],c[2]-a[2]];
 const cr=[e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]];if(cr[0]*nn[0]+cr[1]*nn[1]+cr[2]*nn[2]<0){const t=b;b=d;d=t}
 const uv=q=>Math.abs(nn[1])>.5?[q[0]/3,q[2]/3]:[(Math.abs(nn[0])>Math.abs(nn[2])?q[2]:q[0])/3,q[1]/3];
 for(const q of[a,b,c,a,c,d]){g.p.push(q[0],q[1],q[2]);g.n.push(nn[0],nn[1],nn[2]);g.u.push(...uv(q));g.c.push(col[0],col[1],col[2])}}
function rfNorm(a,c,out){let nx=c[1]-a[1],nz=-(c[0]-a[0]);const L=Math.hypot(nx,nz)||1;nx/=L;nz/=L;return out?[nx,0,nz]:[-nx,0,-nz]}
// vertical band along a ring between y0..y1, facing outward (sgn=1) or inward (sgn=-1) of the ring's solid
function rfBand(g,ring,y0,y1,col,hole,sgn=1){const A2=rfA2(ring);let f=(A2<0)!==!!hole;for(let i=0;i<ring.length;i++){const a=ring[i],c=ring[(i+1)%ring.length];if(Math.hypot(c[0]-a[0],c[1]-a[1])<.04)continue;let n=rfNorm(a,c,true);if(f)n=[-n[0],0,-n[2]];if(sgn<0)n=[-n[0],0,-n[2]];
 rfQuad(g,[a[0],y0,a[1]],[c[0],y0,c[1]],[c[0],y1,c[1]],[a[0],y1,a[1]],n,col)}}
// horizontal strip between two matching rings
function rfStrip(g,r1,r2,y,col,up=1){for(let i=0;i<r1.length;i++){const j=(i+1)%r1.length;rfQuad(g,[r1[i][0],y,r1[i][1]],[r1[j][0],y,r1[j][1]],[r2[j][0],y,r2[j][1]],[r2[i][0],y,r2[i][1]],[0,up,0],col)}}
function rfMesh(g,m,shadow=true){if(!g.p.length)return null;const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(g.p,3));geo.setAttribute('normal',new THREE.Float32BufferAttribute(g.n,3));geo.setAttribute('uv',new THREE.Float32BufferAttribute(g.u,2));geo.setAttribute('color',new THREE.Float32BufferAttribute(g.c,3));
 const me=new THREE.Mesh(geo,m);me.castShadow=shadow;me.receiveShadow=true;cityGroup.add(me);return me}
function rfInst(geo,m,list,shadow=true){if(!list.length)return null;const im=new THREE.InstancedMesh(geo,m,list.length);list.forEach((q,i)=>im.setMatrixAt(i,q));im.castShadow=shadow;im.receiveShadow=true;im.userData.keepGeo=true;cityGroup.add(im);return im}
function rfM(x,y,z,ry,sx,sy,sz){return new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromAxisAngle(UP,ry),new THREE.Vector3(sx,sy==null?sx:sy,sz==null?sx:sz))}
// the facade variant a building gets (mirrors buildCity)
function rfVi(b,bi){const h=Math.max(4,b.h),hv=(bi*2654435761>>>0)%997/997,RS=REGION_SETS[rfReg()];
 return b.v!=null?b.v:RS?RS[Math.floor(hv*RS.length)]:/rimal|sadaf|murjan|bahar|amwaj|shams/i.test(b.n)?(hv<.5?1:4):h>60?[0,0,3,2][Math.floor(hv*4)]:[1,2,4,3,2][Math.floor(hv*5)]}
const RF_WALL={};
function rfWall(vi){if(RF_WALL[vi])return RF_WALL[vi];let c=[.86,.82,.74];
 try{const im=MATS.facades[vi].map.image;const cx=im.getContext('2d').getImageData(3,3,1,1).data;c=[cx[0]/255,cx[1]/255,cx[2]/255].map(v=>Math.pow(v,2.2))}catch(e){}
 return RF_WALL[vi]=c}
// rounded and chamfered corners on rectangular towers
function roofPrep(city){if(rfReg()!=='gulf')return;
 city.buildings.forEach((b,bi)=>{if(b._rf||rfSkip(b)||b.h<36||b.p.length>1)return;b._rf=1;const r=rfClean(b.p[0]);if(r.length!==4)return;
  let ok=true,mn=1e9;for(let i=0;i<4;i++){const p=r[(i+3)%4],q=r[i],s=r[(i+1)%4];const ax=p[0]-q[0],az=p[1]-q[1],bx=s[0]-q[0],bz=s[1]-q[1],la=Math.hypot(ax,az),lb=Math.hypot(bx,bz);mn=Math.min(mn,lb);if(Math.abs((ax*bx+az*bz)/(la*lb))>.2)ok=false}
  if(!ok||mn<12)return;const t=rfH(bi,3.1);if(t>.72)return;const out=[];
  for(let i=0;i<4;i++){const p=r[(i+3)%4],q=r[i],s=r[(i+1)%4];const la=Math.hypot(p[0]-q[0],p[1]-q[1]),lb=Math.hypot(s[0]-q[0],s[1]-q[1]);const ua=[(p[0]-q[0])/la,(p[1]-q[1])/la],ub=[(s[0]-q[0])/lb,(s[1]-q[1])/lb];
   if(t<.34){const d=Math.min(3.2,mn*.17);out.push([q[0]+ua[0]*d,q[1]+ua[1]*d],[q[0]+ub[0]*d,q[1]+ub[1]*d])}
   else{const R=Math.min(5.5,mn*.22),c=[q[0]+(ua[0]+ub[0])*R,q[1]+(ua[1]+ub[1])*R];const s0=[q[0]+ua[0]*R,q[1]+ua[1]*R],s1=[q[0]+ub[0]*R,q[1]+ub[1]*R];
    for(let k=0;k<=5;k++){const f=k/5,a0=Math.atan2(s0[1]-c[1],s0[0]-c[0]),a1=Math.atan2(s1[1]-c[1],s1[0]-c[0]);let da=a1-a0;while(da>Math.PI)da-=2*Math.PI;while(da<-Math.PI)da+=2*Math.PI;const a=a0+da*f;out.push([c[0]+Math.cos(a)*R,c[1]+Math.sin(a)*R])}}}
  b.p=[out]})}
function roofDetail(city){if(!city||!city.buildings||!city.buildings.length)return;const reg=rfReg();if(reg==='levant')return;const M=rfMats();
 const P=rfAcc(),GR=rfAcc(),MEM=rfAcc(),LED=rfAcc(),POOL=rfAcc(),TIER={};
 const L={ac:[],tank:[],box:[],boxC:[],mast:[],dish:[],panel:[],pad:[],heli:[],fin:[],warn:[],green:[],down:[],deck:[],palm:[]};
 const occ=[];const free=(x,z,r)=>occ.every(o=>Math.hypot(o[0]-x,o[1]-z)>o[2]+r);
 // parapet + cap with a lip and the roof membrane, for one roof polygon at height y
 const top=(rings,y,wall,bi,ph,memC)=>{const out=rings[0];const io=rfOff(out,.38,false);if(!rfOkOff(out,io,.38))return null;
  const lip=rfOff(out,-.16,false),capC=wall.map(v=>Math.min(1,v*1.12)),inC=wall.map(v=>v*.8);
  rfBand(P,out,y,y+ph,wall,false);rfStrip(P,lip,out,y+ph,capC.map(v=>v*.7),-1);rfBand(P,lip,y+ph,y+ph+.14,capC,false);rfStrip(P,lip,io,y+ph+.14,capC,1);rfBand(P,io,y,y+ph+.14,inC,false,-1);
  const holes=[];for(let k=1;k<rings.length;k++){const hr=rings[k],ho=rfOff(hr,.38,true);if(!rfOkOff(hr,ho,.38))continue;const hl=rfOff(hr,-.16,true);
   rfBand(P,hr,y,y+ph,wall,true);rfStrip(P,hl,hr,y+ph,capC.map(v=>v*.7),-1);rfBand(P,hl,y+ph,y+ph+.14,capC,true);rfStrip(P,hl,ho,y+ph+.14,capC,1);rfBand(P,ho,y,y+ph+.14,inC,true,-1);holes.push(ho)}
  try{const sg=new THREE.ShapeGeometry(shapeOf([io,...holes]));sg.rotateX(-Math.PI/2);const ng=sg.toNonIndexed(),pp=ng.attributes.position.array;const ang=footAng(out),cs=Math.cos(ang),sn=Math.sin(ang);
   for(let i=0;i<pp.length;i+=3){const x=pp[i],z=pp[i+2];MEM.p.push(x,y+.03,z);MEM.n.push(0,1,0);MEM.u.push((x*cs+z*sn)/8,(-x*sn+z*cs)/8);MEM.c.push(...memC)}sg.dispose();ng.dispose()}catch(e){}
  return[io,...holes]};
 const kit=(poly,y,b,bi,h,area)=>{const ring=poly[0],IN=(x,z)=>inPoly(x,z,poly),ED=(x,z)=>{let m=1e9;for(const r of poly)m=Math.min(m,rfEdge(x,z,r));return m};const r=(k)=>rfH(bi,k);const ang=footAng(ring);const bb=bboxOf(ring);const tryPt=(m,rad,k)=>{for(let t=0;t<14;t++){const x=bb[0]+(bb[2]-bb[0])*rfH(bi*7+k,t*1.37),z=bb[1]+(bb[3]-bb[1])*rfH(bi*11+k,t*2.11+.5);if(IN(x,z)&&ED(x,z)>m&&free(x,z,rad)){occ.push([x,z,rad]);return[x,z]}}return null};
  const C=centroid(ring);
  // helipad on the tallest towers
  let heli=false;if(h>150&&area>650&&r(9)<.7){const R=Math.min(10,Math.sqrt(area)*.28);const ok=IN(C[0],C[1])&&ED(C[0],C[1])>R+.5;if(ok){heli=true;occ.push([C[0],C[1],R+1]);
   L.pad.push(rfM(C[0],y,C[1],0,R,1.1,R));L.heli.push(rfM(C[0],y+1.12,C[1],ang,R*.94,1,R*.94));for(let k=0;k<10;k++){const a=k/10*6.283;L.green.push(rfM(C[0]+Math.cos(a)*R*.97,y+1.2,C[1]+Math.sin(a)*R*.97,0,.12))}}}
  // stair / lift penthouse
  if(!heli&&h>14&&area>90&&IN(C[0],C[1])){const w=Math.max(3,Math.min(9,Math.sqrt(area)*.26)),d=w*.7,ph=h>40?4.4:3.1;if(ED(C[0],C[1])>w*.62+.6){occ.push([C[0],C[1],w*.6]);
    const c=Math.cos(ang),s=Math.sin(ang),cn=[[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]].map(([u,v])=>[C[0]+u*c-v*s,C[1]+u*s+v*c]);const wall=rfWall(rfVi(b,bi)).map(v=>v*.97);
    rfBand(P,cn,y,y+ph,wall,false);const lp=rfOff(cn,-.12,false);rfStrip(P,lp,cn,y+ph,wall.map(v=>v*.6),-1);rfBand(P,lp,y+ph,y+ph+.16,wall.map(v=>Math.min(1,v*1.1)),false);rfStrip(P,lp,lp.map(()=>C),y+ph+.16,wall.map(v=>v*.92),1);
    // louvre door on one side
    const e=[cn[0],cn[1]],mx=(e[0][0]+e[1][0])/2,mz=(e[0][1]+e[1][1])/2,n=rfNorm(e[0],e[1],rfA2(cn)>0);L.box.push(rfM(mx+n[0]*.03,y,mz+n[2]*.03,-ang,1.1,2.2,.06));L.boxC.push(0x5a5d62);
    if(h>30&&r(5)<.6){L.tank.push(rfM(C[0]+c*w*.18,y+ph+.16,C[1]+s*w*.18,ang,.8))}}}
  // rooftop pool with a timber deck
  if(!heli&&h>16&&h<140&&area>420&&r(13)<(area>900&&h<45?.8:.22)){const c=Math.cos(ang),s=Math.sin(ang),W=Math.min(h<45?22:14,Math.sqrt(area)*.5),D=W*.55;const at=[C[0]+(-s)*D*.2,C[1]+c*D*.2];
   const pts=[[-W/2-1.4,-D/2-1.4],[W/2+1.4,-D/2-1.4],[W/2+1.4,D/2+1.4],[-W/2-1.4,D/2+1.4]].map(([u,v])=>[at[0]+u*c-v*s,at[1]+u*s+v*c]);
   if(pts.every(q=>IN(q[0],q[1])&&ED(q[0],q[1])>.5)){occ.push([at[0],at[1],Math.hypot(W,D)/2+1.4]);L.deck.push(rfM(at[0],y,at[1],-ang,W+2.8,.32,D+2.8));
    const pp=[[-W/2,-D/2],[W/2,-D/2],[W/2,D/2],[-W/2,D/2]].map(([u,v])=>[at[0]+u*c-v*s,at[1]+u*s+v*c]);rfQuad(POOL,[pp[0][0],y+.335,pp[0][1]],[pp[1][0],y+.335,pp[1][1]],[pp[2][0],y+.335,pp[2][1]],[pp[3][0],y+.335,pp[3][1]],[0,1,0],[1,1,1]);
    for(let k=0;k<4;k++){const u=-W/2+W*(k+.5)/4,v=D/2+.9;L.box.push(rfM(at[0]+u*c-v*s,y+.32,at[1]+u*s+v*c,-ang,.7,.35,1.8));L.boxC.push(0xf2efe8)}}}
  // podium amenity deck: planters with palms and grass, pool loungers
  const plant=(q,w,d,ht,palm,k)=>{const c=Math.cos(ang),s2=Math.sin(ang);L.box.push(rfM(q[0],y,q[1],-ang,w,ht,d));L.boxC.push(0xd8d2c6);const cn=[[-w/2+.2,-d/2+.2],[w/2-.2,-d/2+.2],[w/2-.2,d/2-.2],[-w/2+.2,d/2-.2]].map(([u,v])=>[q[0]+u*c-v*s2,q[1]+u*s2+v*c]);
   rfQuad(GR,[cn[0][0],y+ht+.02,cn[0][1]],[cn[1][0],y+ht+.02,cn[1][1]],[cn[2][0],y+ht+.02,cn[2][1]],[cn[3][0],y+ht+.02,cn[3][1]],[0,1,0],[1,1,1]);
   for(let j=0;j<palm;j++){const u=(palm>1?(j/(palm-1)-.5)*(w-1.6):0),px=q[0]+u*c,pz=q[1]+u*s2;L.palm.push(place(px,pz,rfH(bi,k+j)*6.28,.55+rfH(bi,k+j+2)*.3,y+ht))}};
  const big=area>14000;if(!heli&&h<45&&area>2200){const c=Math.cos(ang),s2=Math.sin(ang),sp=big?24:15,R=Math.sqrt(area)*.8;let kk=0;
   for(let u=-R*1.2;u<=R*1.2;u+=sp)for(let v=-R*1.2;v<=R*1.2;v+=sp){kk++;const j1=(rfH(bi,kk*.37)-.5)*5,j2=(rfH(bi,kk*.53)-.5)*5;const x=C[0]+(u+j1)*c-(v+j2)*s2,z=C[1]+(u+j1)*s2+(v+j2)*c;
    if(!IN(x,z)||ED(x,z)<5||!free(x,z,4))continue;let t=rfH(bi,kk*1.91);occ.push([x,z,4]);if(big){if(t<.5){for(let j=0;j<4;j++){const xx=x+c*(j-1.5)*1.7,zz=z+s2*(j-1.5)*1.7;L.ac.push(rfM(xx,y,zz,-ang,1));L.ac.push(rfM(xx-s2*1.4,y,zz+c*1.4,-ang,1))}}else if(t<.8){L.box.push(rfM(x,y,z,-ang,12,.9,2.2));L.boxC.push(0x9fb4c4);L.box.push(rfM(x,y,z,-ang,12.4,.5,2.6));L.boxC.push(0xd0d0cc)}else if(t<.9){L.box.push(rfM(x,y,z,-ang,3.4,2.2,2.4));L.boxC.push(0xc8c8c4)}continue}
    if(t<.34)plant([x,z],4+rfH(bi,kk)*3,2.6+rfH(bi,kk+.4)*1.5,.7,1+(rfH(bi,kk+.8)*2|0),kk);
    else if(t<.56)plant([x,z],7+rfH(bi,kk)*3,6+rfH(bi,kk+.4)*3,.35,rfH(bi,kk+.9)<.5?1:0,kk);
    else if(t<.68){for(const[pu,pv]of[[-2,-1.6],[2,-1.6],[2,1.6],[-2,1.6]]){L.box.push(rfM(x+pu*c-pv*s2,y,z+pu*s2+pv*c,-ang,.22,2.7,.22));L.boxC.push(0xf0ece4)}for(let k=0;k<7;k++){const pu=-2.3+k*.77;L.box.push(rfM(x+pu*c,y+2.7,z+pu*s2,-ang,.14,.18,4));L.boxC.push(0x7a5638)}
     for(const pv of[-1,1]){L.box.push(rfM(x-s2*pv*.7,y,z+c*pv*.7,-ang,1.9,.42,.7));L.boxC.push(0xf4f2ec)}}
    else if(t<.8){for(let j=0;j<3;j++){const xx=x+c*(j-1)*1.7,zz=z+s2*(j-1)*1.7;L.ac.push(rfM(xx,y,zz,-ang,1));L.ac.push(rfM(xx-s2*1.4,y,zz+c*1.4,-ang,1))}}}}
  else if(!heli&&h<45&&area>900){const n=Math.min(9,Math.floor(area/700));for(let k=0;k<n;k++){const q=tryPt(3.4,3.6,120+k);if(!q)break;const w=3+rfH(bi,k+.7)*3,d=2.6+rfH(bi,k+.9)*2;
    L.box.push(rfM(q[0],y,q[1],-ang,w,.7,d));L.boxC.push(0xd8d2c6);const c=Math.cos(ang),s2=Math.sin(ang),cn=[[-w/2+.2,-d/2+.2],[w/2-.2,-d/2+.2],[w/2-.2,d/2-.2],[-w/2+.2,d/2-.2]].map(([u,v])=>[q[0]+u*c-v*s2,q[1]+u*s2+v*c]);
    rfQuad(GR,[cn[0][0],y+.72,cn[0][1]],[cn[1][0],y+.72,cn[1][1]],[cn[2][0],y+.72,cn[2][1]],[cn[3][0],y+.72,cn[3][1]],[0,1,0],[1,1,1]);
    if(rfH(bi,k+1.3)<.75)L.palm.push(place(q[0],q[1],rfH(bi,k)*6.28,.6+rfH(bi,k+2)*.25,y+.7))}}
  // AC condensers in tidy rows
  const nac=Math.round(Math.max(1,Math.min(h>60?7:16,area/(h>60?110:55))));for(let k=0;k<nac;k++){const q=tryPt(.9,1.1,k);if(!q)break;const cnt=1+(rfH(bi,k+.3)*3|0),c=Math.cos(ang),s=Math.sin(ang);for(let j=0;j<cnt;j++){const x=q[0]+c*j*1.7,z=q[1]+s*j*1.7;if(!IN(x,z)||ED(x,z)<.9)break;L.ac.push(rfM(x,y,z,-ang,1))}}
  // water tanks on the low-rise blocks
  if(h<45){const nt=area>200?1+(r(17)*3|0):r(17)<.6?1:0;for(let k=0;k<nt;k++){const q=tryPt(1.1,1.2,40+k);if(q)L.tank.push(rfM(q[0],y,q[1],ang,1))}}
  // solar panels on villas and low blocks
  if(h<16&&area>60&&r(21)<.65){const q=tryPt(1.6,2.6,60);if(q){const c=Math.cos(ang),s=Math.sin(ang),n=2+(r(22)*4|0);for(let j=0;j<n;j++){const x=q[0]+c*(j-n/2)*1.1,z=q[1]+s*(j-n/2)*1.1;if(IN(x,z)&&ED(x,z)>.8)L.panel.push(rfM(x,y,z,-ang+Math.PI,1))}}}
  // masts and dishes
  if(h>24&&!heli){const nm=r(25)<.5?1:0;for(let k=0;k<nm;k++){const q=tryPt(1,.6,80+k);if(q)L.mast.push(rfM(q[0],y,q[1],r(26)*6.28,1,3+r(27)*5,1))}
   if(r(28)<.55){const q=tryPt(.8,.7,90);if(q)L.dish.push(rfM(q[0],y,q[1],r(29)*6.28,1))}}
  return heli};
 city.buildings.forEach((b,bi)=>{if(!rfWanted(b))return;const h=Math.max(4,b.h),Y0=b.y0||0,y=h+Y0,rings=b.p.map((r,i)=>rfClean(r)).filter(r=>r.length>=3);if(!rings.length)return;
  const out=rings[0],area=Math.abs(rfA2(out))/2;if(area<25)return;const vi=rfVi(b,bi),wall=rfWall(vi),tcol=wall.map(v=>v*.96);
  const memC=[[.82,.79,.73],[.72,.69,.64],[.8,.72,.6],[.7,.69,.67]][Math.floor(rfH(bi,1)*4)];
  const base=h>9&&b.v!==5&&!b.noShop?5:0;
  // granite plinth where the building meets the pavement
  if(reg==='gulf'&&h>7){const pl=rfOff(out,-.22,false);const gc=[.2,.19,.18];rfBand(P,pl,Y0,Y0+.42,gc,false);rfStrip(P,pl,out,Y0+.42,[.32,.3,.28],1)}
  // podium canopy above the shopfronts, with downlights underneath
  if(reg==='gulf'&&base>0&&h>14&&rfH(bi,2)<.55&&rings.length===1){const cp=rfOff(out,-1.7,false);if(rfOkOff(out,cp,-1.7)){const cy=Y0+base-.05,cc=[.88,.88,.86];
    rfStrip(P,cp,out,cy+.32,cc,1);rfStrip(P,cp,out,cy,[.55,.55,.54],-1);rfBand(P,cp,cy,cy+.32,[.95,.95,.93],false);
    for(let i=0;i<out.length;i++){const a=out[i],c=out[(i+1)%out.length],La=Math.hypot(c[0]-a[0],c[1]-a[1]);const n=rfNorm(a,c,rfA2(out)>0);for(let s=1.6;s<La-1;s+=3.2){const t=s/La;L.down.push(rfM(a[0]+(c[0]-a[0])*t+n[0]*.9,cy-.01,a[1]+(c[1]-a[1])*t+n[2]*.9,0,.13))}}}}
  // the crown for tall towers
  let topRing=out,topY=y,ty=h>70?Math.floor(rfH(bi,4)*3):-1;const ph=h>70?(ty===2?2.6:1.25):h<10?.7:1.05;
  const ioP=top(rings,y,wall,bi,ty===1?.5:ph,memC);if(!ioP)return;const io=ioP[0];
  if(ty===0&&rings.length===1){// stepped setbacks that carry the facade up
   let cur=out,cy=y;const steps=Math.min(2,1+(Math.sqrt(area)>32?1:0));for(let k=0;k<steps;k++){const d=k===0?2.6:2.4,nr=rfOff(cur,d,false);if(!rfOkOff(cur,nr,d)||Math.abs(rfA2(nr))/2<90)break;const th=k===0?5+rfH(bi,6)*3:3.6+rfH(bi,7)*2;
    const G=TIER[vi]||(TIER[vi]=rfAcc());let s=0;const A2=rfA2(nr);for(let i=0;i<nr.length;i++){const a=nr[i],c=nr[(i+1)%nr.length],Lx=Math.hypot(c[0]-a[0],c[1]-a[1]);if(Lx<.05)continue;let n=rfNorm(a,c,A2>0);
     const v0=(cy-Y0-base)/13.6,v1=(cy+th-Y0-base)/13.6;const q=[[a[0],cy,a[1],s/12.8,v0],[c[0],cy,c[1],(s+Lx)/12.8,v0],[c[0],cy+th,c[1],(s+Lx)/12.8,v1],[a[0],cy+th,a[1],s/12.8,v1]];
     const e1=[q[1][0]-q[0][0],0,q[1][2]-q[0][2]];const cr=[e1[1]*1-e1[2]*0,e1[2]*0-e1[0]*1,0];const flip=(-e1[2]*n[0]+e1[0]*n[2])<0;const ord=flip?[0,2,1,0,3,2]:[0,1,2,0,2,3];
     for(const o of ord){const p=q[o];G.p.push(p[0],p[1],p[2]);G.n.push(n[0],0,n[2]);G.u.push(p[3],p[4]);G.c.push(...tcol)}s+=Lx}
    cy+=th;cur=nr;const ni=top([nr],cy,wall,bi,1.1,memC);if(!ni)break}
   topRing=cur;topY=cy}
  if(ty===1){// open crown of metal fins with a lit band on top
   const fh=5+rfH(bi,8)*5,A2=rfA2(out);for(let i=0;i<out.length;i++){const a=out[i],c=out[(i+1)%out.length],La=Math.hypot(c[0]-a[0],c[1]-a[1]);if(La<.5)continue;const n=rfNorm(a,c,A2>0),rot=Math.atan2(c[0]-a[0],c[1]-a[1]);
    const nf=Math.max(1,Math.round(La/3.2));for(let k=0;k<=nf;k++){if(k===nf&&i!==out.length-1&&false)continue;const t=k/nf;L.fin.push(rfM(a[0]+(c[0]-a[0])*t-n[0]*.25,y,a[1]+(c[1]-a[1])*t-n[2]*.25,rot,1.1,fh+.5,.28))}}
   const lr=rfOff(out,-.05,false),ir=rfOff(out,.8,false);if(rfOkOff(out,ir,.8)){const yt=y+.5+fh;rfBand(P,lr,yt,yt+.45,[.85,.87,.88],false);rfStrip(P,lr,ir,yt+.45,[.8,.82,.84],1);rfStrip(P,lr,ir,yt,[.5,.52,.54],-1);rfBand(P,ir,yt,yt+.45,[.7,.72,.74],false,-1);
    const ledc=[[.75,.88,1],[1,.85,.6],[.85,.75,1],[1,1,1]][Math.floor(rfH(bi,10)*4)];rfBand(LED,rfOff(out,-.08,false),yt-.5,yt+.38,ledc,false);rfBand(LED,rfOff(out,-.3,false),y+1.0,y+1.5,ledc.map(v=>v*.8),false)}
   topY=y+.5+fh}
  if(ty===2){// tall parapet crown with a lit edge
   const ledc=[[.75,.88,1],[1,.85,.6],[1,1,1]][Math.floor(rfH(bi,11)*3)];rfBand(LED,rfOff(out,-.18,false),y+ph-.55,y+ph+.1,ledc,false);rfBand(LED,rfOff(out,-.04,false),y-.9,y-.3,ledc.map(v=>v*.7),false);topY=y+ph}
  // roof kit on the top surface
  const tArea=Math.abs(rfA2(topRing))/2,tIn=topRing===out?io:rfOff(topRing,.38,false),tP=topRing===out?ioP:[tIn];const yk=topRing===out?y+.02:topY+.02;
  const heli=kit(tP,ty===1?y+.02:yk,b,bi,h,ty===1?area:tArea);
  // aircraft warning lights on the tall ones
  if(h>70){const tr=topRing,idx=[0,Math.floor(tr.length/2)];if(tr.length>5)idx.push(Math.floor(tr.length/4),Math.floor(tr.length*3/4));for(const i of idx){const q=tr[i];L.warn.push(rfM(q[0],topY+(ty===1?.7:ph+.45),q[1],0,.5))}
   if(h>150&&!heli&&rfH(bi,12)<.7){const C=centroid(tIn);if(inRing(C[0],C[1],tIn)){const mh=10+rfH(bi,13)*16;L.mast.push(rfM(C[0],yk,C[1],0,2.4,mh,2.4));L.warn.push(rfM(C[0],yk+mh+.3,C[1],0,.6))}}}
 });
 const pm=rfMesh(P,M.plaster);rfMesh(MEM,M.membrane,false);
 const lm=rfMesh(LED,M.led,false);if(lm)lm.onBeforeRender=()=>{M.led.color.setScalar(night?4:.42)};
 rfMesh(POOL,MATS.pool,false);rfMesh(GR,MATS.grass,false);
 if(L.palm.length){const pp=MATS.palm;rfInst(pp.trunk,pp.trunkMat,L.palm);rfInst(pp.crown,pp.crownMat,L.palm)}
 for(const vi in TIER)rfMesh(TIER[vi],MATS.facades[vi]);
 rfInst(M.g.ac,M.kit,L.ac);rfInst(M.g.tank,M.kit,L.tank);rfInst(M.g.mast,M.kit,L.mast,false);rfInst(M.g.dish,M.kit,L.dish);rfInst(M.g.panel,M.solar,L.panel);rfInst(M.g.pad,M.kit,L.pad);rfInst(M.g.heliTop,M.heli,L.heli,false);rfInst(M.g.fin,M.fin,L.fin);
 const bx=rfInst(M.g.box,M.kit,L.box);if(bx){const C=new THREE.Color();L.boxC.forEach((c,i)=>bx.setColorAt(i,C.set(c)))}
 const dk=rfInst(M.g.box,M.deck,L.deck);
 const wl=rfInst(M.g.bulb,M.warn,L.warn,false);if(wl)wl.onBeforeRender=()=>{const t=performance.now()/1000,on=(t%1.8)<.55;M.warn.color.setRGB(on?(night?9:3):(night?.5:.55),on?(night?.5:.2):.06,on?(night?.25:.1):.04)};
 const gl=rfInst(M.g.bulb,M.green,L.green,false);if(gl)gl.onBeforeRender=()=>{M.green.color.setRGB(night?.8:.35,night?4:.6,night?.6:.3)};
 const dl=rfInst(M.g.disc,M.down,L.down,false);if(dl)dl.onBeforeRender=()=>{M.down.color.setRGB(night?4:1.1,night?3.3:1.05,night?2.2:1)};
}
