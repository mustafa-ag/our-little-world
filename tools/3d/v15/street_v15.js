// ---------- v15 street level: palms, trees, kerbs, crossings, shrubs, furniture, contact shadows ----------
function stvCanvas(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return [c,c.getContext('2d')]}
function stvTex(c,srgb=true){const t=new THREE.CanvasTexture(c);if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t}
const stvR=(a,b)=>a+Math.random()*(b-a);
function stvMerge(list){const ng=list.map(g=>{const n=g.index?g.toNonIndexed():g;if(!n.attributes.normal)n.computeVertexNormals();if(!n.attributes.uv)n.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(n.attributes.position.count*2),2));return n});
 let N=0;for(const g of ng)N+=g.attributes.position.count;const P=new Float32Array(N*3),Nr=new Float32Array(N*3),U=new Float32Array(N*2);let o=0;
 for(const g of ng){P.set(g.attributes.position.array,o*3);Nr.set(g.attributes.normal.array,o*3);U.set(g.attributes.uv.array,o*2);o+=g.attributes.position.count}
 const m=new THREE.BufferGeometry();m.setAttribute('position',new THREE.BufferAttribute(P,3));m.setAttribute('normal',new THREE.BufferAttribute(Nr,3));m.setAttribute('uv',new THREE.BufferAttribute(U,2));return m}
function stvUV(g,u0,u1,v0,v1){const uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,u0+uv.getX(i)*(u1-u0),v0+uv.getY(i)*(v1-v0));return g}
// foliage shader: wind sway around a pivot, per-instance tint, height AO
function stvFoliage(m,o){const key='stv'+o.key;
 m.onBeforeCompile=sh=>{sh.uniforms.uWT=waterTime;
  sh.vertexShader=sh.vertexShader.replace('#include <common>',`#include <common>
uniform float uWT;varying float vIH;varying float vLY;float stvH(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}`)
   .replace('#include <begin_vertex>',`#include <begin_vertex>
#ifdef USE_INSTANCING
vec2 ip=instanceMatrix[3].xz;
#else
vec2 ip=vec2(0.);
#endif
vIH=stvH(floor(ip*4.)*.25);vLY=transformed.y;
{vec2 rc=transformed.xz-vec2(${o.cx.toFixed(2)},0.);float r=length(rc);float up=max(transformed.y-${o.py.toFixed(2)},0.);
 float ph=uWT*${o.sp.toFixed(2)}+vIH*6.28+ip.x*.05;float k=${o.amp.toFixed(3)}*(sin(ph)+.45*sin(ph*2.3+1.7));
 transformed.x+=k*(up*.22+r*.10);transformed.z+=k*.55*(up*.18+r*.07);
 transformed.y+=${o.amp.toFixed(3)}*.9*sin(uWT*3.3+r*1.9+vIH*9.)*r*.08;}`);
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying float vIH;varying float vLY;')
   .replace('#include <color_fragment>',`#include <color_fragment>
diffuseColor.rgb*=(${o.core?'vMapUv.x<.5?.68:1.':'1.'})*mix(vec3(${o.ta}),vec3(${o.tb}),vIH)*mix(${o.ao0.toFixed(2)},1.06,smoothstep(${o.ay0.toFixed(2)},${o.ay1.toFixed(2)},vLY));`)};
 m.customProgramCacheKey=()=>key;return m}

