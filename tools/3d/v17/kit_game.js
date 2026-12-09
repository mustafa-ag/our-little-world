// ---------- v17: distance-based detail for everything instanced (palms, trees, shrubs, lamps, cars) ----------
const LODM={sets:[],reg:new Map(),cam:new THREE.Vector3(1e9,0,1e9),fw:new THREE.Vector3(),f0:new THREE.Vector3(2,0,0),q:matchMedia('(pointer:coarse)').matches?.72:1,ready:false,stat:{}};
function lodReg(geo,geos,dists,opt){LODM.reg.set(geo,Object.assign({geos,dists},opt||{}))}
function lodManage(im,geos,dists,opt={}){const n=im.count;if(!n||im.userData.lod)return null;im.userData.lod=1;
 const M=new Float32Array(im.instanceMatrix.array.subarray(0,n*16)),C=im.instanceColor?new Float32Array(im.instanceColor.array.subarray(0,n*3)):null,lv=[im];
 for(const g of geos){const k=new THREE.InstancedMesh(g,im.material,n);k.castShadow=!!opt.cast1&&lv.length===1&&im.castShadow;k.receiveShadow=im.receiveShadow;k.userData.keepGeo=true;k.userData.lod=1;k.frustumCulled=false;k.count=0;k.renderOrder=im.renderOrder;
  if(C)k.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(n*3),3);im.add(k);lv.push(k)}
 im.frustumCulled=false;const g0=im.geometry;if(!g0.boundingSphere)g0.computeBoundingSphere();const sc=Math.hypot(M[0],M[1],M[2])||1,r=(g0.boundingSphere.radius+g0.boundingSphere.center.length())*sc;
 const S={im,lv,n,M,C,dists,cur:new Int8Array(n).fill(-2),r,vd:Math.max(45,r*10)};LODM.sets.push(S);return S}
function lodUpdate(force){const c=camera.position,f=camera.getWorldDirection(LODM.fw);let vc=Math.abs(f.y)<.8;const fl=Math.hypot(f.x,f.z)||1,fx=f.x/fl,fz=f.z/fl;
 if(!force&&Math.abs(c.x-LODM.cam.x)+Math.abs(c.z-LODM.cam.z)<1.2&&Math.abs(c.y-LODM.cam.y)<2.5&&Math.abs(fx-LODM.f0.x)+Math.abs(fz-LODM.f0.z)<.07)return;LODM.cam.copy(c);LODM.f0.set(fx,0,fz);
 LODM.sets=LODM.sets.filter(S=>{let o=S.im;while(o.parent)o=o.parent;return o===scene});const q=LODM.q;
 for(const S of LODM.sets){const M=S.M,n=S.n,cur=S.cur,D=S.dists,lv=S.lv,nl=lv.length,vd=S.vd,rr=S.r*1.6;let ch=false;
  for(let i=0;i<n;i++){const dx=M[i*16+12]-c.x,dz=M[i*16+14]-c.z,dy=(M[i*16+13]-c.y)*.5,d=Math.sqrt(dx*dx+dz*dz+dy*dy);let L=-1;
   for(let k=0;k<nl;k++){if(d<D[k]*q*(cur[i]===k?1.1:1)){L=k;break}}
   if(vc&&L>=0&&d>vd&&dx*fx+dz*fz<d*(cur[i]>=0?.22:.3)-rr)L=-1;
   if(L!==cur[i]){cur[i]=L;ch=true}}
  if(!ch)continue;
  for(let k=0;k<nl;k++){const a=lv[k].instanceMatrix.array,ca=S.C&&lv[k].instanceColor?lv[k].instanceColor.array:null;let m=0;
   for(let i=0;i<n;i++)if(cur[i]===k){for(let j=0;j<16;j++)a[m*16+j]=M[i*16+j];if(ca){ca[m*3]=S.C[i*3];ca[m*3+1]=S.C[i*3+1];ca[m*3+2]=S.C[i*3+2]}m++}
   lv[k].count=m;lv[k].instanceMatrix.needsUpdate=true;if(ca)lv[k].instanceColor.needsUpdate=true}}}
