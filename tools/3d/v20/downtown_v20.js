// ---------- v20: Downtown Dubai in the Cartoon look ----------
// With Look = Cartoon, dubai_downtown swaps the OSM-extruded city, the shader Burj, the crafted 'dt' set (entrance,
// kiosk, rails, benches) and the generic palms/lamps/ground for the Blender-built town (tools/3d/kit/style_downtown_fn.py ->
// models/downtown_fn.glb, in GAME coordinates, added at the origin). Footprints and heights are the game's own collision
// (blds), so walking, driving, the rocket ride's course (rkPlan) and the lake (DTF.c) are unchanged. Kept as they were:
// the fountain jets, traffic, parked cars, people, hearts, lights and every mission thing.
// The GLB carries one mesh per material (Draco-compressed) plus prototypes the game instances
// itself: proto_rail_* / proto_bench_* at the old rails' and benches' spots, proto_lamp_* / proto_bush_* / proto_bushf_* at
// the spots listed in the 'dtfn_inst' node's extras. Palms, cars and people are the shared cartoon ones (people_v20.js).
// Night: materials whose names end in Lit (windows), the Burj and mall LED strips, lamps, lanterns and the signs glow
// when `night` is on; the lake gets soft underwater lights round the fountain jets.
const DTFN={mats:[],water:null,night:-1,built:null,glow:null,root:null};
const DTFN_GLOW={// material -> [colour, day intensity, night intensity]
 glassALit:[0xffc477,0,1.5],addrGLit:[0xffc477,0,1.5],glassBLit:[0xffc477,0,1.5],glassCLit:[0xffd08f,0,1.5],winLit:[0xffc067,0,1.7],shopLit:[0xffe2a8,.15,1.6],
 burjLit:[0xffd9a8,0,1.3],burjLed:[0xd8e8ff,0,3.2],mallLed:[0xffd38a,.2,3],sign:[0xffe2a8,.35,3],lampGlow:[0xfff1cf,.1,4],
 lantern:[0xffc160,.2,3.2],beacon:[0xff3020,2,4]};
// what the cartoon town replaces: the built city (ground, buildings, the old palms and lamps, the shader Burj, the dt set).
// Never: lights, traffic, hearts, the fountain, parked cars, people, or anything added after the city was built.
function dtfnHide(c){if(DTFN.built&&!DTFN.built.has(c))return false;if(c.isLight)return false;
 if(c.isGroup||c.type==='Group'||c.type==='Object3D')return /^dt_/.test(c.name||'')||!!c.userData.beacon;
 if(typeof DTF!=='undefined'&&DTF&&(c===DTF.col||c===DTF.pts))return false;if(traffic.includes(c)||hearts.includes(c))return false;
 if(typeof FNK!=='undefined'&&(c.userData.fn0||FNK.byFrom&&FNK.byFrom.has(c.geometry)))return false;// shared street props (palms, bushes...) in their cartoon twins
 const m=c.material,n=Array.isArray(m)?m.map(x=>x&&x.name||'').join(' '):(m&&m.name||'');if(/CV_|KitMat/.test(n))return false;return true}
{const _bc=buildCity;buildCity=function(){DTFN.built=null;const r=_bc.apply(this,arguments);DTFN.built=new Set(cityGroup.children);return r}}
// instancing helpers: one InstancedMesh per prototype part and per 120 m chunk (so the phone can skip chunks it can't see)
function dtfnInst(parts,mats,into){const ch={};
 for(const M of mats){const p=new THREE.Vector3().setFromMatrixPosition(M),k=Math.floor(p.x/120)+','+Math.floor(p.z/120);(ch[k]=ch[k]||[]).push(M)}
 for(const k in ch){const L=ch[k];for(const pm of parts){const im=new THREE.InstancedMesh(pm.geometry,pm.material,L.length);L.forEach((M,i)=>im.setMatrixAt(i,M));
   im.castShadow=true;im.receiveShadow=true;im.userData.keepGeo=true;im.computeBoundingSphere&&im.computeBoundingSphere();into.add(im)}}}
// quantized attributes can't be transformed in place: make a float copy for the prototypes
function dtfnFloat(g){const o=new THREE.BufferGeometry();for(const k in g.attributes){const a=g.attributes[k],n=a.itemSize,f=new Float32Array(a.count*n);
  for(let i=0;i<a.count;i++)for(let c=0;c<n;c++)f[i*n+c]=a.getComponent(i,c);o.setAttribute(k,new THREE.BufferAttribute(f,n))}if(g.index)o.setIndex(g.index);return o}
