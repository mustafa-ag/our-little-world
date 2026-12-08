// ---------- v16 cars: shaped bodies, clearcoat paint, tinted glass, lamps that light up, spinning wheels ----------
const CARV={T:{},M:null,pool:null,her:null,spot:null,last:0};
function cvPchip(xs,ys){const n=xs.length,d=[],m=[];for(let i=0;i<n-1;i++)d.push((ys[i+1]-ys[i])/(xs[i+1]-xs[i]));
 m[0]=d[0];m[n-1]=d[n-2];for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:2/(1/d[i-1]+1/d[i]);
 return x=>{if(x<=xs[0])return ys[0];if(x>=xs[n-1])return ys[n-1];let i=0;while(x>xs[i+1])i++;const h=xs[i+1]-xs[i],t=(x-xs[i])/h,t2=t*t,t3=t2*t;
  return(2*t3-3*t2+1)*ys[i]+(t3-2*t2+t)*h*m[i]+(-2*t3+3*t2)*ys[i+1]+(t3-t2)*h*m[i+1]}}
// body specs: s goes rear(0) -> front(1); top = roof/hood/boot line, belt = window sill line
const CAR_SPECS={
 sedan:{L:4.62,W:1.84,r:.33,wb:[.185,.79],y0:.3,belt:1.0,ts:[0,.025,.1,.2,.32,.42,.6,.71,.79,.94,1],ty:[.74,.97,1.03,1.05,1.36,1.45,1.44,1.13,1.0,.9,.62],ft:.24,rt:.16},
 suv:{L:4.72,W:1.94,r:.38,wb:[.18,.8],y0:.36,belt:1.2,ts:[0,.02,.06,.1,.2,.55,.66,.76,.84,.95,1],ty:[.86,1.12,1.18,1.62,1.76,1.76,1.71,1.36,1.18,1.06,.78],ft:.2,rt:.1},
 hatch:{L:4.12,W:1.78,r:.31,wb:[.17,.8],y0:.29,belt:.98,ts:[0,.02,.07,.16,.46,.6,.72,.8,.94,1],ty:[.82,1.02,1.34,1.45,1.46,1.41,1.06,.96,.86,.62],ft:.24,rt:.1},
 coupe:{L:4.56,W:1.9,r:.35,wb:[.18,.8],y0:.27,belt:.9,ts:[0,.025,.12,.24,.38,.55,.7,.8,.94,1],ty:[.7,.9,.95,1.12,1.3,1.29,1.0,.9,.8,.56],ft:.3,rt:.16}};
function cvMats(){if(CARV.M)return CARV.M;
 const paint=new THREE.MeshPhysicalMaterial({color:0xffffff,metalness:.6,roughness:.2,clearcoat:1,clearcoatRoughness:.03,envMapIntensity:2.2});
 const glass=new THREE.MeshPhysicalMaterial({color:0x07090d,metalness:.1,roughness:.04,clearcoat:1,clearcoatRoughness:.02,envMapIntensity:1.6});
 const dark=new THREE.MeshStandardMaterial({color:0x141518,roughness:.75,metalness:.1,side:THREE.DoubleSide});
 const metal=new THREE.MeshStandardMaterial({color:0xd0d4da,roughness:.22,metalness:1,envMapIntensity:1.3,side:THREE.DoubleSide});
 const plate=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.5,vertexColors:true});
 const mk=(c,e)=>new THREE.MeshStandardMaterial({color:c,emissive:e,emissiveIntensity:.15,roughness:.1,metalness:.1});
 // lit lamps (traffic + her car) and parked lamps (stay dark at night)
 CARV.M={paint,glass,dark,metal,plate,head:mk(0xe8eef6,0xfff4e0),tail:mk(0x5a0a0c,0xff0805),headP:mk(0xd8dee6,0xfff4e0),tailP:mk(0x5a0a0c,0xff1a14),
  shadow:new THREE.MeshBasicMaterial({map:cvShadowTex(),transparent:true,depthWrite:false,color:0x000000,opacity:.62,polygonOffset:true,polygonOffsetFactor:-2})};
 for(const k of['paint','glass','dark','metal','plate','head','tail','headP','tailP','shadow'])CARV.M[k].name='CV_'+k;
 return CARV.M}