// lower-detail copies cut straight out of the existing meshes, so shapes never pop when the level changes
function kGridLOD(src,base,cellOf,cols,rows,out){const A=['position','normal','uv'].filter(k=>src.attributes[k]),cx=cols[cols.length-1],cy=rows[rows.length-1];
 const vi=(ix,iy)=>{const x=Math.min(ix,cx-1),y=Math.min(iy,cy-1),dx=ix-x,dy=iy-y;return base+cellOf(x,y)*6+(dx===0&&dy===0?0:dx===0?1:dy===0?2:4)};
 for(let j=0;j<rows.length-1;j++)for(let i=0;i<cols.length-1;i++){const a=vi(cols[i],rows[j]),b=vi(cols[i],rows[j+1]),c=vi(cols[i+1],rows[j+1]),d=vi(cols[i+1],rows[j]);
  for(const v of [a,b,d,b,c,d])for(const k of A){const at=src.attributes[k];for(let q=0;q<at.itemSize;q++)(out[k]=out[k]||[]).push(at.array[v*at.itemSize+q])}}}
function kCopyRange(src,from,to,out){for(const k of ['position','normal','uv']){const at=src.attributes[k];if(!at)continue;for(let v=from;v<to;v++)for(let q=0;q<at.itemSize;q++)(out[k]=out[k]||[]).push(at.array[v*at.itemSize+q])}}
function kGeoOf(out){const g=new THREE.BufferGeometry();for(const k in out)g.setAttribute(k,new THREE.Float32BufferAttribute(out[k],k==='uv'?2:3));g.userData.keep=1;g.computeBoundingSphere();return g}
function kPalmLODs(P){try{const cr=P.crown,NF=26,FV=120;if(cr.attributes.position.count<NF*FV)return;
  const cell=(x,y)=>y*10+x,o1={},o2={};for(let k=0;k<NF;k++){kGridLOD(cr,k*FV,cell,[0,5,10],[0,1,2],o1);if(k%2===0)kGridLOD(cr,k*FV,cell,[0,10],[0,1,2],o2)}
  kCopyRange(cr,NF*FV,NF*FV+144,o1);lodReg(cr,[kGeoOf(o1),kGeoOf(o2)],[42,125,1e9],{cast1:1});
  const tr=P.trunk.index?P.trunk.toNonIndexed():P.trunk,tc=(x,y)=>x*32+y,t1={},t2={};kGridLOD(tr,0,tc,[0,2,4,6,8,10,12],[0,8,16,24,32],t1);kGridLOD(tr,0,tc,[0,4,8,12],[0,16,32],t2);
  lodReg(P.trunk,[kGeoOf(t1),kGeoOf(t2)],[42,125,1e9],{cast1:1})}catch(e){console.warn('palm lod',e)}}
function kCanopyLOD(geo,nBlobs,cardStep,cardScale,blobStep=1,blobScale=1.06){const p=geo.attributes.position,nr=geo.attributes.normal,uv=geo.attributes.uv,out={position:[],normal:[],uv:[]},v=new THREE.Vector3(),ico=new THREE.IcosahedronGeometry(1,0).attributes.position;
 for(let b=0;b<nBlobs;b+=blobStep){const o=b*240,c=new THREE.Vector3();for(let i=0;i<240;i++)c.add(v.fromBufferAttribute(p,o+i));c.multiplyScalar(1/240);let r=0;for(let i=0;i<240;i++)r+=v.fromBufferAttribute(p,o+i).distanceTo(c);r=r/240*blobScale;
  for(let i=0;i<ico.count;i++){const q=new THREE.Vector3().fromBufferAttribute(ico,i).multiplyScalar(r).add(c);let best=0,bd=1e9;for(let k=0;k<240;k+=2){const d=v.fromBufferAttribute(p,o+k).distanceToSquared(q);if(d<bd){bd=d;best=o+k}}
   out.position.push(q.x,q.y,q.z);out.normal.push(nr.getX(best),nr.getY(best),nr.getZ(best));out.uv.push(uv.getX(best),uv.getY(best))}}
 if(cardStep)for(let s=nBlobs*240,k=0;s+6<=p.count;s+=6,k++){if(k%cardStep)continue;const c=new THREE.Vector3();for(let i=0;i<6;i++)c.add(v.fromBufferAttribute(p,s+i));c.multiplyScalar(1/6);
  for(let i=0;i<6;i++){v.fromBufferAttribute(p,s+i).sub(c).multiplyScalar(cardScale).add(c);out.position.push(v.x,v.y,v.z);out.normal.push(nr.getX(s+i),nr.getY(s+i),nr.getZ(s+i));out.uv.push(uv.getX(s+i),uv.getY(s+i))}}
 return kGeoOf(out)}