// ---------- palm: date-palm trunk with leaf scars, three layers of V-folded fronds, boot and dates ----------
function palmV15(){
 const [bc,b]=stvCanvas(128,512);b.fillStyle='#7d6a56';b.fillRect(0,0,128,512);
 for(let y=-16;y<528;y+=14){const ox=((y/14)|0)%2?16:0;for(let x=-32;x<160;x+=32){
  b.fillStyle=`hsl(${28+Math.random()*10},${12+Math.random()*10}%,${32+Math.random()*14}%)`;b.beginPath();b.moveTo(x+ox,y);b.lineTo(x+ox+16,y+9);b.lineTo(x+ox,y+19);b.lineTo(x+ox-16,y+9);b.closePath();b.fill();
  b.strokeStyle='rgba(38,28,18,.42)';b.lineWidth=1.6;b.stroke();b.fillStyle='rgba(215,190,150,.18)';b.fillRect(x+ox-10,y+4,20,2)}}
 for(let i=0;i<500;i++){b.fillStyle=`rgba(${Math.random()<.5?'35,24,14':'210,185,150'},${.08+Math.random()*.14})`;b.fillRect(Math.random()*128,Math.random()*512,1+Math.random()*2,4+Math.random()*16)}
 const bt=stvTex(bc);bt.wrapS=bt.wrapT=THREE.RepeatWrapping;bt.repeat.set(3,3.6);
 const trunk=new THREE.CylinderGeometry(.18,.26,8,12,32,true);trunk.translate(0,4,0);
 {const p=trunk.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i),f=(1+.55*Math.exp(-y*2.4))*(1+.16*THREE.MathUtils.smoothstep(y,7.2,8));p.setX(i,p.getX(i)*f+.06*y*y/8);p.setZ(i,p.getZ(i)*f)}trunk.computeVertexNormals()}
 // frond texture: rows 0..256 hold one frond (centre row 128), rows 264..320 hold solid patches (boot, dates)
 const [lc,l]=stvCanvas(1024,320);l.clearRect(0,0,1024,320);
 const N=120;for(let i=0;i<N;i++){const t=i/N,x=24+t*980,len=Math.pow(Math.sin(Math.PI*Math.min(t*1.12,1)),.6)*104+6;
  for(const s of[-1,1]){const h=86+Math.random()*24,sat=34+Math.random()*20,li=20+Math.random()*14+t*6;l.fillStyle=`hsl(${h},${sat}%,${li}%)`;
   const tx=x+len*.62,ty=128+s*len;l.beginPath();l.moveTo(x-3,128);l.quadraticCurveTo(x+len*.25,128+s*len*.55,tx,ty);l.quadraticCurveTo(x+len*.3,128+s*len*.5,x+5,128);l.closePath();l.fill();
   l.strokeStyle=`hsla(${h+6},${sat}%,${li+16}%,.55)`;l.lineWidth=1;l.beginPath();l.moveTo(x+1,128);l.quadraticCurveTo(x+len*.27,128+s*len*.52,tx,ty);l.stroke()}}
 const rg=l.createLinearGradient(0,0,1024,0);rg.addColorStop(0,'#9a8c52');rg.addColorStop(1,'#6f7c3c');l.fillStyle=rg;l.beginPath();l.moveTo(0,122);l.lineTo(1024,127);l.lineTo(1024,129);l.lineTo(0,134);l.closePath();l.fill();
 l.fillStyle='#5b4330';l.fillRect(0,264,256,56);for(let i=0;i<260;i++){l.fillStyle=`rgba(${Math.random()<.5?'30,20,12':'150,120,80'},.35)`;l.fillRect(Math.random()*256,264+Math.random()*56,2+Math.random()*4,1+Math.random()*3)}
 l.fillStyle='#9a5a22';l.fillRect(256,264,256,56);for(let i=0;i<200;i++){l.fillStyle=Math.random()<.5?'#b8742c':'#6e3a14';l.beginPath();l.arc(256+Math.random()*256,264+Math.random()*56,2+Math.random()*3,0,7);l.fill()}
 const lt=stvTex(lc);lt.generateMipmaps=true;
 const geos=[],V0=1-256/320,F=(g)=>stvUV(g,0,1,V0,1);
 const layers=[{n:7,L:[3.1,3.7],lift:1.15,droop:.30,roll:.25},{n:10,L:[3.8,4.5],lift:.6,droop:.2,roll:.15},{n:9,L:[4.3,5.1],lift:.22,droop:.17,roll:.1}];
 layers.forEach((ly,li)=>{for(let k=0;k<ly.n;k++){const L=stvR(...ly.L),W=1.9,g=new THREE.PlaneGeometry(L,W,10,2);g.translate(L/2,0,0);F(g);g.rotateX(-Math.PI/2);
  const q=g.attributes.position,lift=ly.lift*stvR(.85,1.15),droop=ly.droop*stvR(.85,1.2);
  for(let i=0;i<q.count;i++){const x=q.getX(i),z=q.getZ(i),t=x/L;q.setY(i,lift*x-droop*x*x+.32*Math.abs(z)/(W/2)*Math.sin(Math.PI*Math.min(t*1.3,1))*(1-t*.4))}
  g.computeVertexNormals();g.rotateX((k%2?1:-1)*ly.roll*stvR(.5,1));g.rotateY((k+li*.37)/ly.n*Math.PI*2+stvR(-.18,.18));g.translate(0,-li*.18,0);geos.push(g)}});
 // soft foliage normals: bend toward up so the crown reads as a lit volume
 for(const g of geos){const n=g.attributes.normal;for(let i=0;i<n.count;i++){const v=new THREE.Vector3(n.getX(i),n.getY(i),n.getZ(i));if(v.y<0)v.negate();v.y+=.7;v.normalize();n.setXYZ(i,v.x,v.y,v.z)}}
 const boot=new THREE.CylinderGeometry(.44,.25,1.1,12,2,true);boot.translate(0,-.35,0);stvUV(boot,0,.25,0,.17);geos.push(boot);
 for(let k=0;k<2;k++){const d=new THREE.IcosahedronGeometry(.14,0);d.scale(1,1.8,1);const a=k*2.1+.4;d.translate(Math.cos(a)*.42,-.7,Math.sin(a)*.42);stvUV(d,.26,.49,.01,.16);geos.push(d)}
 const crown=stvMerge(geos);crown.translate(.06*8,8,0);
 const trunkMat=new THREE.MeshStandardMaterial({map:bt,bumpMap:bt,bumpScale:2.5,roughness:.95});
 const crownMat=stvFoliage(new THREE.MeshStandardMaterial({map:lt,alphaTest:.5,side:THREE.DoubleSide,roughness:.72,envMapIntensity:.7}),{key:'palm',cx:.48,py:7.6,sp:1.25,amp:.05,ta:'.9,1.,.86',tb:'1.1,1.02,.78',ao0:.62,ay0:6.8,ay1:8.9});
 return {trunk,crown,trunkMat,crownMat}}

