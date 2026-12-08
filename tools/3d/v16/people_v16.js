// ---------- People v16: real figures on Juju's skeleton (replaces the capsule stand-ins) ----------
// Every NPC is a procedurally modelled body (head, face, hair, clothes, hands, shoes) skinned onto a copy of
// Juju's Mixamo skeleton, so they breathe, shift weight and walk with her animations. One draw call each.
const PPL={clips:null,ref:null,geo:{},list:[],peds:[],pedKey:null,mat:null,tmp:new THREE.Vector3()};
const PPL_IDLEW=.42; // Juju's idle clip slouches with bent knees (her long skirt hides it); a partial blend keeps NPCs standing tall
const PPL_LOOKS={
 moomoo:{male:1,hair:'short',build:1.08,top:'#3f6fd0',sleeve:'short',bottom:'trousers',beard:1},
 baba:{male:1,hair:'short',build:1.1,top:'#5cb06d',sleeve:'short',bottom:'trousers',grey:.35,beard:1,belly:1},
 mama:{hair:'bun',top:'#c98adf',sleeve:'long',bottom:'skirt',skirtLen:.95,hairCol:'#6a6a6a'},
 fadwa:{hair:'long',top:'#e2637a',sleeve:'long',bottom:'trousers'},
 nour:{hair:'long',top:'#f4c95d',sleeve:'long',bottom:'skirt',skirtLen:.9,coat:'#7a5a44'},
 hazel:{hair:'pony',top:'#7be0a3',sleeve:'long',bottom:'trousers',coat:'#2f4f6f'},
 rhiannon:{hair:'long',top:'#8ecae6',sleeve:'long',bottom:'skirt',skirtLen:.6,coat:'#6d3b4a'},
 chloe:{hair:'pony',top:'#f28ab2',sleeve:'short',bottom:'trousers'},
 adnoc_recruiter:{hair:'bun',top:'#2f6fd0',sleeve:'long',bottom:'trousers',blazer:1}
};
function pplInit(){if(PPL.ref||!window.HERG)return !!PPL.ref;
 PPL.clips={};for(const c of HERG.animations){const k=['Idle','Walk','Nod'].find(n=>c.name.toLowerCase().includes(n.toLowerCase()));if(k)PPL.clips[k]=c}
 PPL.mat=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.68,metalness:0,envMapIntensity:.55});
 PPL.mat.onBeforeCompile=sh=>{ // gentle skin/cloth sheen + soft wrap lighting so faces never go black
  sh.fragmentShader=sh.fragmentShader.replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.indirectDiffuse+=diffuseColor.rgb*.06;')};
 PPL.ref=pplRig();return true}
// a fresh copy of the bones, posed on Idle frame 0 (the pose all body geometry is authored in)
function pplRig(){const src=HERG.scene,save=[src.position.clone(),src.quaternion.clone(),src.scale.clone()];
 src.position.set(0,0,0);src.quaternion.identity();src.scale.set(1,1,1);src.updateMatrixWorld(true);
 let HM=null;src.traverse(o=>{if(o.isSkinnedMesh&&!HM)HM=o});
 const Mloc=HM.matrixWorld.clone(),BI=HM.bindMatrixInverse.clone(),inv=new Map();HM.skeleton.bones.forEach((b,i)=>inv.set(b.name,HM.skeleton.boneInverses[i]));
 const r=src.clone(true);src.position.copy(save[0]);src.quaternion.copy(save[1]);src.scale.copy(save[2]);src.updateMatrixWorld(true);
 const rm=[];r.traverse(o=>{if(o.isMesh)rm.push(o)});for(const o of rm)o.parent.remove(o);
 // put every bone exactly where Juju's skin was bound, so animations deform these bodies the way they deform hers
 r.updateMatrixWorld(true);const bones=[],W=new THREE.Matrix4(),PI=new THREE.Matrix4();
 r.traverse(o=>{if(!o.isBone)return;bones.push(o);const bi=inv.get(o.name);if(!bi)return;
  W.copy(bi).invert().premultiply(BI).premultiply(Mloc);o.parent.updateWorldMatrix(true,false);PI.copy(o.parent.matrixWorld).invert();
  o.matrix.multiplyMatrices(PI,W);o.matrix.decompose(o.position,o.quaternion,o.scale);o.updateMatrixWorld(true)});
 r.updateMatrixWorld(true);return {root:r,bones}}