function kTreeLODs(T){try{const cr=T.crown;if(cr.attributes.position.count<9*240)return;lodReg(cr,[kCanopyLOD(cr,9,3,1.55),kCanopyLOD(cr,9,0,1,2,1.3)],[40,115,1e9],{cast1:1});
  const tr=T.trunk,t1={};kGridLOD(tr,0,(x,y)=>x*6+y,[0,3,6,9],[0,3,6],t1);const g=kGeoOf(t1);lodReg(tr,[g,g],[40,115,1e9],{cast1:1})}catch(e){console.warn('tree lod',e)}}
function kClusterLOD(geo,cells){const g=geo.index?geo.toNonIndexed():geo,p=g.attributes.position,nr=g.attributes.normal,cl=g.attributes.color,n=p.count;g.computeBoundingBox();const bb=g.boundingBox,sz=new THREE.Vector3();bb.getSize(sz);
 const cs=Math.max(sz.x,sz.y,sz.z)/cells||1,key=new Int32Array(n),map=new Map(),acc=[];
 for(let i=0;i<n;i++){const x=Math.floor((p.getX(i)-bb.min.x)/cs),y=Math.floor((p.getY(i)-bb.min.y)/cs),z=Math.floor((p.getZ(i)-bb.min.z)/cs),k=x+y*64+z*4096;let id=map.get(k);
  if(id===undefined){id=acc.length;map.set(k,id);acc.push([0,0,0,0,0,0,0,0,0,0])}const a=acc[id];a[0]+=p.getX(i);a[1]+=p.getY(i);a[2]+=p.getZ(i);if(nr){a[3]+=nr.getX(i);a[4]+=nr.getY(i);a[5]+=nr.getZ(i)}if(cl){a[6]+=cl.getX(i);a[7]+=cl.getY(i);a[8]+=cl.getZ(i)}a[9]++;key[i]=id}
 const P=[],N=[],C=[];for(let i=0;i<n;i+=3){const a=key[i],b=key[i+1],c=key[i+2];if(a===b||b===c||a===c)continue;
  for(const id of [a,b,c]){const q=acc[id],w=1/q[9];P.push(q[0]*w,q[1]*w,q[2]*w);const l=Math.hypot(q[3],q[4],q[5])||1;N.push(q[3]/l,q[4]/l,q[5]/l);if(cl)C.push(q[6]*w,q[7]*w,q[8]*w)}}
 if(P.length<27||P.length>p.count*3*.6)return null;const o=new THREE.BufferGeometry();o.setAttribute('position',new THREE.Float32BufferAttribute(P,3));o.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));if(cl)o.setAttribute('color',new THREE.Float32BufferAttribute(C,3));
 if(g.attributes.uv){o.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(P.length/3*2),2))}o.userData.keep=1;o.computeBoundingSphere();return o}
function lodInit(){if(LODM.ready||!MATS||!MATS.palm)return;LODM.ready=true;kPalmLODs(MATS.palm);kTreeLODs(MATS.tree);
 try{if(STV.shrubGeo)lodReg(STV.shrubGeo,[kCanopyLOD(STV.shrubGeo,5,2,1.4)],[30,170]);if(STV.hedgeGeo)lodReg(STV.hedgeGeo,[kCanopyLOD(STV.hedgeGeo,5,2,1.4)],[30,190])}catch(e){console.warn('shrub lod',e)}}
function kitSwaps(){if(KIT.sw)return KIT.sw;const m=new Map();
 if(STV.benchW&&KIT.g.bench_0){m.set(STV.benchW,{geo:KIT.g.bench_0});m.set(STV.benchF,{hide:1});lodReg(KIT.g.bench_0,[KIT.g.bench_1],[20,150])}
 if(STV.bin&&KIT.g.bin_0){m.set(STV.bin,{geo:KIT.g.bin_0});lodReg(KIT.g.bin_0,[KIT.g.bin_1],[16,130])}
 if(STV.bollard&&KIT.g.bollard_steel_0){m.set(STV.bollard,{pick:im=>im.material===MATS.ironD?'bollard_iron':'bollard_steel'});for(const k of['bollard_steel','bollard_iron'])lodReg(KIT.g[k+'_0'],[KIT.g[k+'_1']],[14,120])}
 return KIT.sw=m}