// ---------- broadleaf: branching trunk, clumped canopy volume + a shell of leaf-cluster cards ----------
function stvLeafTex(flowers){const [c,x]=stvCanvas(512,256);
 const leaf=(px,py,a,s,col)=>{x.save();x.translate(px,py);x.rotate(a);x.fillStyle=col;x.beginPath();x.ellipse(0,0,s,s*.46,0,0,7);x.fill();x.strokeStyle='rgba(255,255,220,.12)';x.lineWidth=1;x.beginPath();x.moveTo(-s,0);x.lineTo(s,0);x.stroke();x.restore()};
 const gc=()=>`hsl(${88+Math.random()*28},${32+Math.random()*24}%,${16+Math.random()*26}%)`;
 x.save();x.beginPath();x.rect(0,0,256,256);x.clip();x.fillStyle='#2c4622';x.fillRect(0,0,256,256);const gu=()=>`hsl(${96+Math.random()*16},${36+Math.random()*14}%,${22+Math.random()*12}%)`;for(let i=0;i<2600;i++)leaf(Math.random()*256,Math.random()*256,Math.random()*6.3,4+Math.random()*6,gu());
 if(flowers)for(let i=0;i<260;i++){x.fillStyle=`hsl(${318+Math.random()*24},${70+Math.random()*20}%,${48+Math.random()*16}%)`;x.beginPath();x.arc(Math.random()*256,Math.random()*256,2.5+Math.random()*3.5,0,7);x.fill()}x.restore();
 for(let i=0;i<620;i++){const a=Math.random()*6.3,r=Math.sqrt(Math.random())*108;leaf(384+Math.cos(a)*r,128+Math.sin(a)*r,Math.random()*6.3,6+Math.random()*8,gc())}
 if(flowers)for(let i=0;i<140;i++){const a=Math.random()*6.3,r=Math.sqrt(Math.random())*100;x.fillStyle=`hsl(${318+Math.random()*24},${72+Math.random()*20}%,${50+Math.random()*16}%)`;x.beginPath();x.arc(384+Math.cos(a)*r,128+Math.sin(a)*r,3+Math.random()*3.5,0,7);x.fill()}
 return stvTex(c)}
function stvCanopy(blobs,C,cards,cardS){const geos=[];
 for(const bl of blobs){const g=new THREE.IcosahedronGeometry(bl.r,1);const p=g.attributes.position,n=g.attributes.normal,uv=g.attributes.uv;
  for(let i=0;i<p.count;i++){const X=p.getX(i),Y=p.getY(i),Z=p.getZ(i),f=1+.16*Math.sin(X*3.1+Y*1.7+bl.x)*Math.cos(Z*2.3+X*.7+bl.z);p.setXYZ(i,X*f+bl.x,Y*f*.85+bl.y,Z*f+bl.z)}
  for(let i=0;i<p.count;i+=3){const ou=stvR(.04,.3),ov=stvR(.08,.72);const cx=(p.getX(i)+p.getX(i+1)+p.getX(i+2))/3,cy=(p.getY(i)+p.getY(i+1)+p.getY(i+2))/3,cz=(p.getZ(i)+p.getZ(i+1)+p.getZ(i+2))/3;
   for(let k=0;k<3;k++){const j=i+k;uv.setXY(j,ou+((p.getX(j)-cx)+(p.getZ(j)-cz)*.6)*.22,ov+(p.getY(j)-cy)*.4)}}
  for(let i=0;i<p.count;i++){const v=new THREE.Vector3(p.getX(i)-C[0],(p.getY(i)-C[1])*1.3,p.getZ(i)-C[2]).normalize();v.y+=.25;v.normalize();n.setXYZ(i,v.x,v.y,v.z)}
  geos.push(g)}
 for(let k=0;k<cards;k++){const bl=blobs[(Math.random()*blobs.length)|0];const d=new THREE.Vector3(stvR(-1,1),stvR(-.55,1),stvR(-1,1)).normalize();const s=cardS*stvR(.75,1.25);
  const g=new THREE.PlaneGeometry(s,s);stvUV(g,.5,1,0,1);const q=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,0,1),new THREE.Vector3(d.x+stvR(-.5,.5),d.y+stvR(-.5,.5),d.z+stvR(-.5,.5)).normalize());
  g.applyQuaternion(q);g.rotateY(0);const pos=new THREE.Vector3(bl.x,bl.y,bl.z).addScaledVector(d,bl.r*stvR(.92,1.18));g.translate(pos.x,pos.y,pos.z);
  const n=g.attributes.normal;const v=pos.clone().sub(new THREE.Vector3(...C)).normalize();v.y+=.35;v.normalize();for(let i=0;i<n.count;i++)n.setXYZ(i,v.x,v.y,v.z);geos.push(g)}
 return stvMerge(geos)}