// after binding, swing the A-pose arms down to hang by the sides: this becomes the resting pose the idle blends over
function pplRelaxArms(r,k=.62){const down=new THREE.Vector3(0,-1,0),q=new THREE.Quaternion(),pq=new THREE.Quaternion(),wq=new THREE.Quaternion(),a=new THREE.Vector3(),b=new THREE.Vector3();
 for(const S of ['Left','Right']){const arm=pplBone(r,S+'Arm'),fa=pplBone(r,S+'ForeArm');r.root.updateMatrixWorld(true);arm.getWorldPosition(a);fa.getWorldPosition(b);
  const d=b.sub(a).normalize(),t=d.clone().lerp(down,k).normalize();q.setFromUnitVectors(d,t);
  arm.getWorldQuaternion(wq);arm.parent.getWorldQuaternion(pq);arm.quaternion.copy(pq.invert().multiply(q.multiply(wq)))}
 r.root.updateMatrixWorld(true)}
function pplBone(R,n){return R.bones.find(b=>b.name==='mixamorig'+n)}
// ---- geometry kit: every part carries colour + skin weights ----
function pplKit(R){const parts=[],idx=n=>R.bones.indexOf(pplBone(R,n)),P=n=>{const v=new THREE.Vector3();pplBone(R,n).getWorldPosition(v);return v};
 const F=P('LeftToe_End').add(P('RightToe_End')).multiplyScalar(.5).sub(P('LeftFoot').add(P('RightFoot')).multiplyScalar(.5));F.y=0;F.normalize();
 const UP=new THREE.Vector3(0,1,0),RT=new THREE.Vector3().crossVectors(UP,F).normalize(); // RT points to her left
 function push(g,col,wf){g.deleteAttribute('uv');const p=g.attributes.position,n=p.count,c=new Float32Array(n*3),si=new Uint16Array(n*4),sw=new Float32Array(n*4),C=new THREE.Color(col),v=new THREE.Vector3();
  for(let i=0;i<n;i++){v.fromBufferAttribute(p,i);const w=wf(v,i);let k=0;for(const [b,x] of w){if(k<4){si[i*4+k]=b;sw[i*4+k]=x;k++}}
   let s=0;for(let j=0;j<4;j++)s+=sw[i*4+j];for(let j=0;j<4;j++)sw[i*4+j]/=s||1;
   const shade=w.shade?w.shade:1;c[i*3]=C.r*shade;c[i*3+1]=C.g*shade;c[i*3+2]=C.b*shade}
  g.setAttribute('color',new THREE.BufferAttribute(c,3));g.setAttribute('skinIndex',new THREE.BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(sw,4));parts.push(g.index?g.toNonIndexed():g)}
 // oriented ellipsoid: centre, radii along (RT,UP,F) unless axis given
 function blob(c,rx,ry,rz,col,bones,opt={}){const g=new THREE.SphereGeometry(1,opt.seg||14,opt.rings||10,0,Math.PI*2,opt.t0||0,opt.t1||Math.PI);
  const ax=opt.axis||UP,bx=opt.side||RT,fz=new THREE.Vector3().crossVectors(bx,ax).normalize(),M=new THREE.Matrix4().makeBasis(bx,ax,fz);
  g.scale(rx,ry,rz);g.applyMatrix4(M);g.translate(c.x,c.y,c.z);push(g,col,()=>bones);return g}
 // tapered tube a->b, weights blend from ba to bb along its length
 function tube(a,b,r0,r1,col,ba,bb,opt={}){const d=b.clone().sub(a),L=d.length(),g=new THREE.CylinderGeometry(1,1,L,opt.seg||12,opt.rings||6,false);
  const p=g.attributes.position,v=new THREE.Vector3();for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const t=v.y/L+.5,r=r0+(r1-r0)*t;p.setXYZ(i,v.x*r*(opt.sx||1),v.y,v.z*r*(opt.sz||1))}
  g.computeVertexNormals();const q=new THREE.Quaternion().setFromUnitVectors(UP,d.clone().normalize());g.applyQuaternion(q);g.translate((a.x+b.x)/2,(a.y+b.y)/2,(a.z+b.z)/2);
  const A=idx(ba),B=bb?idx(bb):A,bl=opt.blend==null?.7:opt.blend;
  push(g,col,v=>{const t=Math.max(0,Math.min(1,v.clone().sub(a).dot(d)/(L*L)));const w=bb?Math.max(0,(t-bl)/(1-bl))*.5:0;return [[A,1-w],[B,w]]});
  if(!opt.noCap){blob(a,r0,r0,r0,col,[[A,1]],{seg:10,rings:6});blob(b,r1,r1,r1,col,[[B,bb?.5:1],[A,bb?.5:0]],{seg:10,rings:6})}}
 // ring-lofted shape (torso / skirt / robe): rings [{y, rx, rzF, rzB, off}] around a vertical axis through (cx,cz)
 function loft(rings,col,wf,opt={}){const S=opt.seg||20,pos=[],ind=[];const c0=opt.c||new THREE.Vector3();
  rings.forEach((r,j)=>{for(let i=0;i<=S;i++){const a=i/S*Math.PI*2,sx=Math.sin(a),cz=Math.cos(a),rz=cz>0?r.rzF:r.rzB,o=r.off||0;
   const v=c0.clone().addScaledVector(RT,sx*r.rx).addScaledVector(F,cz*rz+o);v.y=r.y;pos.push(v.x,v.y,v.z)}});
  for(let j=0;j<rings.length-1;j++)for(let i=0;i<S;i++){const a=j*(S+1)+i,b=a+S+1;ind.push(a,b,a+1,a+1,b,b+1)}
  if(opt.capTop){const t=rings.length-1,ci=pos.length/3,r=rings[t];const v=c0.clone();v.y=r.y+(opt.capTop||0);pos.push(v.x,v.y,v.z);for(let i=0;i<S;i++)ind.push(t*(S+1)+i,ci,t*(S+1)+i+1)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(ind);g.computeVertexNormals();
  if(opt.flip){const ix=g.index.array;for(let i=0;i<ix.length;i+=3){const t=ix[i];ix[i]=ix[i+1];ix[i+1]=t}g.computeVertexNormals()}
  g.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(pos.length/3*2),2));push(g,col,wf)}
 return {parts,idx,P,F,UP,RT,blob,tube,loft}}