function lodPass(root){lodInit();const list=[],SW=kitSwaps(),km=kcMats().km;root.traverse(o=>{if(o.isInstancedMesh&&!o.userData.lod&&o.count>0)list.push(o)});let a=0,b=0;
 for(const im of list){const sw=SW.get(im.geometry);if(sw){if(sw.hide){im.visible=false;im.count=0;continue}im.geometry=sw.geo||KIT.g[sw.pick(im)+'_0'];im.material=km}
  const g=im.geometry,R=LODM.reg.get(g);if(im.instanceMatrix.usage===THREE.DynamicDrawUsage||im.instanceMatrix.array[13]<-200)continue;
  if(R){lodManage(im,R.geos,R.dists,R);a++;continue}
  const tris=(g.index?g.index.count:g.attributes.position.count)/3;if(im.count<24||tris<20||tris*im.count<9000)continue;
  if(!g.boundingSphere)g.computeBoundingSphere();const e=im.instanceMatrix.array,sc=Math.hypot(e[0],e[1],e[2]),r=(g.boundingSphere.radius+g.boundingSphere.center.length())*sc;
  if(r>3.2){lodManage(im,[],[1e9]);b++;continue}
  const far=Math.max(110,Math.min(380,80+r*75)),mt=im.material;let lo=null;
  if(tris>=260&&mt&&!mt.map&&!mt.alphaTest&&!Array.isArray(mt)){lo=g.userData.kLo;if(lo===undefined){try{lo=kClusterLOD(g,7)}catch(err){lo=null}g.userData.kLo=lo}}
  if(lo)lodManage(im,[lo],[36,far]);else lodManage(im,[],[far]);b++}
 LODM.stat={lod:a,cull:b,sets:LODM.sets.length}}

// ---------- v17 cars: Blender-built bodies with real glass, lamps, wheel wells and alloy wheels; 3 detail levels ----------
const KC={T:{},pm:null,km:null,kmp:null,sh:null};
function kcMats(){if(KC.pm)return KC;const M=cvMats();KC.pm=M.paint;KC.km=kitMat(KIT.U);KC.kmp=kitMat(KIT.UP);KC.kmp.customProgramCacheKey=()=>'kitmatP';KC.sh=M.shadow;return KC}
function kcT(type){if(KC.T[type])return KC.T[type];if(!KIT.obj['car_'+type+'_paint_0'])type='sedan';const ud=KIT.obj['car_'+type+'_paint_0'].userData,W=ud.wheels,R=ud.R,s=R/.335;
 const wm=i=>new THREE.Matrix4().compose(new THREE.Vector3(W[i*3],W[i*3+1],W[i*3+2]),new THREE.Quaternion().setFromAxisAngle(UP,W[i*3]<0?Math.PI:0),new THREE.Vector3(s,s,s));
 const g=n=>KIT.g['car_'+type+'_'+n],full=l=>kitMerge([g('detail_'+l),...[0,1,2,3].map(i=>kitXf(KIT.g['wheel_'+l],wm(i)))]);
 const T={type,R,W,s,ud,wm,paint:[g('paint_0'),g('paint_1'),g('paint_2')],detail:g('detail_0'),full:[full(0),full(1),g('detail_2')],wheel:KIT.g.wheel_0,
  shadow:new THREE.PlaneGeometry(ud.size[0]*1.25,ud.size[2]*1.18).rotateX(-Math.PI/2).translate(0,.035,0)};T.shadow.userData.keep=1;
 if(typeof CAR_SPECS!=='undefined'&&CAR_SPECS[type])CAR_SPECS[type].r=R;return KC.T[type]=T}
function kcPark(type,mats,cols){const T=kcT(type),K=kcMats(),n=mats.length;if(!n)return;
 const mk=(geo,m,cs)=>{const im=new THREE.InstancedMesh(geo,m,n);for(let i=0;i<n;i++)im.setMatrixAt(i,mats[i]);im.castShadow=cs;im.receiveShadow=true;im.userData.keepGeo=true;cityGroup.add(im);return im};
 const p=mk(T.paint[0],K.pm,true),c=new THREE.Color();for(let i=0;i<n;i++)p.setColorAt(i,c.set(cols[i]));lodManage(p,[T.paint[1],T.paint[2]],[26,90,1e9]);
 lodManage(mk(T.full[0],K.kmp,true),[T.full[1],T.full[2]],[26,90,1e9]);
 const s=mk(T.shadow,K.sh,false);s.receiveShadow=false;s.renderOrder=-1;lodManage(s,[],[150])}