function cvShadowTex(){const c=document.createElement('canvas');c.width=64;c.height=128;const g=c.getContext('2d');const gr=g.createRadialGradient(32,64,6,32,64,62);
 gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(.55,'rgba(255,255,255,.7)');gr.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=gr;g.save();g.scale(1,1);g.fillRect(0,0,64,128);g.restore();
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t}
function cvMerge(list){// merge non-indexed or indexed geometries with position+normal (+color) into one
 let n=0;const parts=list.map(g=>{const q=g.index?g.toNonIndexed():g;n+=q.attributes.position.count;return q});
 const P=new Float32Array(n*3),N=new Float32Array(n*3),C=new Float32Array(n*3);let o=0;
 for(const q of parts){P.set(q.attributes.position.array,o*3);N.set(q.attributes.normal.array,o*3);const cc=q.attributes.color;
  if(cc)C.set(cc.array,o*3);else C.fill(1,o*3,(o+q.attributes.position.count)*3);o+=q.attributes.position.count}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));g.setAttribute('color',new THREE.BufferAttribute(C,3));g.computeBoundingSphere();return g}
function cvTint(g,c){const col=new THREE.Color(c),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++){a[i*3]=col.r;a[i*3+1]=col.g;a[i*3+2]=col.b}g.setAttribute('color',new THREE.BufferAttribute(a,3));return g}
function cvXf(g,x,y,z,rx=0,ry=0,rz=0,sx=1,sy=1,sz=1){g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz)),new THREE.Vector3(sx,sy,sz)));return g}
function cvBuild(type){if(CARV.T[type])return CARV.T[type];
 const S=CAR_SPECS[type],L=S.L,W=S.W,top=cvPchip(S.ts,S.ty),NS=64,R=S.r,ra=R+.07;
 const zOf=s=>-L/2+s*L,wz=S.wb.map(zOf);
 const halfW=s=>{const u=(s-.5)*2;return W/2*(1-(u>0?S.ft:S.rt)*Math.pow(Math.abs(u),3.2))};
 const beltF=s=>Math.min(top(s),S.belt+.05*(.5-s));
 const y0F=s=>{const z=zOf(s);let y=S.y0;for(const c of wz){const d=Math.abs(z-c);if(d<ra)y=Math.max(y,R+Math.sqrt(ra*ra-d*d)*.98)}return y};
 const slope=s=>Math.abs(top(Math.min(1,s+.01))-top(Math.max(0,s-.01)))/(.02*L);
 const ringR=s=>{const w=halfW(s),yt=top(s),yb=Math.min(beltF(s),yt),y0=Math.min(y0F(s),yb-.04),cab=Math.max(0,Math.min(1,(yt-yb-.04)/.25)),mx=(a,b)=>a+(b-a)*cab;
  const lo=Math.min(y0+.1,yb-.02);
  return[[0,y0],[w*.9,y0],[w*.975,lo],[w,lo+(yb-lo)*.6],[w*.99,yb-.035],[w*.965,yb],[w*mx(.945,.78),yb+(yt-yb)*.55],[w*mx(.89,.68),yb+(yt-yb)*.93],[w*mx(.74,.53),yt],[0,yt]]};
 const NR=10,M=NR*2-2;// ring: right side bottom->top (10), then left side top->bottom without the two centre points
 const pos=[],gi=[],pi=[],info=[];
 for(let i=0;i<NS;i++){const s=i/(NS-1),z=zOf(s),rr=ringR(s);
  const ring=rr.concat(rr.slice(1,NR-1).reverse().map(([x,y])=>[-x,y]));
  for(const [x,y] of ring)pos.push(x,y,z);
  const yt=top(s),yb=Math.min(beltF(s),yt);info.push({s,cab:yt-yb>.2,cabR:yt-yb>.05,steep:slope(s)>.2})}
 const idx=(i,j)=>i*M+(j%M);
 // which ring segments are 'upper' (side glass) or 'roof': right side j=5,6 side, 7,8 roof; mirror on left
 // left side segments: ring index k in right corresponds to left index M-k ; segment (k,k+1) on right -> (M-k-1,M-k) on left
 const kindOf=j=>{for(const k of[5,6])if(j===k||j===M-k-1)return'side';for(const k of[7,8])if(j===k||j===M-k-1)return'roof';return'low'};
 const cabS=info.filter(o=>o.cab).map(o=>o.s),c0=Math.min(...cabS),c1=Math.max(...cabS),bp=c0+(c1-c0)*.48;
 for(let i=0;i<NS-1;i++)for(let j=0;j<M;j++){const a=idx(i,j),b=idx(i+1,j),c=idx(i+1,j+1),d=idx(i,j+1),k=kindOf(j),I=info[i],J=info[i+1];
  let gl=false;if(I.cab&&J.cab){if(k==='side'){const sm=(I.s+J.s)/2;gl=Math.abs(sm-bp)>.022&&sm>c0+.012&&sm<c1-.012}}if(k==='roof'&&I.cabR&&J.cabR)gl=I.steep&&J.steep
  pi.push(a,b,c,a,c,d);if(gl)gi.push(a,b,c,a,c,d)}
 const body=new THREE.BufferGeometry();body.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));body.setIndex(pi);body.computeVertexNormals();
 // flip if winding is inside-out: check a top vertex normal points up
 {const n=body.attributes.normal;const j=idx(NS>>1,NR-1);if(n.getY(j)<0){for(let q=0;q<pi.length;q+=3){const t=pi[q+1];pi[q+1]=pi[q+2];pi[q+2]=t}body.setIndex(pi);body.computeVertexNormals();
  for(let q=0;q<gi.length;q+=3){const t=gi[q+1];gi[q+1]=gi[q+2];gi[q+2]=t}}}
 // glass = same grid pushed out 9 mm
 const gp=new Float32Array(pos.length),nn=body.attributes.normal.array;for(let q=0;q<pos.length;q++)gp[q]=pos[q]+nn[q]*.009;
 const glass=new THREE.BufferGeometry();glass.setAttribute('position',new THREE.BufferAttribute(gp,3));glass.setIndex(gi);glass.computeVertexNormals();
 // end caps
 const capG=[];for(const e of[0,NS-1]){const z=zOf(e/(NS-1)),rr=[];for(let j=0;j<M;j++)rr.push(new THREE.Vector2(pos[idx(e,j)*3],pos[idx(e,j)*3+1]));
  const sh=new THREE.ShapeGeometry(new THREE.Shape(rr));sh.translate(0,0,z);if(e===0)sh.rotateY(0),flipG(sh);capG.push(sh)}
 function flipG(g){const ix=g.index.array;for(let q=0;q<ix.length;q+=3){const t=ix[q+1];ix[q+1]=ix[q+2];ix[q+2]=t}const n=g.attributes.normal.array;for(let q=0;q<n.length;q++)n[q]*=-1;}
 const bodyG=cvMerge([body,...capG]);
 // dark parts: tyres, grille, sills, mirrors, lower bumper insert, wheel wells
 const tyre=()=>{const pr=[[R-.12,-.115],[R-.03,-.115],[R-.005,-.085],[R,0],[R-.005,.085],[R-.03,.115],[R-.12,.115]].map(([a,b])=>new THREE.Vector2(a,b));const g=new THREE.LatheGeometry(pr,22);g.rotateZ(Math.PI/2);return g};
 const tx=w=>halfW(.5)-.17;
 const wheelPos=[];for(const z of wz)for(const sx of[-1,1])wheelPos.push([sx*tx(),R,z,sx]);
 const darkParts=[];
 const front=zOf(1),rear=zOf(0),hfT=top(.985),htT=top(.015);
 darkParts.push(cvXf(new THREE.BoxGeometry(W*.46,.17,.08),0,S.y0+.13,front-.01));
 darkParts.push(cvXf(new THREE.BoxGeometry(W*.62,.1,.06),0,S.y0+.03,front+.0));
 darkParts.push(cvXf(new THREE.BoxGeometry(W*.62,.1,.06),0,S.y0+.03,rear-.0));
 for(const sx of[-1,1]){darkParts.push(cvXf(new THREE.BoxGeometry(.04,.09,L*.42),sx*(halfW(.5)*.955),S.y0+.06,(wz[0]+wz[1])/2));
  const ms=c1-.03,mz=zOf(ms);darkParts.push(cvXf(new THREE.BoxGeometry(.2,.11,.09),sx*(halfW(ms)+.06),beltF(ms)+.07,mz,0,0,0))}
 // wheel wells (dark half-discs inside the arches)
 for(const z of wz)for(const sx of[-1,1]){const g=new THREE.CircleGeometry(ra-.01,18,0,Math.PI);g.rotateY(sx*Math.PI/2);darkParts.push(cvXf(g,sx*(halfW(.5)-.32),R,z))}
 const darkG=cvMerge(darkParts),tyreG=tyre();
 // rims: dish + 5 spokes + hub
 const rimParts=[];{const pr=[[0,.1],[R*.28,.1],[R*.5,.085],[R-.135,.09],[R-.12,.105],[R-.125,.115]].map(([a,b])=>new THREE.Vector2(a,b));const d=new THREE.LatheGeometry(pr,22);d.rotateZ(-Math.PI/2);rimParts.push(d);
  for(let k=0;k<5;k++){const sp=new THREE.BoxGeometry(.03,R-.16,.07);sp.translate(0,(R-.16)/2,0);sp.rotateX(k*Math.PI*2/5);sp.translate(.1,0,0);rimParts.push(sp)}
  rimParts.push(cvXf(new THREE.CylinderGeometry(.05,.05,.03,10),.112,0,0,0,0,Math.PI/2))}
 const rimR=cvMerge(rimParts);// right-hand rim (faces +x); left one mirrored
 const rimL=rimR.clone().applyMatrix4(new THREE.Matrix4().makeScale(-1,1,1));{const n=rimL.attributes.normal.array;/* mirrored winding: flip */const p=rimL.attributes.position.array;for(let q=0;q<p.length;q+=9){for(let c=0;c<3;c++){const t=p[q+3+c];p[q+3+c]=p[q+6+c];p[q+6+c]=t;const u=n[q+3+c];n[q+3+c]=n[q+6+c];n[q+6+c]=u}}}
 // lamps follow the nose/tail surface
 const headParts=[],tailParts=[];
 {const yh=S.y0+(top(.93)-S.y0)*.74;let a=.85,b=1;for(let q=0;q<24;q++){const m=(a+b)/2;if(top(m)>yh)a=m;else b=m}const sh=a,zh=zOf(sh)-.012,wh=halfW(sh);
  for(const sx of[-1,1]){const g=new THREE.CapsuleGeometry(.06,type==='suv'?.24:.28,4,10);g.rotateZ(Math.PI/2);g.scale(1,.8,.6);headParts.push(cvXf(g,sx*(wh-.33),yh,zh,0,sx*.32,0))}}
 {const y=top(0)-.07,z=zOf(0)-.006,w=halfW(0);const g=new THREE.CapsuleGeometry(.045,w*1.62,4,10);g.rotateZ(Math.PI/2);g.scale(1,1,.5);tailParts.push(cvXf(g,0,y,z));
  for(const sx of[-1,1]){const g2=new THREE.CapsuleGeometry(.05,.16,4,8);g2.rotateZ(Math.PI/2);g2.scale(1,1.4,.5);tailParts.push(cvXf(g2,sx*(w-.14),y-.02,z))}}
 // plates (white front; rear yellow in the UK is handled by tint at build time)
 const plateParts=[cvTint(cvXf(new THREE.BoxGeometry(.52,.12,.02),0,S.y0+.16,front+.035),0xf2f2ee),cvTint(cvXf(new THREE.BoxGeometry(.52,.12,.02),0,Math.max(S.y0+.28,(htT-.3)),rear-.035),0xf2f2ee)];
 // chrome: window line trim + door handles
 const chromeParts=[];for(const sx of[-1,1]){const zs=zOf(c0+.01),ze=zOf(c1-.01),mid=(c0+c1)/2;chromeParts.push(cvXf(new THREE.BoxGeometry(.015,.018,ze-zs),sx*(halfW(mid)*.975+.004),beltF(mid)+.004,(zs+ze)/2));
  for(const hs of[bp+.07,bp-.12]){const hz=zOf(hs);chromeParts.push(cvXf(new THREE.BoxGeometry(.02,.03,.16),sx*(halfW(hs)*.995+.01),beltF(hs)-.07,hz))}}
 const T={type,S,body:bodyG,glass:cvMerge([glass]),dark:darkG,tyre:tyreG,rimR,rimL,head:cvMerge(headParts),tail:cvMerge(tailParts),plate:cvMerge(plateParts),chrome:cvMerge(chromeParts),wheels:wheelPos,
  shadow:new THREE.PlaneGeometry(W*1.25,L*1.18).rotateX(-Math.PI/2).translate(0,.035,0)};
 T.tyres=cvMerge(wheelPos.map(([x,y,z])=>tyreG.clone().translate(x,y,z)));
 T.rimsAll=cvMerge(wheelPos.map(([x,y,z,sx])=>(sx>0?rimR:rimL).clone().translate(x,y,z)));
 for(const k in T)if(T[k]&&T[k].isBufferGeometry){T[k].userData={keep:1}}
 CARV.T[type]=T;return T}