function pplLook(n){const base=PPL_LOOKS[n.id]||{},c=n.colors||{};
 return Object.assign({skin:c.skin||'#e0b090',hairCol:c.hair||'#2a1c14',top:c.top||'#8899aa',bot:c.bottom||'#333a45',shoe:c.shoes||'#3a2b3a',hair:'long',sleeve:'long',bottom:'trousers'},base,base.hairCol?{}:{},{hairCol:base.hairCol||c.hair||'#2a1c14',top:base.top||c.top||'#8899aa'})}
function pplBuild(L){const R=PPL.ref,K=pplKit(R),{P,F,UP,RT,blob,tube,loft,idx}=K;const m=L.male?1:0,b=L.build||1;
 const sk=L.skin,hc=L.hairCol,tp=L.top,bt=L.bot,sh=L.shoe,coat=L.coat,robe=L.robe;
 const hip=P('Hips'),sp1=P('Spine1'),sp2=P('Spine2'),nk=P('Neck'),hd=P('Head'),ht=P('HeadTop_End');
 const iH=idx('Hips'),iS=idx('Spine'),iS1=idx('Spine1'),iS2=idx('Spine2'),iN=idx('Neck'),iHd=idx('Head');
 const cx=hip.clone();cx.y=0;
 // ---- torso: lofted from hips to neck, weights follow the spine chain
 const sY=[hip.y-.06,hip.y+.02,P('Spine').y,sp1.y,sp2.y,sp2.y+.06,nk.y-.015];
 const W=(1+.12*m)*b,chest=m?1:1.08;
 const tor=[{y:sY[0],rx:.155*W*(m?.95:1.08),rzF:.1,rzB:.11},{y:sY[1],rx:.15*W*(m?.95:1.06),rzF:.095,rzB:.105},{y:sY[2],rx:(m?.142:.128)*W,rzF:.09+(L.belly?.05:0),rzB:.085},
  {y:sY[3],rx:(m?.152:.134)*W,rzF:.098*chest+(L.belly?.04:0),rzB:.09},{y:sY[4],rx:(m?.168:.142)*W,rzF:.1*chest,rzB:.09},{y:sY[5],rx:(m?.17:.142)*W,rzF:.085,rzB:.085},{y:sY[6],rx:.07,rzF:.05,rzB:.055}];
 const torC=hip.clone();torC.y=0;const spineW=v=>{const y=v.y;const ch=[[iH,hip.y],[iS,P('Spine').y],[iS1,sp1.y],[iS2,sp2.y],[iN,nk.y]];
  for(let i=0;i<ch.length-1;i++){if(y<=ch[i+1][1]){const t=Math.max(0,Math.min(1,(y-ch[i][1])/(ch[i+1][1]-ch[i][1])));return [[ch[i][0],1-t],[ch[i+1][0],t]]}}return [[iN,1]]};
 const jacket=coat||(L.blazer?'#24324f':null);
 loft(tor,jacket||tp,spineW,{c:torC,capTop:.02});
 if(jacket){ // open front shows the top underneath
  loft(tor.slice(1,5).map(r=>({y:r.y,rx:r.rx*.42,rzF:r.rzF+.006,rzB:.01})),tp,spineW,{c:torC.clone().addScaledVector(F,.004)})}
 // neck + head
 tube(nk.clone().addScaledVector(UP,-.02),hd.clone().addScaledVector(UP,.03),.045*(m?1.12:1),.042*(m?1.1:1),sk,'Neck','Head',{noCap:1,blend:.5});
 const hc0=hd.clone().addScaledVector(UP,(ht.y-hd.y)*.42).addScaledVector(F,.012);const HR=[.083*(m?1.03:1),.108,.098];
 blob(hc0,HR[0],HR[1],HR[2],sk,[[iHd,1]],{seg:18,rings:14});
 // face: nose, eyes, brows, lips, ears
 const fc=hc0.clone().addScaledVector(F,HR[2]*.93);
 blob(fc.clone().addScaledVector(UP,-.012).addScaledVector(F,.012),.012,.02,.016,sk,[[iHd,1]],{seg:8,rings:6});
 for(const s of [-1,1]){const e=hc0.clone().addScaledVector(RT,s*.031).addScaledVector(UP,.012).addScaledVector(F,HR[2]*.86);
  blob(e,.017,.011,.006,'#f6f1ea',[[iHd,1]],{seg:10,rings:6});blob(e.clone().addScaledVector(F,.004),.0095,.0095,.004,'#2a1a12',[[iHd,1]],{seg:8,rings:6});
  blob(e.clone().addScaledVector(UP,.019).addScaledVector(F,.002),.017,.004,.005,hc,[[iHd,1]],{seg:8,rings:4});
  blob(hc0.clone().addScaledVector(RT,s*HR[0]*.98).addScaledVector(UP,-.005),.012,.022,.016,sk,[[iHd,1]],{seg:8,rings:6})}
 blob(fc.clone().addScaledVector(UP,-.046).addScaledVector(F,-.004),.019,.006,.006,m?'#a8685a':'#c25d68',[[iHd,1]],{seg:10,rings:4});
 if(L.beard){const g=L.grey?new THREE.Color(hc).lerp(new THREE.Color('#bdbdbd'),L.grey).getStyle():hc;
  blob(hc0.clone().addScaledVector(UP,-.055).addScaledVector(F,.045),.072,.05,.06,g,[[iHd,1]],{t0:Math.PI*.45,t1:Math.PI*.55,seg:16,rings:6})}
 // hair: caps tilt back so the hairline sits above the forehead and falls lower at the nape
 const HA=UP.clone().addScaledVector(F,-.5).normalize();
 const hcol=L.grey&&!L.beard?new THREE.Color(hc).lerp(new THREE.Color('#c8c8c8'),L.grey).getStyle():hc;
 if(L.cover){ // shayla / ghutra
  blob(hc0.clone().addScaledVector(UP,.012).addScaledVector(F,-.008),HR[0]*1.18,HR[1]*1.1,HR[2]*1.12,L.cover,[[iHd,1]],{seg:18,rings:12,t1:Math.PI*.72});
  tube(hc0.clone().addScaledVector(F,-.03),sp2.clone().addScaledVector(F,-.08).addScaledVector(UP,-.02),.1,.16,L.cover,'Head','Spine2',{sz:.55,blend:.2,noCap:1});
  if(L.agal)tube(hc0.clone().addScaledVector(UP,.06).addScaledVector(RT,-.09),hc0.clone().addScaledVector(UP,.06).addScaledVector(RT,.09),.012,.012,'#1a1a1a','Head',null,{});
 }else if(L.hair==='short'){
  blob(hc0.clone().addScaledVector(UP,.012).addScaledVector(F,-.012),HR[0]*1.07,HR[1]*1.0,HR[2]*1.07,hcol,[[iHd,1]],{seg:18,rings:10,t1:Math.PI*.5,axis:HA});
  blob(hc0.clone().addScaledVector(F,-.03).addScaledVector(UP,-.005),HR[0]*1.03,HR[1]*.82,HR[2]*.8,hcol,[[iHd,1]],{seg:14,rings:8,t1:Math.PI*.7});
 }else{
  blob(hc0.clone().addScaledVector(UP,.008).addScaledVector(F,-.008),HR[0]*1.11,HR[1]*1.04,HR[2]*1.1,hcol,[[iHd,1]],{seg:18,rings:12,t1:Math.PI*.52,axis:HA});
  // side-swept fringe framing the face
  blob(hc0.clone().addScaledVector(UP,.07).addScaledVector(F,.05).addScaledVector(RT,.02),.07,.022,.04,hcol,[[iHd,1]],{seg:12,rings:6});
  blob(hc0.clone().addScaledVector(F,-.03),HR[0]*1.1,HR[1]*1.0,HR[2]*.92,hcol,[[iHd,1]],{seg:16,rings:10,t0:Math.PI*.2,t1:Math.PI*.9});
  if(L.hair==='long'){ // falls to the shoulder blades, swings with the upper spine
   const a=hc0.clone().addScaledVector(F,-.055).addScaledVector(UP,-.02),bb=sp2.clone().addScaledVector(F,-.11).addScaledVector(UP,-.07);
   tube(a,bb,.085,.075,hcol,'Head','Spine2',{sz:.5,blend:.25});
   for(const s of [-1,1])tube(hc0.clone().addScaledVector(RT,s*.07).addScaledVector(UP,-.01).addScaledVector(F,-.01),nk.clone().addScaledVector(RT,s*.085).addScaledVector(UP,-.04).addScaledVector(F,-.02),.03,.026,hcol,'Head','Neck',{sz:.7,blend:.3})}
  if(L.hair==='bun')blob(hc0.clone().addScaledVector(F,-.1).addScaledVector(UP,.02),.045,.042,.04,hcol,[[iHd,1]],{seg:12,rings:8});
  if(L.hair==='pony'){blob(hc0.clone().addScaledVector(F,-.1).addScaledVector(UP,.03),.025,.025,.025,hcol,[[iHd,1]]);
   tube(hc0.clone().addScaledVector(F,-.11).addScaledVector(UP,.02),nk.clone().addScaledVector(F,-.12).addScaledVector(UP,-.06),.03,.012,hcol,'Head','Neck',{blend:.2})}
 }
 // arms: shoulder ball, sleeves, hands with a thumb
 const armCol=jacket||(L.sleeve==='long'||robe?tp:sk);
 for(const S of ['Left','Right']){const sh0=P(S+'Shoulder'),a0=P(S+'Arm'),e=P(S+'ForeArm'),h=P(S+'Hand'),hm=P(S+'HandMiddle1'),th=P(S+'HandThumb2');
  const cl=jacket||robe||tp,ra=(m?.05:.043)*b;
  blob(a0.clone().addScaledVector(UP,-.004),ra*1.06,ra*1.0,ra*1.05,cl,[[idx(S+'Arm'),.6],[iS2,.4]],{seg:12,rings:8});
  tube(a0,e,ra,ra*.82,L.sleeve==='short'&&!jacket&&!robe?cl:armCol,S+'Arm',S+'ForeArm',{blend:.75});
  if(L.sleeve==='short'&&!jacket&&!robe){tube(a0,a0.clone().lerp(e,.45),ra*1.1,ra*.98,cl,S+'Arm',null,{noCap:1})}
  const fCol=L.sleeve==='long'||jacket||robe?armCol:sk;tube(e,h,ra*.8,ra*.62,fCol,S+'ForeArm',S+'Hand',{blend:.8});
  if(L.sleeve==='long'||jacket||robe)blob(h.clone().lerp(e,.08),ra*.7,ra*.7,ra*.7,armCol,[[idx(S+'ForeArm'),.5],[idx(S+'Hand'),.5]],{seg:10,rings:6});
  const hc1=h.clone().lerp(hm,.6),hd2=hm.clone().sub(h).normalize();
  blob(hc1,.03*(m?1.1:1),.042*(m?1.1:1),.016,sk,[[idx(S+'Hand'),1]],{axis:hd2,side:new THREE.Vector3().crossVectors(hd2,F).normalize(),seg:10,rings:8});
  tube(h.clone().lerp(th,.3),th,.011,.009,sk,S+'Hand',S+'HandThumb2',{seg:6,rings:2})}
 // legs
 const skirt=L.bottom==='skirt'||robe,legCol=skirt?(robe?robe:bt):(L.bottom==='shorts'?sk:bt);
 for(const S of ['Left','Right']){const u=P(S+'UpLeg'),k=P(S+'Leg'),f=P(S+'Foot'),t=P(S+'ToeBase'),te=P(S+'Toe_End');
  const rl=(m?.072:.07)*b;tube(u.clone().addScaledVector(UP,.04),k,rl,rl*.72,legCol,S+'UpLeg',S+'Leg',{blend:.78});
  tube(k,f.clone().addScaledVector(UP,.02),rl*.72,rl*.5,skirt?(robe?robe:sk):legCol,S+'Leg',S+'Foot',{blend:.82});
  if(L.bottom==='trousers'&&!robe)tube(f.clone().addScaledVector(UP,.06),f.clone().addScaledVector(UP,.0),rl*.6,rl*.62,bt,S+'Leg',S+'Foot',{noCap:1,blend:.2});
  // shoe: heel + toe
  const fm=f.clone().lerp(t,.55);fm.y=.045;const toe=te.clone();toe.y=.035;
  blob(fm,.045,.045,.09,sh,[[idx(S+'Foot'),1]],{seg:12,rings:8});blob(toe.clone().lerp(fm,.55),.042,.035,.07,sh,[[idx(S+'ToeBase'),.7],[idx(S+'Foot'),.3]],{seg:12,rings:8})}
 if(skirt){ // skirt / robe: each side follows its own thigh so it swings with the walk
  const len=robe?1:(L.skirtLen||.9),top=hip.y+.02,bot=P('LeftFoot').y+(1-len)*(P('LeftLeg').y-P('LeftFoot').y)*1.6+.06;
  const n=7,rs=[];for(let j=0;j<n;j++){const t=j/(n-1),y=top+(bot-top)*t;const flare=(robe?.2:.17)+t*(robe?.1:.14)*len;rs.push({y,rx:flare*W*(m?1:1.05),rzF:flare*.78,rzB:flare*.86})}
  const iL=idx('LeftUpLeg'),iR=idx('RightUpLeg'),iLL=idx('LeftLeg'),iRL=idx('RightLeg');const kY=P('LeftLeg').y;
  loft(rs.reverse(),robe||bt,v=>{const t=Math.max(0,Math.min(1,(top-v.y)/(top-bot))),s=v.clone().sub(cx).dot(RT),side=Math.max(0,Math.min(1,.5+s/.22));
   const legW=Math.min(.85,t*1.1),lw=v.y<kY?Math.min(.5,(kY-v.y)*1.5):0;
   return [[iH,1-legW],[iL,legW*side*(1-lw)],[iR,legW*(1-side)*(1-lw)],[side>.5?iLL:iRL,legW*lw]]},{c:cx,seg:22,flip:1});
  if(robe&&jacket==null){} }
 if(L.bag){const s=P('RightArm').clone().addScaledVector(F,-.02);tube(s,P('LeftUpLeg').clone().addScaledVector(RT,.12).addScaledVector(UP,.05),.008,.008,'#3a2a22','Spine2','Hips',{seg:5,rings:3});
  blob(P('LeftUpLeg').clone().addScaledVector(RT,.15).addScaledVector(UP,.02),.03,.09,.11,L.bag,[[iH,1]],{seg:10,rings:6})}
 const g=mergeGeometries(K.parts,false);g.computeBoundingSphere();return g}