function dtfnPut(m){DTFN.root=m;DTFN.mats=[];const protos={},seen=new Set();
 m.traverse(o=>{if(!o.isMesh)return;const pm=/^proto_([a-z]+)_/.exec(o.name);if(pm){(protos[pm[1]]=protos[pm[1]]||[]).push(o);return}
  const mt=o.material;if(!seen.has(mt)){seen.add(mt);DTFN.mats.push(mt)}
  if(/pave|asphalt|grass|dash|curb|quay|pool/.test(mt.name))o.castShadow=false});
 for(const k in protos)for(const o of protos[k]){o.parent.remove(o);o.updateMatrix();o.geometry=dtfnFloat(o.geometry);o.geometry.applyMatrix4(o.matrix);const mt=o.material;if(!seen.has(mt)){seen.add(mt);DTFN.mats.push(mt)}}
 for(const mt of DTFN.mats){const n=mt.name.replace(/^dtfn_/,'');mt.userData.fnName=n;
  if(n==='railGlass'){mt.transparent=true;mt.opacity=.28;mt.depthWrite=false}
  if(/^glass|^win|^shop|^pool/.test(n))mt.envMapIntensity=.8;if(/^burj$|^burjLit/.test(n))mt.envMapIntensity=.6;
  if(DTFN_GLOW[n]){const g=DTFN_GLOW[n];mt.emissive=new THREE.Color(g[0]);mt.emissiveIntensity=g[1]}}
 // lamps and bushes at the spots stored in the GLB
 let ins={};m.traverse(o=>{if(o.userData&&o.userData.inst)try{ins=JSON.parse(o.userData.inst)}catch(e){}});
 const q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0);
 for(const k in ins)if(k!=='refl'&&protos[k]&&!(k==='lamp'&&LOC==='dubai_szr'))// SZR's road lamps are the shared cartoon ones
 dtfnInst(protos[k],ins[k].map(([x,z,a,s])=>new THREE.Matrix4().compose(new THREE.Vector3(x,0,z),q.setFromAxisAngle(Y,a),new THREE.Vector3(s,s,s))),m);
 DTFN.protos=protos;DTFN.railsDone=false;dtfnRails();
 // the lake: brighter, glossier water while the cartoon town is in
 try{if(LOC==='dubai_downtown'&&water&&water.material){const wm=water.material;DTFN.water={c:wm.color.getHex(),e:wm.envMapIntensity,n:wm.normalScale?wm.normalScale.clone():null}}}catch(e){}
 // soft underwater lights round the fountain jets (night only)
 try{if(LOC==='dubai_downtown'&&typeof DTF!=='undefined'&&DTF&&DTF.J){const J=DTF.J.filter((j,i)=>i%2===0);
   const gm=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{uA:{value:0}},
    vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}',
    fragmentShader:'uniform float uA;varying vec2 vUv;void main(){float d=length(vUv-.5)*2.;float a=pow(max(0.,1.-d),2.)*uA;gl_FragColor=vec4(vec3(.55,.85,1.)*a,a);}'});
   const im=new THREE.InstancedMesh(new THREE.PlaneGeometry(1,1).rotateX(-Math.PI/2),gm,J.length);const M=new THREE.Matrix4();
   J.forEach((j,i)=>{const s=j.big?16:10;M.makeScale(s,1,s);M.setPosition(j.x,-.66,j.z);im.setMatrixAt(i,M)});im.frustumCulled=false;im.renderOrder=2;im.userData.keepGeo=true;
   m.add(im);DTFN.glow=im}}catch(e){dbgNote('cartoon lake',e)}
 // night reflections: warm shimmering streaks on the water off the lit promenade (lamps, the souk's arcade, the mall)
 try{const pts=LOC==='dubai_downtown'?((DTC&&DTC.shore)||[]).filter((p,i)=>i%3===0):(ins.refl||[]).map(([x,z,nx,nz])=>({x,z,nx,nz}));if(pts.length){
   const U={uA:{value:0},uT:{value:0}};
   const rm=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:U,
    vertexShader:'varying vec2 vUv;varying float vS;void main(){vUv=uv;vS=instanceMatrix[3][0]*.37+instanceMatrix[3][2]*.71;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}',
    fragmentShader:'uniform float uA;uniform float uT;varying vec2 vUv;varying float vS;void main(){float along=1.-vUv.y;float across=abs(vUv.x-.5)*2.;'+
     'float w=.5+.5*sin(along*38.+uT*3.+vS)*sin(along*13.-uT*2.1+vS*1.7);float a=uA*(1.-along)*(1.-along)*(1.-across*across)*(.35+.65*w);gl_FragColor=vec4(vec3(1.,.78,.45)*a,a);}'});
   const g=new THREE.PlaneGeometry(1,1).rotateX(-Math.PI/2).translate(0,0,.5);const im=new THREE.InstancedMesh(g,rm,pts.length),M=new THREE.Matrix4(),q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0);
   pts.forEach((p,i)=>{q.setFromAxisAngle(Y,Math.atan2(p.nx,p.nz));M.compose(new THREE.Vector3(p.x+p.nx*.6,-.64,p.z+p.nz*.6),q,new THREE.Vector3(3.2,1,11));im.setMatrixAt(i,M)});
   im.frustumCulled=false;im.renderOrder=2;im.userData.keepGeo=true;m.add(im);DTFN.refl=im}}catch(e){dbgNote('cartoon lake',e)}
 DTFN.night=-1;dtfnTick()}