// one standalone car (her car, or any single use): separate wheels that spin and steer
function mkCarV16(c,type='sedan',lit=true){const T=cvBuild(type),M=cvMats(),g=new THREE.Group();
 const paint=M.paint.clone();paint.color.set(c);paint.name='CarPaint';
 const add=(geo,m,sh=true)=>{const o=new THREE.Mesh(geo,m);o.castShadow=sh;o.receiveShadow=true;o.userData.keepGeo=true;g.add(o);return o};
 add(T.body,paint);add(T.glass,M.glass);add(T.dark,M.dark);add(T.head,lit?M.head:M.headP,false);add(T.tail,lit?M.tail:M.tailP,false);add(T.plate,M.plate,false);add(T.chrome,M.metal,false);
 const sh=add(T.shadow,M.shadow,false);sh.receiveShadow=false;sh.renderOrder=-1;
 g.userData.wheels=T.wheels.map(([x,y,z,sx])=>{const p=new THREE.Group();p.position.set(x,y,z);const sp=new THREE.Group();p.add(sp);
  const t=new THREE.Mesh(T.tyre,M.dark),r=new THREE.Mesh(sx>0?T.rimR:T.rimL,M.metal);t.castShadow=true;t.userData.keepGeo=r.userData.keepGeo=true;sp.add(t,r);g.add(p);return{p,sp,front:z>0}});
 g.userData.cvType=type;return g}