parkedCarsV16=function(city){const reg=cvRegion(),types=CV_TYPES[reg]||CV_TYPES.gulf,cols=CV_COLS[reg]||CV_COLS[reg==='scot'?'uk':'gulf']||CV_COLS.gulf;const by={};let n=0;
 for(const r of city.roadLines){if(r.w>10||r.w<7)continue;const pts=r.p;
  for(let i=0;i<pts.length-1;i++){const a=pts[i],b=pts[i+1],dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz);if(L<14)continue;const ux=dx/L,uz=dz/L,nx=uz,nz=-ux;
   for(let s=8;s<L-8;s+=6.2){if(((s*13+i*7+n)|0)%5<2)continue;const side=((i+((s/6.2)|0))%2)?1:-1,off=r.w/2-1.3,x=a[0]+ux*s+nx*off*side,z=a[1]+uz*s+nz*off*side;
    if(Math.hypot(x-city.spawn[0],z-city.spawn[1])<10||inBuilding(x,z,1))continue;const h=((x*12.9898+z*78.233)*43758.5453)%1,hh=Math.abs(h);
    const ty=types[(n*7+((hh*97)|0))%types.length];(by[ty]=by[ty]||{m:[],c:[]});const jit=(hh-.5)*.12;
    by[ty].m.push(place(x,z,Math.atan2(ux,uz)+(side>0?0:Math.PI)+jit,1));by[ty].c.push(cols[((hh*1000)|0)%cols.length]);n++;
    blds.push({r:[[x-1.2,z-1.2],[x+1.2,z-1.2],[x+1.2,z+1.2],[x-1.2,z+1.2]],bb:[x-1.2,z-1.2,x+1.2,z+1.2],h:1.6})}}}
 for(const t in by)kcPark(t,by[t].m,by[t].c)};
trafficCarV16=function(col,i){const reg=cvRegion(),ts=CV_TYPES[reg]||CV_TYPES.gulf;let type=ts[(i*5+1)%ts.length],c=col,taxi=0;
 if(reg==='gulf'&&i%4===1){type='sedan';taxi=1;c=LOC.startsWith('abudhabi')?0xc8ccd0:0xe8dcc0}
 const g=new THREE.Group();g.__cv={type,c,taxi,odo:0,last:null};if(!CARV.pool||CARV.pool.city!==cityGroup)CARV.pool={city:cityGroup,cars:[],ims:null,dirty:true};
 CARV.pool.cars.push(g);CARV.pool.dirty=true;
 if(taxi){const col2=LOC.startsWith('abudhabi')?0xf0c020:0xd02020,sign=new THREE.Mesh(new THREE.BoxGeometry(.5,.13,.2),new THREE.MeshStandardMaterial({color:col2,emissive:col2,emissiveIntensity:.25,roughness:.4}));
  const rf=kcT('sedan').ud.roof;sign.position.set(0,rf[0]+.055,rf[1]);g.add(sign);g.__cvSign=sign}
 return g};