// the dt set's rails and benches can arrive after the city is built: copy their spots once they are there
function dtfnRails(){if(DTFN.railsDone||!DTFN.root)return;if(LOC!=='dubai_downtown'){DTFN.railsDone=true;return}const P=DTFN.protos,m=DTFN.root;
 const from=(...nms)=>{let best=null;for(const c of cityGroup.children)if(c.isInstancedMesh&&c.material&&nms.includes(c.material.name)&&(!best||c.count>best.count))best=c;
  if(!best)return[];const out=[];for(let i=0;i<best.count;i++){const M=new THREE.Matrix4();best.getMatrixAt(i,M);out.push(M)}return out};
 const r=from('DT_Glass','DT_Steel');if(!r.length)return;DTFN.railsDone=true;
 for(const c of cityGroup.children)if(c.visible&&c.isInstancedMesh&&c.material&&/^DT_/.test(c.material.name)){c.visible=false;FNP.hidden.push(c)}
 if(P.rail)dtfnInst(P.rail,r,m);if(P.bench)dtfnInst(P.bench,from('DT_Stone','DT_Wood'),m)}
function dtfnTick(){if(!DTFN.root||FNP.root!==DTFN.root)return;const n=night?1:0;if(!DTFN.railsDone)dtfnRails();
 try{if(water&&water.material&&DTFN.water){const wm=water.material;wm.color.setHex(n?0x10405a:0x1d8fb0);wm.envMapIntensity=n?.9:1.15}}catch(e){}
 if(DTFN.refl){DTFN.refl.visible=!!n;const u=DTFN.refl.material.uniforms;u.uA.value=n?.32:0;u.uT.value=performance.now()/1000}
 if(DTFN.glow){const sh=typeof DTF!=='undefined'&&DTF&&DTF.act||0;DTFN.glow.material.uniforms.uA.value=n?.55+Math.min(.45,sh/30):0;DTFN.glow.visible=!!n}
 if(n===DTFN.night)return;DTFN.night=n;
 for(const mt of DTFN.mats){const g=DTFN_GLOW[mt.userData.fnName];if(g)mt.emissiveIntensity=g[1+n]}}
function dtfnUndo(){try{if(water&&water.material&&DTFN.water){const wm=water.material;wm.color.setHex(DTFN.water.c);wm.envMapIntensity=DTFN.water.e}}catch(e){}
 DTFN.root=null;DTFN.glow=null;DTFN.refl=null;DTFN.water=null;DTFN.mats=[]}
fnPlace('dubai_downtown',{url:'models/downtown_fn.glb',hide:dtfnHide,put:dtfnPut,undo:dtfnUndo});
// Sheikh Zayed Road / Al Barsha: the same hook (style_szr_fn.py -> models/szr_fn.glb): Mall of the Emirates with Ski Dubai,
// the Metro viaduct and station, the towers; palms, cars and people are the shared cartoon ones
fnPlace('dubai_szr',{url:'models/szr_fn.glb',hide:dtfnHide,put:dtfnPut,undo:dtfnUndo});
// Dubai Marina and JBR (style_marina_fn.py -> models/marina_fn.glb): towers, the Marina Walk with rails, lamps and benches,
// moored yachts and boats, the beach; the marina water is the game's
fnPlace('dubai_marina',{url:'models/marina_fn.glb',hide:dtfnHide,put:dtfnPut,undo:dtfnUndo});
fnPlace('dubai_hills',{url:'models/hills_fn.glb',hide:dtfnHide,put:dtfnPut,undo:dtfnUndo});
{const _lt=lookTick;lookTick=function(){_lt();if(DTFN.root)try{dtfnTick()}catch(e){dbgNote('cartoon place',e)}}}