// parked cars: one InstancedMesh per part per body type, paint colour per instance
const CV_COLS={gulf:[0xf4f4f2,0xf4f4f2,0xe9e9e6,0x111214,0x8c9096,0xb8bcc2,0x1f2f4f,0xd9d4c8,0x6e1218,0x2a2c30],
 uk:[0x2a3e66,0x8c9096,0x111214,0xf0f0ee,0x6e1218,0x3e5a48,0xb8bcc2,0x444a55,0x9a7a52,0x1f2f4f],
 eu:[0x8c9096,0x111214,0xf0f0ee,0x1f2f4f,0xb8bcc2,0x6e1218,0x3a4a5e],levant:[0xf0f0ee,0xd9d4c8,0x8c9096,0x111214,0xb8bcc2,0x2a2c30]};
function cvRegion(){return((PLACES[LOC]||{}).region)||'gulf'}
function cvPlateTint(T,uk){if(!uk)return T.plate;if(!T.plateUK){T.plateUK=T.plate.clone();const c=T.plateUK.attributes.color.array,p=T.plateUK.attributes.position.array,half=c.length/2;
  for(let i=0;i<c.length/3;i++)if(p[i*3+2]<0){c[i*3]=.98;c[i*3+1]=.82;c[i*3+2]=.12}}return T.plateUK}