function pplMake(L,key){if(!pplInit())return null;const geo=PPL.geo[key]||(PPL.geo[key]=pplBuild(L));
 const r=pplRig();const mesh=new THREE.SkinnedMesh(geo,PPL.mat);mesh.castShadow=true;mesh.receiveShadow=true;mesh.frustumCulled=false;mesh.userData.keepGeo=true;
 r.root.add(mesh);r.root.updateMatrixWorld(true);mesh.bind(new THREE.Skeleton(r.bones),mesh.matrixWorld);
 pplRelaxArms(r);
 const mx=new THREE.AnimationMixer(r.root),A={};for(const k in PPL.clips){A[k]=mx.clipAction(PPL.clips[k]);}
 A.Idle.setEffectiveWeight(PPL_IDLEW);A.Idle.play();A.Idle.time=Math.random()*PPL.clips.Idle.duration;A.Idle.timeScale=.85+Math.random()*.25;
 const g=new THREE.Group();g.add(r.root);if(L.height)r.root.scale.setScalar(L.height);
 g.userData.ppl={mx,A,mode:'idle',mesh};PPL.list.push(g);return g}
function personV16(n){const L=pplLook(n);const g=pplMake(L,'npc:'+n.id);if(!g)return null;g.userData.dom=domTag(n.name);return g}
// ---- ambient pedestrians along footpaths ----
const PPL_PEDLOC={dubai_marina:12,dubai_downtown:12,dubai_szr:8,abudhabi_noya:6,abudhabi_yasmall:8,abudhabi_corniche:6,abudhabi_saadiyat:6,london_westend:14,london_westminster:12,germany:12,edinburgh_oldtown:8,leicester:4,amman:6,dubai_oasis:6,dubai_hills:5};
function pplRandLook(rng,region){const pick=a=>a[Math.floor(rng()*a.length)];
 const skins=['#f2d3b0','#e6b58c','#d9a679','#c08a5e','#8d5a3b','#f0cba6','#b07850'],hairs=['#1c130d','#2a1c14','#3a2a1a','#5a3a22','#8a5a2a','#c9a24a','#2b2b2b'];
 const gulf=region==='gulf',cold=region==='uk'||region==='scot'||region==='eu';const male=rng()<.5;
 if(gulf&&rng()<.38){return male?{male:1,skin:pick(skins.slice(1,5)),hairCol:'#1c130d',cover:'#f7f5f0',agal:rng()<.6,robe:'#f4f2ec',top:'#f4f2ec',bot:'#f4f2ec',shoe:'#5a4030',sleeve:'long',beard:rng()<.7,hair:'short',build:1+rng()*.08}
  :{skin:pick(skins.slice(0,5)),hairCol:'#111',cover:'#141416',robe:'#141416',top:'#141416',bot:'#141416',shoe:'#1a1a1a',sleeve:'long',hair:'long',bag:rng()<.5?pick(['#b08a5a','#e8d8c0','#7a2030']):null}}
 const tops=cold?['#2f3e52','#5a3d33','#6b6f78','#3f5a44','#8a2f3a','#c9b79a','#24324f','#1f1f24']:['#f4f2ec','#9cc7e8','#e8b4b8','#f2d16b','#7fb7a4','#ffffff','#c7d3e0','#e9967a'];
 const bots=cold?['#22262e','#3b4252','#2d3a4f','#5c4a3a']:['#2d3a4f','#c8b89a','#3b4252','#e8e0d0','#22262e'];
 const L={male,skin:pick(skins),hairCol:pick(hairs),top:pick(tops),bot:pick(bots),shoe:pick(['#2a2a2a','#f0f0f0','#5a4030','#3a2b3a']),sleeve:cold||rng()<.5?'long':'short',bottom:male?'trousers':(rng()<.4?'skirt':'trousers'),skirtLen:.75+rng()*.25,
  hair:male?'short':pick(['long','long','bun','pony']),beard:male&&rng()<.35,build:male?1+rng()*.1:.96+rng()*.08,height:male?1.02+rng()*.06:.96+rng()*.06};
 if(cold&&rng()<.6)L.coat=pick(['#2b2f38','#4a3b30','#6d5a45','#1f2a3a','#5a2a30','#7a7a70']);
 if(!male&&rng()<.35)L.bag=pick(['#3a2a22','#b08a5a','#7a2030','#1f1f1f']);
 if(!male&&gulf&&rng()<.35)L.cover=pick(['#e8d8c8','#6a4a5a','#20304a','#d8c0b0']);
 return L}