function treeV15(){
 const [bc,b]=stvCanvas(64,256);b.fillStyle='#5d4c3e';b.fillRect(0,0,64,256);for(let i=0;i<420;i++){b.fillStyle=`rgba(${Math.random()<.55?'30,22,16':'150,135,115'},${.15+Math.random()*.25})`;b.fillRect(Math.random()*64,Math.random()*256,1+Math.random()*3,6+Math.random()*22)}
 const bt=stvTex(bc);bt.wrapS=bt.wrapT=THREE.RepeatWrapping;bt.repeat.set(1,2);
 const parts=[];const tr=new THREE.CylinderGeometry(.15,.27,4.4,9,6,true);tr.translate(0,2.2,0);{const p=tr.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i),f=1+.45*Math.exp(-y*3);p.setX(i,p.getX(i)*f+Math.sin(y*1.3)*.06);p.setZ(i,p.getZ(i)*f)}}parts.push(tr);
 for(let k=0;k<4;k++){const br=new THREE.CylinderGeometry(.04,.1,2.2,6,1,true);br.translate(0,1.1,0);br.rotateZ(.75+Math.random()*.3);br.rotateY(k*1.6+Math.random()*.5);br.translate(0,2.6+k*.35,0);parts.push(br)}
 const trunk=stvMerge(parts);
 const C=[0,5.3,0],blobs=[];for(let i=0;i<9;i++){const a=i/9*6.28+Math.random()*.5,r=i===0?0:stvR(1,2.2);blobs.push({x:Math.cos(a)*r,y:C[1]+stvR(-.8,1.2)+(i===0?.6:0),z:Math.sin(a)*r,r:stvR(1.15,1.75)})}
 for(const b of blobs)b.r*=.88;const crown=stvCanopy(blobs,C,230,1.6);
 const t=stvLeafTex(false);
 const crownMat=stvFoliage(new THREE.MeshStandardMaterial({map:t,alphaTest:.45,side:THREE.DoubleSide,roughness:.85,envMapIntensity:.6}),{key:'tree',core:1,cx:0,py:3.4,sp:1.1,amp:.035,ta:'.86,.96,.8',tb:'1.12,1.06,.84',ao0:.5,ay0:3.6,ay1:7.2});
 return {trunk,crown,trunkMat:new THREE.MeshStandardMaterial({map:bt,bumpMap:bt,bumpScale:3,roughness:.95,color:0xd8d0c8}),crownMat}}