function cvInstance(type,mats,cols,lit){const T=cvBuild(type),M=cvMats(),uk=['uk','scot'].includes(cvRegion()),n=mats.length;if(!n)return[];
 const parts=[[T.body,M.paint,true],[T.glass,M.glass,false],[T.dark,M.dark,false],[T.tyres,M.dark,true],[T.rimsAll,M.metal,false],[T.head,lit?M.head:M.headP,false],[T.tail,lit?M.tail:M.tailP,false],[cvPlateTint(T,uk),M.plate,false],[T.chrome,M.metal,false],[T.shadow,M.shadow,false]];
 return parts.map(([g,m,cs])=>{const im=new THREE.InstancedMesh(g,m,n);for(let i=0;i<n;i++)im.setMatrixAt(i,mats[i]);if(m===M.paint){const c=new THREE.Color();for(let i=0;i<n;i++)im.setColorAt(i,c.set(cols[i]))}
  im.castShadow=cs;im.receiveShadow=m!==M.shadow;if(m===M.shadow)im.renderOrder=-1;im.userData.keepGeo=true;im.frustumCulled=false;cityGroup.add(im);return im})}
const CV_TYPES={gulf:['sedan','suv','suv','sedan','coupe','hatch'],uk:['hatch','hatch','sedan','suv','hatch','coupe'],scot:['hatch','hatch','sedan','suv'],eu:['hatch','sedan','hatch','suv'],levant:['sedan','hatch','sedan','suv']};
function parkedCarsV16(city){const reg=cvRegion(),types=CV_TYPES[reg]||CV_TYPES.gulf,cols=CV_COLS[reg]||CV_COLS[reg==='scot'?'uk':'gulf']||CV_COLS.gulf;const by={};let n=0;
 for(const r of city.roadLines){if(r.w>10||r.w<7)continue;const pts=r.p;
  for(let i=0;i<pts.length-1;i++){const a=pts[i],b=pts[i+1],dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz);if(L<14)continue;const ux=dx/L,uz=dz/L,nx=uz,nz=-ux;
   for(let s=8;s<L-8;s+=6.2){if(((s*13+i*7+n)|0)%5<2)continue;const side=((i+((s/6.2)|0))%2)?1:-1,off=r.w/2-1.3,x=a[0]+ux*s+nx*off*side,z=a[1]+uz*s+nz*off*side;
    if(Math.hypot(x-city.spawn[0],z-city.spawn[1])<10||inBuilding(x,z,1))continue;const h=((x*12.9898+z*78.233)*43758.5453)%1,hh=Math.abs(h);
    const ty=types[(n*7+((hh*97)|0))%types.length];(by[ty]=by[ty]||{m:[],c:[]});const jit=(hh-.5)*.12;
    by[ty].m.push(place(x,z,Math.atan2(ux,uz)+(side>0?0:Math.PI)+jit,1));by[ty].c.push(cols[((hh*1000)|0)%cols.length]);n++;
    blds.push({r:[[x-1.2,z-1.2],[x+1.2,z-1.2],[x+1.2,z+1.2],[x-1.2,z+1.2]],bb:[x-1.2,z-1.2,x+1.2,z+1.2],h:1.6})}}}
 for(const t in by)cvInstance(t,by[t].m,by[t].c,false)}