cvPoolBuild=function(){const P=CARV.pool;if(!P||!P.dirty)return;P.dirty=false;if(P.ims)for(const im of P.ims)cityGroup.remove(im);P.ims=[];P.byType={};const K=kcMats(),by={};
 for(const g of P.cars)(by[g.__cv.type]=by[g.__cv.type]||[]).push(g);
 for(const t in by){const list=by[t],T=kcT(t),n=list.length;
  const mk=(geo,m,cnt,cs,col)=>{const im=new THREE.InstancedMesh(geo,m,cnt);im.castShadow=cs;im.receiveShadow=m!==K.sh;im.frustumCulled=false;im.userData.keepGeo=true;im.userData.lod=1;im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
   if(col){im.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(cnt*3).fill(1),3);im.instanceColor.setUsage(THREE.DynamicDrawUsage)}if(m===K.sh)im.renderOrder=-1;cityGroup.add(im);P.ims.push(im);return im};
  P.byType[t]={list,T,p0:mk(T.paint[0],K.pm,n,true,1),d0:mk(T.detail,K.km,n,true),w0:mk(T.wheel,K.km,n*4,true),p1:mk(T.paint[1],K.pm,n,false,1),d1:mk(T.full[1],K.km,n,false),sh:mk(T.shadow,K.sh,n,false)}}};
{const W=new THREE.Matrix4(),M=new THREE.Matrix4(),RX=new THREE.Matrix4(),C=new THREE.Color();
cvFrame=function(){const now=performance.now()/1000,dt=Math.min(.1,now-(CARV.last||now));CARV.last=now;
 if(typeof car!=='undefined'&&car&&car.userData.wheels){const u=car.userData,p=car.position;if(!u.lp)u.lp=p.clone();
  const dx=p.x-u.lp.x,dz=p.z-u.lp.z,fw=dx*Math.sin(car.rotation.y)+dz*Math.cos(car.rotation.y);u.lp.copy(p);
  const dyaw=angDiffCV(car.rotation.y,u.ly==null?car.rotation.y:u.ly);u.ly=car.rotation.y;u.spin=(u.spin||0)+fw/kcT(u.cvType).R;
  const st=Math.abs(fw)>1e-4?Math.max(-.5,Math.min(.5,dyaw/(fw||1)*2.6)):(u.st||0)*.9;u.st=(u.st||0)+(st-(u.st||0))*Math.min(1,dt*10);
  for(const w of u.wheels){w.sp.rotation.x=u.spin*w.sgn;w.p.rotation.y=w.front?u.st:0}
  if(CARV.spot){const on=typeof night!=='undefined'&&night;CARV.spot.intensity=on?60:0}}
 const P=CARV.pool;if(!P||P.city!==cityGroup)return;cvPoolBuild();const cp=camera.position,near=48*LODM.q;
 for(const t in P.byType){const B=P.byType[t];if(!B.list)continue;const T=B.T;let a=0,b=0,k=0;
  for(const g of B.list){const cv=g.__cv;g.updateMatrixWorld();W.copy(g.matrixWorld);
   if(cv.last){const d=Math.hypot(g.position.x-cv.last.x,g.position.z-cv.last.z);if(d<5)cv.odo+=d}cv.last=(cv.last||new THREE.Vector3()).copy(g.position);
   const d=Math.hypot(g.position.x-cp.x,g.position.z-cp.z);C.set(cv.c);B.sh.setMatrixAt(k++,W);
   if(d<near){B.p0.setMatrixAt(a,W);B.p0.setColorAt(a,C);B.d0.setMatrixAt(a,W);
    for(let i=0;i<4;i++){RX.makeRotationX(cv.odo/T.R*(T.W[i*3]<0?-1:1));M.copy(W).multiply(T.wm(i)).multiply(RX);B.w0.setMatrixAt(a*4+i,M)}a++}
   else{B.p1.setMatrixAt(b,W);B.p1.setColorAt(b,C);B.d1.setMatrixAt(b,W);b++}}
  B.p0.count=B.d0.count=a;B.w0.count=a*4;B.p1.count=B.d1.count=b;B.sh.count=k;
  for(const im of [B.p0,B.d0,B.w0,B.p1,B.d1,B.sh]){im.instanceMatrix.needsUpdate=true;if(im.instanceColor)im.instanceColor.needsUpdate=true}}}}
mkCarV16=function(c,type='sedan',lit=true){const T=kcT(type),K=kcMats(),g=new THREE.Group(),W=T.W,km=lit?K.km:K.kmp;const paint=K.pm.clone();paint.color.set(c);paint.name='CarPaint';
 const add=(geo,m,sh=true)=>{const o=new THREE.Mesh(geo,m);o.castShadow=sh;o.receiveShadow=true;o.userData.keepGeo=true;g.add(o);return o};
 add(T.paint[0],paint);add(T.detail,km);const sh=add(T.shadow,K.sh,false);sh.receiveShadow=false;sh.renderOrder=-1;
 g.userData.wheels=[0,1,2,3].map(i=>{const p=new THREE.Group();p.position.set(W[i*3],W[i*3+1],W[i*3+2]);const side=new THREE.Group();side.rotation.y=W[i*3]<0?Math.PI:0;side.scale.setScalar(T.s);const sp=new THREE.Group();
  const w=new THREE.Mesh(T.wheel,km);w.castShadow=true;w.userData.keepGeo=true;sp.add(w);side.add(sp);p.add(side);g.add(p);return{p,sp,front:W[i*3+2]>0,sgn:W[i*3]<0?-1:1}});
 g.userData.cvType=T.type;return g};