function pplRegion(){return LOC.startsWith('dubai')||LOC.startsWith('abudhabi')?'gulf':LOC.startsWith('london')||LOC==='leicester'?'uk':LOC.startsWith('edinburgh')?'scot':LOC==='germany'?'eu':'lev'}
function pplPeds(){const key=cityGroup.uuid+LOC;if(PPL.pedKey===key)return;PPL.pedKey=key;PPL.peds=[];
 const want=PPL_PEDLOC[LOC]||0;if(!want||!CITY||!CITY.footLines||!pplInit())return;
 let s=0;for(const ch of LOC)s=(s*31+ch.charCodeAt(0))>>>0;const rng=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296};
 const sp=CITY.spawn,segs=[];
 for(const l of CITY.footLines)for(let i=0;i<l.length-1;i++){const a=l[i],b=l[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1]),mx=(a[0]+b[0])/2,mz=(a[1]+b[1])/2,d=Math.hypot(mx-sp[0],mz-sp[1]);
  if(L>8&&d>8&&d<170&&okSpot(a[0],a[1],.8)&&okSpot(b[0],b[1],.8)&&okSpot(mx,mz,.8))segs.push([a,b,L])}
 if(!segs.length)return;const region=pplRegion(),looks=[];
 for(let i=0;i<Math.min(6,want);i++)looks.push(pplRandLook(rng,region));
 for(let i=0;i<want;i++){const sg=segs[Math.floor(rng()*segs.length)],li=i%looks.length;const g=pplMake(looks[li],'ped:'+region+':'+LOC+':'+li);if(!g)break;
  const t=rng(),side=(rng()<.5?-1:1)*.7;const u=g.userData.ppl;u.ped={a:sg[0],b:sg[1],L:sg[2],t,dir:rng()<.5?1:-1,side,speed:1.05+rng()*.35,pause:0};
  u.mode='walk';u.A.Idle.stop();u.A.Walk.play();u.A.Walk.time=rng();u.A.Walk.timeScale=u.ped.speed/1.25;
  cityGroup.add(g);PPL.peds.push(g)}}