// traffic: lightweight groups that the game moves; their bodies are drawn by shared InstancedMeshes updated each frame
function trafficCarV16(col,i){const reg=cvRegion();let type=(CV_TYPES[reg]||CV_TYPES.gulf)[(i*5+1)%(CV_TYPES[reg]||CV_TYPES.gulf).length];let c=col,taxi=0;
 if(reg==='gulf'&&i%4===1){type='sedan';taxi=1;c=LOC.startsWith('abudhabi')?0xc8ccd0:0xe8dcc0}
 const g=new THREE.Group();g.__cv={type,c,taxi,odo:0,last:null};if(!CARV.pool||CARV.pool.city!==cityGroup)CARV.pool={city:cityGroup,cars:[],ims:null,dirty:true};
 CARV.pool.cars.push(g);CARV.pool.dirty=true;
 if(taxi){const sign=new THREE.Mesh(new THREE.BoxGeometry(.62,.16,.22),new THREE.MeshStandardMaterial({color:LOC.startsWith('abudhabi')?0xf0c020:0xd02020,emissive:LOC.startsWith('abudhabi')?0xf0c020:0xd02020,emissiveIntensity:.25,roughness:.4}));
  sign.position.set(0,cvBuild('sedan').S.ty[5]+.08,-.1);g.add(sign);g.__cvSign=sign}
 return g}
function cvPoolBuild(){const P=CARV.pool;if(!P||!P.dirty)return;P.dirty=false;if(P.ims)for(const im of P.ims)cityGroup.remove(im);P.ims=[];P.byType={};
 for(const g of P.cars){const t=g.__cv.type;(P.byType[t]=P.byType[t]||[]).push(g)}
 const I=new THREE.Matrix4();
 for(const t in P.byType){const list=P.byType[t],T=cvBuild(t),M=cvMats(),uk=['uk','scot'].includes(cvRegion()),n=list.length;
  const mk=(geo,m,cnt,cs)=>{const im=new THREE.InstancedMesh(geo,m,cnt);im.castShadow=cs;im.receiveShadow=m!==M.shadow;im.frustumCulled=false;im.userData.keepGeo=true;im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);if(m===M.shadow)im.renderOrder=-1;cityGroup.add(im);P.ims.push(im);return im};
  const body=[[T.body,M.paint,true],[T.glass,M.glass,false],[T.dark,M.dark,false],[T.tyres,M.dark,true],[T.head,M.head,false],[T.tail,M.tail,false],[cvPlateTint(T,uk),M.plate,false],[T.chrome,M.metal,false],[T.shadow,M.shadow,false]].map(([g,m,cs])=>mk(g,m,n,cs));
  const c=new THREE.Color();list.forEach((g,i)=>body[0].setColorAt(i,c.set(g.__cv.c)));
  const rimsR=mk(T.rimR,M.metal,n*2,false),rimsL=mk(T.rimL,M.metal,n*2,false);
  P.byType[t]={list,body,rimsR,rimsL,T}}}