// ---------- materials touched once at setup ----------
function streetMatsV15(){
 const g=MATS.grass,pc=g.onBeforeCompile,pk=g.customProgramCacheKey;
 g.onBeforeCompile=(sh,r)=>{pc(sh,r);sh.uniforms.uStripe=STV.stripeU;sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nuniform float uStripe;')
  .replace('#include <color_fragment>',`#include <color_fragment>
{vec2 w=vWPos.xz;float n1=texture(uNoise,w/38.).r,n2=texture(uNoise,w/9.+.3).b;
 diffuseColor.rgb*=mix(vec3(.86,.95,.82),vec3(1.1,1.04,.8),smoothstep(.35,.7,n1))*mix(.9,1.08,n2);
 float st=step(.5,fract((w.x*.8+w.y*.6)/7.));diffuseColor.rgb*=mix(1.,mix(.9,1.1,st),uStripe);}`)};
 g.customProgramCacheKey=()=>pk()+'stv';
 MATS.kerb=mat('concrete_floor_02',1,{color:0xffffff,vertexColors:true,roughness:.85,side:THREE.DoubleSide});
 MATS.lineW=new THREE.MeshStandardMaterial({color:0xe8e6e0,roughness:.55,polygonOffset:true,polygonOffsetFactor:-6,polygonOffsetUnits:-6,side:THREE.DoubleSide});
 MATS.lineY=new THREE.MeshStandardMaterial({color:0xe0b43a,roughness:.55,polygonOffset:true,polygonOffsetFactor:-6,polygonOffsetUnits:-6});
 const [ac,a]=stvCanvas(64,64);const rg=a.createRadialGradient(32,32,0,32,32,32);rg.addColorStop(0,'rgba(0,0,0,.85)');rg.addColorStop(.45,'rgba(0,0,0,.45)');rg.addColorStop(1,'rgba(0,0,0,0)');a.fillStyle=rg;a.fillRect(0,0,64,64);
 MATS.aoBlob=new THREE.MeshBasicMaterial({map:stvTex(ac),transparent:true,depthWrite:false,opacity:.5,polygonOffset:true,polygonOffsetFactor:-8,polygonOffsetUnits:-8,fog:true});
 MATS.wood=new THREE.MeshStandardMaterial({color:0x9a6a44,roughness:.7});MATS.ironD=new THREE.MeshStandardMaterial({color:0x26292d,roughness:.45,metalness:.6});
 MATS.steel=new THREE.MeshStandardMaterial({color:0xc4c8cc,roughness:.28,metalness:1});MATS.planter=antiTile(mat('concrete_floor_02',1/2,{color:0xe6dccb}),{macro:8,amt:.2});
 MATS.binG=new THREE.MeshStandardMaterial({color:0x2c3e33,roughness:.5,metalness:.4});
 MATS.shrubG=stvFoliage(new THREE.MeshStandardMaterial({map:stvLeafTex(false),alphaTest:.45,side:THREE.DoubleSide,roughness:.85}),{key:'shrubG',core:1,cx:0,py:.2,sp:1.6,amp:.03,ta:'.85,.95,.8',tb:'1.08,1.05,.85',ao0:.55,ay0:.1,ay1:1.1});
 MATS.shrubF=stvFoliage(new THREE.MeshStandardMaterial({map:stvLeafTex(true),alphaTest:.45,side:THREE.DoubleSide,roughness:.8}),{key:'shrubF',core:1,cx:0,py:.2,sp:1.6,amp:.03,ta:'.95,.95,.95',tb:'1.05,1.,1.05',ao0:.55,ay0:.1,ay1:1.1});
 const bl=[];for(let i=0;i<5;i++){const a=i/5*6.28;bl.push({x:i?Math.cos(a)*.42:0,y:i?.5:.7,z:i?Math.sin(a)*.42:0,r:stvR(.38,.55)})}
 STV.shrubGeo=stvCanopy(bl,[0,.5,0],22,.55);
 const hb=[];for(let i=0;i<5;i++)hb.push({x:-.8+i*.4,y:.42,z:stvR(-.05,.05),r:stvR(.36,.46)});STV.hedgeGeo=stvCanopy(hb,[0,.4,0],26,.5);
 // bench: wood slats on a cast-iron frame
 const wd=[],fr=[];for(let i=0;i<3;i++){const s=new THREE.BoxGeometry(1.8,.04,.11);s.translate(0,.45,-.14+i*.14);wd.push(s)}for(let i=0;i<2;i++){const s=new THREE.BoxGeometry(1.8,.1,.035);s.rotateX(-.25);s.translate(0,.62+i*.16,-.27-i*.04);wd.push(s)}
 for(const sx of[-.78,.78]){const l=new THREE.BoxGeometry(.05,.45,.05);l.translate(sx,.225,.15);fr.push(l);const l2=new THREE.BoxGeometry(.05,.85,.05);l2.rotateX(-.2);l2.translate(sx,.42,-.25);fr.push(l2);const ar=new THREE.BoxGeometry(.05,.04,.5);ar.translate(sx,.66,-.03);fr.push(ar)}
 STV.benchW=stvMerge(wd);STV.benchF=stvMerge(fr);
 const bin=new THREE.CylinderGeometry(.25,.22,.85,14,1,false);bin.translate(0,.425,0);const lid=new THREE.CylinderGeometry(.27,.27,.06,14);lid.translate(0,.88,0);STV.bin=stvMerge([bin,lid]);
 const bo=new THREE.CylinderGeometry(.085,.1,.85,12);bo.translate(0,.425,0);const cap=new THREE.SphereGeometry(.085,12,6,0,6.29,0,1.6);cap.translate(0,.85,0);STV.bollard=stvMerge([bo,cap]);
 const pl=new THREE.BoxGeometry(2.4,.5,1);pl.translate(0,.25,0);const rim=new THREE.BoxGeometry(2.5,.06,1.1);rim.translate(0,.5,0);STV.planter=stvMerge([pl,rim]);
 const rc=new THREE.CylinderGeometry(1.1,1.15,.45,24,1,false);rc.translate(0,.225,0);const soil=new THREE.CircleGeometry(.98,24).rotateX(-Math.PI/2);soil.translate(0,.4,0);STV.rplanter=stvMerge([rc]);
 STV.blob=new THREE.PlaneGeometry(1,1).rotateX(-Math.PI/2)}
const STV={stripeU:{value:1}};

// ---------- per place ----------
function stvRingEdges(ring,inside,fn){for(let i=0;i<ring.length;i++){const a=ring[i],b=ring[(i+1)%ring.length],dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz);if(L<.05)continue;
 let nx=dz/L,nz=-dx/L;const mx=(a[0]+b[0])/2,mz=(a[1]+b[1])/2;if(inside(mx+nx*.25,mz+nz*.25)){nx=-nx;nz=-nz}fn(a,b,L,nx,nz)}}