function pplTick(dt){if(!PPL.list.length)return;const P=her.position,cam=camera.position;
 PPL.list=PPL.list.filter(g=>{let o=g;while(o.parent)o=o.parent;return o===scene});
 for(const g of PPL.list){const u=g.userData.ppl,d=Math.hypot(g.position.x-cam.x,g.position.z-cam.z);
  g.visible=d<(u.ped?140:400);if(!g.visible)continue;
  if(u.ped){const p=u.ped,near=Math.hypot(g.position.x-P.x,g.position.z-P.z)<1.6;
   if(p.pause>0||near){p.pause=Math.max(0,p.pause-dt);if(u.mode!=='idle'){u.A.Walk.stop();u.A.Idle.reset().setEffectiveWeight(PPL_IDLEW).play();u.mode='idle'}}
   else{if(u.mode!=='walk'){u.A.Idle.stop();u.A.Walk.reset().fadeIn(.25).play();u.mode='walk'}
    p.t+=p.dir*p.speed*dt/p.L;if(p.t>1||p.t<0){p.t=Math.max(0,Math.min(1,p.t));p.dir*=-1;p.pause=1+Math.random()*3}}
   const dx=(p.b[0]-p.a[0])/p.L,dz=(p.b[1]-p.a[1])/p.L,x=p.a[0]+(p.b[0]-p.a[0])*p.t+(-dz)*p.side*p.dir,z=p.a[1]+(p.b[1]-p.a[1])*p.t+dx*p.side*p.dir;
   g.position.set(x,typeof groundAt==='function'?groundAt(x,z):0,z);g.rotation.y=angLerp(g.rotation.y,Math.atan2(dx*p.dir,dz*p.dir),Math.min(1,dt*6))}
  if(d<70||u.ped&&d<90)u.mx.update(dt);else if(Math.random()<.1)u.mx.update(dt*10)}}