mkCar=function(c){const t=['sedan','suv','hatch','sedan','suv'][((c>>5)^(c>>11)^(c>>17))%5],T=kcT(t),K=kcMats(),g=new THREE.Group();const paint=K.pm.clone();paint.color.set(c);paint.name='CarPaint';
 for(const [geo,m] of [[T.paint[1],paint],[T.full[1],K.kmp]]){const o=new THREE.Mesh(geo,m);o.castShadow=o.receiveShadow=true;o.userData.keepGeo=true;g.add(o)}
 g.userData.kcStatic={t,c,n:2};return g};
function kcStaticPass(){const by={},list=[];cityGroup.traverse(o=>{if(o.userData&&o.userData.kcStatic&&o.children.length===o.userData.kcStatic.n)list.push(o)});
 for(const g of list){g.updateWorldMatrix(true,false);const k=g.userData.kcStatic;(by[k.t]=by[k.t]||{m:[],c:[]});by[k.t].m.push(g.matrixWorld.clone());by[k.t].c.push(k.c);g.clear()}
 for(const t in by)kcPark(t,by[t].m,by[t].c)}
carNightV16=function(on){KIT.U.uEm.value.set(on?4.6:.5,on?1.7:.12,on?3.4:.3,1);KIT.UP.uEm.value.set(on?.03:.1,on?.05:.08,on?3.4:.3,1);
 if(CARV.pool)for(const g of CARV.pool.cars)if(g.__cvSign)g.__cvSign.material.emissiveIntensity=on?1.1:.25};

// ---------- v17 people: bodies come from the Blender kit; one draw call each, a lighter copy when far away ----------
pplBuild=function(L){return pkBake(L,0,PPL.ref.bones)};
{const _pi=pplInit;pplInit=function(){const r=_pi();if(r&&!PPL.kit){PPL.kit=1;PPL.mat=pkMat()}return r};
 const _pm=pplMake;pplMake=function(L,key){const g=_pm(L,key);if(!g)return g;try{const u=g.userData.ppl,geo=PPL.geo[key+'|1']||(PPL.geo[key+'|1']=pkBake(L,1,PPL.ref.bones));
   const m1=new THREE.SkinnedMesh(geo,PPL.mat);m1.castShadow=true;m1.receiveShadow=true;m1.frustumCulled=false;m1.userData.keepGeo=true;u.mesh.parent.add(m1);m1.bind(u.mesh.skeleton,u.mesh.bindMatrix);m1.visible=false;u.m1=m1}catch(e){console.warn('ppl lod',e)}return g}}
function kitLampFor(){const r=(PLACES[LOC]||{}).region,k=['uk','scot','eu'].includes(r)?'lamp_old':'lamp_mod';KIT.lamp=KIT.lamp||{};
 if(!KIT.lamp[k]){const g=new THREE.Group(),m=new THREE.Mesh(KIT.g[k+'_0'],kcMats().km);m.castShadow=true;g.add(m);KIT.lamp[k]=g;lodReg(KIT.g[k+'_0'],[KIT.g[k+'_1'],KIT.g[k+'_2']],[24,85,1e9])}return KIT.lamp[k]}
{const _bc=buildCity;buildCity=function(city){try{ASSET.lamp=kitLampFor();const uk=['uk','scot'].includes((PLACES[LOC]||{}).region);KIT.U.uPlate.value.set(uk?0xfad21e:0xffffff);KIT.UP.uPlate.value.copy(KIT.U.uPlate.value)}catch(e){console.warn('kit',e)}
  _bc(city);try{kcStaticPass();lodPass(cityGroup);lodUpdate(true)}catch(e){console.warn('kit post',e)}}}
(function kitLoop(){try{lodUpdate();if(PPL.list.length){const c=camera.position,nr=24*LODM.q;for(const g of PPL.list){const u=g.userData.ppl;if(!u||!u.m1)continue;const n=Math.hypot(g.position.x-c.x,g.position.z-c.z)<nr;u.mesh.visible=n;u.m1.visible=!n}}}catch(e){if(!LODM.err){LODM.err=1;console.warn('kit loop',e)}}requestAnimationFrame(kitLoop)})();
carNightV16(false);