const _cvM=new THREE.Matrix4(),_cvW=new THREE.Matrix4(),_cvQ=new THREE.Quaternion(),_cvV=new THREE.Vector3(),_cvS=new THREE.Vector3(1,1,1),_cvE=new THREE.Euler();
function cvFrame(){const now=performance.now()/1000,dt=Math.min(.1,now-(CARV.last||now));CARV.last=now;
 // her car: wheels spin with distance, front wheels steer
 if(typeof car!=='undefined'&&car&&car.userData.wheels){const u=car.userData,p=car.position;if(!u.lp)u.lp=p.clone();
  const dx=p.x-u.lp.x,dz=p.z-u.lp.z,fw=dx*Math.sin(car.rotation.y)+dz*Math.cos(car.rotation.y);u.lp.copy(p);
  const dyaw=angDiffCV(car.rotation.y,u.ly==null?car.rotation.y:u.ly);u.ly=car.rotation.y;u.spin=(u.spin||0)+fw/CAR_SPECS[u.cvType].r;
  const st=Math.abs(fw)>1e-4?Math.max(-.5,Math.min(.5,dyaw/(fw||1)*2.6)):(u.st||0)*.9;u.st=(u.st||0)+(st-(u.st||0))*Math.min(1,dt*10);
  for(const w of u.wheels){w.sp.rotation.x=u.spin;w.p.rotation.y=w.front?u.st:0}
  if(CARV.spot){const on=typeof night!=='undefined'&&night;CARV.spot.intensity=on?60:0;}}
 const P=CARV.pool;if(!P||P.city!==cityGroup)return;cvPoolBuild();
 for(const t in P.byType){const B=P.byType[t];if(!B.list)continue;const T=B.T;
  B.list.forEach((g,i)=>{const cv=g.__cv;g.updateMatrixWorld();_cvW.copy(g.matrixWorld);
   if(cv.last){const d=Math.hypot(g.position.x-cv.last.x,g.position.z-cv.last.z);if(d<5)cv.odo+=d}cv.last=(cv.last||new THREE.Vector3()).copy(g.position);
   for(const im of B.body)im.setMatrixAt(i,_cvW);
   let kR=0,kL=0;for(const [x,y,z,sx] of T.wheels){_cvE.set(cv.odo/T.S.r,0,0);_cvQ.setFromEuler(_cvE);_cvM.compose(_cvV.set(x,y,z),_cvQ,_cvS);_cvM.premultiply(_cvW);
    if(sx>0)B.rimsR.setMatrixAt(i*2+(kR++),_cvM);else B.rimsL.setMatrixAt(i*2+(kL++),_cvM)}});
  for(const im of B.body)im.instanceMatrix.needsUpdate=true;B.rimsR.instanceMatrix.needsUpdate=B.rimsL.instanceMatrix.needsUpdate=true}}
function angDiffCV(a,b){return Math.atan2(Math.sin(a-b),Math.cos(a-b))}
function carNightV16(on){const M=cvMats();M.head.emissiveIntensity=on?5:.6;M.tail.emissiveIntensity=on?1.7:.12;M.headP.emissiveIntensity=on?.05:.15;M.tailP.emissiveIntensity=on?.05:.12;
 if(CARV.pool)for(const g of CARV.pool.cars)if(g.__cvSign)g.__cvSign.material.emissiveIntensity=on?1.1:.25}
function cvHerCar(c){const g=mkCarV16(c,'coupe',true);
 const sp=new THREE.SpotLight(0xfff0d8,0,38,.62,.55,1.4);sp.position.set(0,.8,2.1);sp.target.position.set(0,0,12);g.add(sp,sp.target);CARV.spot=sp;return g}
{const _sn=setNight;setNight=function(on){_sn(on);carNightV16(on)}}
(function cvLoop(){try{cvFrame()}catch(e){console.warn('cars',e)}requestAnimationFrame(cvLoop)})();
mkCar=function(c){const t=['sedan','suv','hatch','sedan','suv'];return mkCarV16(c,t[((c>>5)^(c>>11)^(c>>17))%5],false)};
carNightV16(false);