function streetV15(city,palms,lamps){
 const P=PLACES[LOC]||{},reg=P.region||'gulf',gulf=reg==='gulf',hilly=['edinburgh_oldtown','amman','edinburgh_dean'].includes(LOC);
 const generic=!P.crafted,lawnOK=generic||['oadby','wm','we','fra','hw'].includes(P.crafted);
 MATS.paving.color.set(gulf?0xfbe4c2:reg==='levant'?0xeadcc4:reg==='eu'?0xd9d0c2:0xc8c5bf);MATS.asphalt.color.set(gulf?0x8a8a8a:0x7a7a7e);
 STV.stripeU.value=lawnOK&&LOC!=='abudhabi_yas'?1:0;
 const blobs=[];const addBlob=(x,z,s,y=.05)=>blobs.push(new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion(),new THREE.Vector3(s,1,s)));
 const solid=(x,z,hx,hz,yaw,h=1)=>{const c=Math.cos(yaw),s=Math.sin(yaw),r=[[-hx,-hz],[hx,-hz],[hx,hz],[-hx,hz]].map(([u,v])=>[x+u*c+v*s,z-u*s+v*c]);blds.push({r,bb:bboxOf(r),h})};
 if(!hilly){
  // 1. kerbs + edge lines along every road outline
  const K={p:[],u:[],c:[]},EL={p:[]},kc=gulf?[.86,.84,.8]:[.66,.66,.64];
  const quad=(o,A,B,C,D,uv,col)=>{o.p.push(...A,...B,...C,...A,...C,...D);if(uv)o.u.push(uv[0],uv[1],uv[2],uv[1],uv[2],uv[3],uv[0],uv[1],uv[2],uv[3],uv[0],uv[3]);if(col)for(let i=0;i<6;i++)o.c.push(...col)};
  const KH=.15,KW=.3,y0=.02;
  for(const poly of city.roads){const ins=(x,z)=>inPoly(x,z,poly);for(const ring of poly)stvRingEdges(ring,ins,(a,b,L,nx,nz)=>{
   const n=Math.max(1,Math.round(L/1.2));for(let k=0;k<n;k++){const t0=k/n,t1=(k+1)/n,ax=a[0]+(b[0]-a[0])*t0,az=a[1]+(b[1]-a[1])*t0,bx=a[0]+(b[0]-a[0])*t1,bz=a[1]+(b[1]-a[1])*t1;
    const sh=.92+((k*7+((ax*3)|0))%5)*.03,col=[kc[0]*sh,kc[1]*sh,kc[2]*sh];
    const A0=[ax,y0,az],B0=[bx,y0,bz],A1=[ax,KH,az],B1=[bx,KH,bz],A2=[ax+nx*KW,KH,az+nz*KW],B2=[bx+nx*KW,KH,bz+nz*KW],A3=[ax+nx*KW,0,az+nz*KW],B3=[bx+nx*KW,0,bz+nz*KW];
    // road-facing face, top, pavement-facing face (winding chosen so normals point outward from the stone)
    quad(K,A0,A1,B1,B0,[0,0,1,.3],col);quad(K,A1,A2,B2,B1,[0,0,1,.3],col);quad(K,A2,A3,B3,B2,[0,0,1,.3],col)}
   if(gulf&&L>.8&&ins((a[0]+b[0])/2-nx*6.5,(a[1]+b[1])/2-nz*6.5)){const o=.45,w=.13,ix=-nx,iz=-nz;const A=[a[0]+ix*o,.032,a[1]+iz*o],B=[b[0]+ix*o,.032,b[1]+iz*o],C=[b[0]+ix*(o+w),.032,b[1]+iz*(o+w)],D=[a[0]+ix*(o+w),.032,a[1]+iz*(o+w)];quad(EL,A,B,C,D)}})}
  const mk=(o,m,cols)=>{if(!o.p.length)return;const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(o.p,3));if(o.u&&o.u.length)g.setAttribute('uv',new THREE.Float32BufferAttribute(o.u,2));if(cols)g.setAttribute('color',new THREE.Float32BufferAttribute(o.c,3));
   g.computeVertexNormals();const me=new THREE.Mesh(g,m);me.receiveShadow=true;me.castShadow=false;cityGroup.add(me);return me};
  mk(K,MATS.kerb,true);mk(EL,MATS.lineW,false);
  // 2. zebra crossings + bollards where three or more roads meet
  const deg=new Map(),key=(p)=>Math.round(p[0])+','+Math.round(p[1]);
  for(const r of city.roadLines)for(let i=0;i<r.p.length;i++){const k=key(r.p[i]),e=deg.get(k)||{n:0,w:0,p:r.p[i]};e.n+=(i===0||i===r.p.length-1)?1:2;e.w=Math.max(e.w,r.w);deg.set(k,e)}
  const zeb=[],bols=[],done=[];
  for(const r of city.roadLines){if(r.w<6)continue;for(const end of[0,1]){const pts=end?r.p.slice().reverse():r.p;const e=deg.get(key(pts[0]));if(!e||e.n<3)continue;
   const a=pts[0],b=pts[1],dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz),D=e.w/2+2.6;if(L<D+3)continue;const ux=dx/L,uz=dz/L,cx=a[0]+ux*D,cz=a[1]+uz*D;
   if(done.some(q=>Math.hypot(q[0]-cx,q[1]-cz)<5))continue;done.push([cx,cz]);if(!inRoad(cx,cz))continue;
   const nx=uz,nz=-ux,yaw=Math.atan2(ux,uz);for(let s=-r.w/2+.8;s<=r.w/2-.6;s+=1.05){const x=cx+nx*s,z=cz+nz*s;if(inRoad(x,z))zeb.push(place(x,z,yaw,1,.034))}
   for(const side of[-1,1])for(const f of[-1.9,1.9]){const x=cx+nx*side*(r.w/2+.55)+ux*f,z=cz+nz*side*(r.w/2+.55)+uz*f;if(onLand(x,z)&&!inRoad(x,z)&&!inBuilding(x,z,.4)){bols.push(place(x,z,0,1));addBlob(x,z,.5)}}}}
  if(zeb.length)instances(new THREE.BoxGeometry(.5,.012,3.2),MATS.lineW,zeb,false);
  if(bols.length){const m=gulf?MATS.steel:MATS.ironD;keepGeo(instances(STV.bollard,m,bols))}
 }
 // 3. contact shadows under street trees, palms and lamps
 if(!hilly){for(const p of palms){const e=new THREE.Vector3(),q=new THREE.Quaternion(),s=new THREE.Vector3();p.decompose(e,q,s);addBlob(e.x,e.z,(gulf?2.4:4.6)*s.x)}
  for(const p of lamps){const e=new THREE.Vector3().setFromMatrixPosition(p);addBlob(e.x,e.z,.9)}}
 // 4. planters with shrubs between palms on the big roads, benches and bins along the promenades (generic places)
 const pls=[],shG=[],shF=[],hed=[],bW=[],bins=[],trees=[];
 if(generic&&!hilly){
  for(const r of city.roadLines){if(r.w<8)continue;const pts=r.p;for(let i=0;i<pts.length-1;i++){const a=pts[i],b=pts[i+1],dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz);if(L<12)continue;const ux=dx/L,uz=dz/L,nx=uz,nz=-ux,yaw=Math.atan2(ux,uz);
   for(let s=8;s<L-4;s+=16)for(const side of[-1,1]){if(rnd()<.35)continue;const off=r.w/2+2.8,x=a[0]+ux*s+nx*off*side,z=a[1]+uz*s+nz*off*side;if(!okSpot(x,z,1.8))continue;
    const rot=yaw+Math.PI/2;pls.push(place(x,z,rot,1));solid(x,z,1.25,.55,rot,.6);addBlob(x,z,3);
    for(const f of[-.7,0,.7]){const m=new THREE.Matrix4().compose(new THREE.Vector3(x+Math.cos(rot)*f,.5,z-Math.sin(rot)*f),new THREE.Quaternion().setFromAxisAngle(UP,rnd()*6.28),new THREE.Vector3(1,1,1).multiplyScalar(.75+rnd()*.25));(rnd()<.45?shF:shG).push(m)}}}}
  let acc=0;for(const fl of city.footLines)for(let i=0;i<fl.length-1;i++){const a=fl[i],b=fl[i+1],dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz);acc+=L;if(L<2.5||acc<22)continue;acc=0;
   const ux=dx/L,uz=dz/L,mx=(a[0]+b[0])/2,mz=(a[1]+b[1])/2;for(const side of[1,-1]){const x=mx+uz*side*1.7,z=mz-ux*side*1.7;if(!okSpot(x,z,1.2))continue;
    const face=Math.atan2(-(uz*side),-(-ux*side));bW.push(place(x,z,face,1));solid(x,z,.95,.35,face,.8);addBlob(x,z,2.2);
    const bx=x+ux*1.6,bz=z+uz*1.6;if(rnd()<.6&&okSpot(bx,bz,.5)){bins.push(place(bx,bz,0,1));addBlob(bx,bz,.8)}break}}}
 // 4b. open paved plazas: palms in round planters, back-to-back benches, extra lamps, shrub clusters
 const plz=[],rp=[],xl=[];
 if(generic&&!hilly){const sp=city.spawn,G=13;let n=0;
  for(let gx=-400;gx<=400;gx+=G)for(let gz=-400;gz<=400;gz+=G){if(n>260)break;const x=sp[0]+gx+stvR(-4,4),z=sp[1]+gz+stvR(-4,4);if(Math.hypot(gx,gz)>400||rnd()<.45)continue;
   if(!okSpot(x,z,5))continue;let bad=false;for(let j=0;j<8&&!bad;j++){const an=j/8*6.28;if(inRoad(x+Math.cos(an)*7,z+Math.sin(an)*7)||!onLand(x+Math.cos(an)*4,z+Math.sin(an)*4))bad=true}if(bad)continue;
   if(Math.hypot(x-sp[0],z-sp[1])<5)continue;n++;const k=rnd();
   if(k<.45){plz.push(place(x,z,rnd()*6.28,.9+rnd()*.3));rp.push(place(x,z,0,1));solid(x,z,1.2,1.2,0,.5);addBlob(x,z,3.6)}
   else if(k<.7){const yw=rnd()*6.28;for(const f of[-1,1]){const bx=x+Math.sin(yw)*.45*f,bz=z+Math.cos(yw)*.45*f;bW.push(place(bx,bz,yw+(f>0?0:Math.PI),1))}solid(x,z,1,1,yw,.8);addBlob(x,z,3);if(okSpot(x+2,z,.5)){bins.push(place(x+2,z,0,1));addBlob(x+2,z,.8)}}
   else if(k<.85){xl.push(place(x,z,0,1.25));addBlob(x,z,.9)}
   else for(let j=0;j<3;j++){const a=j*2.1+rnd(),r=.8;(rnd()<.5?shF:shG).push(new THREE.Matrix4().compose(new THREE.Vector3(x+Math.cos(a)*r,0,z+Math.sin(a)*r),new THREE.Quaternion().setFromAxisAngle(UP,rnd()*6.28),new THREE.Vector3(1,1,1).multiplyScalar(.9+rnd()*.5)));addBlob(x,z,3)}}
  if(plz.length){keepGeo(instances(MATS.palm.trunk,MATS.palm.trunkMat,plz));keepGeo(instances(MATS.palm.crown,MATS.palm.crownMat,plz));keepGeo(instances(STV.rplanter,MATS.planter,rp))}
  if(xl.length)instanceGLTF(ASSET.lamp,xl)}
 // 5. hedges and flowering shrubs along lawn edges, and trees scattered over open lawns
 if(lawnOK&&!hilly&&LOC!=='abudhabi_yas'){let cnt=0,tc=0;
  for(const poly of city.grass){const ins=(x,z)=>inPoly(x,z,poly);let area=0;const r0=poly[0];for(let i=0;i<r0.length;i++){const a=r0[i],b=r0[(i+1)%r0.length];area+=a[0]*b[1]-b[0]*a[1]}area=Math.abs(area)/2;
   stvRingEdges(poly[0],ins,(a,b,L,nx,nz)=>{for(let s=1.2;s<L-1;s+=2.2){if(cnt>1400||rnd()>(gulf?.3:.45))continue;const t=s/L,x=a[0]+(b[0]-a[0])*t-nx*.9,z=a[1]+(b[1]-a[1])*t-nz*.9;if(!ins(x,z)||inBuilding(x,z,.6)||inRoad(x,z))continue;cnt++;
    const yaw=Math.atan2(b[0]-a[0],b[1]-a[1])+Math.PI/2;if(!gulf&&rnd()<.6)hed.push(new THREE.Matrix4().compose(new THREE.Vector3(x,0,z),new THREE.Quaternion().setFromAxisAngle(UP,yaw),new THREE.Vector3(1,.9+rnd()*.3,1)));
    else (rnd()<(gulf?.55:.3)?shF:shG).push(new THREE.Matrix4().compose(new THREE.Vector3(x,0,z),new THREE.Quaternion().setFromAxisAngle(UP,rnd()*6.28),new THREE.Vector3(1,1,1).multiplyScalar(.8+rnd()*.5)))}});
   if(area>220){const bb=bboxOf(r0),want=Math.min(40,area/(gulf?180:260));for(let k=0,got=0;k<want*6&&got<want&&tc<160;k++){const x=stvR(bb[0],bb[2]),z=stvR(bb[1],bb[3]);if(!ins(x,z)||inBuilding(x,z,4)||inRoad(x,z))continue;
    let edge=false;for(let j=0;j<6;j++){const an=j/6*6.28;if(!ins(x+Math.cos(an)*3,z+Math.sin(an)*3)){edge=true;break}}if(edge||trees.some(t=>Math.hypot(t[0]-x,t[1]-z)<6))continue;trees.push([x,z]);got++;tc++}}}
  if(trees.length){const tm=trees.map(([x,z])=>place(x,z,rnd()*6.28,gulf?.9+rnd()*.35:.8+rnd()*.45));const pp=gulf?MATS.palm:MATS.tree;keepGeo(instances(pp.trunk,pp.trunkMat,tm));keepGeo(instances(pp.crown,pp.crownMat,tm));
   for(const [x,z] of trees){blds.push({r:[[x-.35,z-.35],[x+.35,z-.35],[x+.35,z+.35],[x-.35,z+.35]],bb:[x-.35,z-.35,x+.35,z+.35],h:8});addBlob(x,z,gulf?2.4:4.8)}}}
 if(pls.length)keepGeo(instances(STV.planter,MATS.planter,pls));
 if(shG.length)keepGeo(instances(STV.shrubGeo,MATS.shrubG,shG));if(shF.length)keepGeo(instances(STV.shrubGeo,MATS.shrubF,shF));if(hed.length)keepGeo(instances(STV.hedgeGeo,MATS.shrubG,hed));
 if(bW.length){keepGeo(instances(STV.benchW,MATS.wood,bW));keepGeo(instances(STV.benchF,MATS.ironD,bW))}
 if(bins.length){MATS.binG.color.set(gulf?0x8a8f94:0x24352b);keepGeo(instances(STV.bin,MATS.binG,bins))}
 if(blobs.length&&!hilly)keepGeo(instances(STV.blob,MATS.aoBlob,blobs,false));
}
