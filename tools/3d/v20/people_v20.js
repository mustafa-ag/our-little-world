// ---------- v20 people: the things that appear in every place, in the Cartoon look (Menu → Look = Cartoon) ----------
// Swapped in globally while FN.on, restored by fnSet(false); Bright and Realistic are untouched.
//  - NPCs: models/kit_people_fn.glb (tools/3d/kit/style_people_fn.py): chunky toy bodies with big heads and glossy eyes,
//    proper hands, sneakers with soles, kandura / abaya / hijab / ghutra, coats, scarves, winter hats, glasses, a wrap.
//    Same skeleton, part names and colour slots as kit_people.glb, so the same bake, animations and 2 LODs apply.
//    Family looks (FN_FAM): Mama (blonde bun, round glasses, dark blue, blue wrap), Baba (clean-shaven, black hair),
//    Fadwa (hijab), Shan and Nor (for when they are placed). Juju and Moomoo are not touched.
//  - Cars: models/kit_cars_fn.glb (style_cars_fn.py): bubbly toy cars with round headlight eyes, same wheel positions.
//  - Street props: models/kit_props_fn.glb (style_props_fn.py): palms with real fronds, puffy trees, bushes, hedges,
//    lamps, benches, bins, bollards, potted plants, cafe tables.
// How: kit sources (KIT.g / KIT.obj, the car type cache KC.T, lamp and swap caches) are switched, then every mesh in
// the scene whose geometry is one of the originals is pointed at its cartoon twin (and back). Instancing and LOD sets
// stay exactly as built; only geometry / material references change.
const FNK={url:{p:'models/kit_people_fn.glb',c:'models/kit_cars_fn.glb',r:'models/kit_props_fn.glb'},ok:false,loading:false,on:false,
 pk:{},g:{},obj:{},g0:null,obj0:null,geo:{},rules:null,byFrom:new Map(),byTo:new Map(),T0:null,Tf:null,lamp0:null,lampF:null,sw0:null,swF:null,
 leaf:null,scrub:null,empty:null,uPaint:{value:0}};
const FN_FAM={
 mama:{male:0,hair:'bun',hairCol:'#ecd28e',skin:'#f3cfab',top:'#1f2a44',sleeve:'long',bottom:'skirt',skirtLen:.95,bot:'#24365e',shoe:'#2a2a30',glasses:1,wrap:'#3d6fb6',cover:null},
 baba:{male:1,hair:'short',hairCol:'#1a1612',skin:'#efc59d',top:'#5cb06d',sleeve:'short',bottom:'trousers',bot:'#2f3440',shoe:'#3a2b22',beard:0,grey:0,cover:null},
 fadwa:{male:0,cover:'#b98aa8',hairCol:'#2a1c14',skin:'#d39d74',top:'#e2637a',sleeve:'long',bottom:'trousers',bot:'#3a2b3a',shoe:'#f4f4f4'},
 shan:{male:1,hair:'short',hairCol:'#17100b',skin:'#b07a52',top:'#e8a33c',sleeve:'long',bottom:'trousers',bot:'#3b4a66',shoe:'#f4f4f4',cover:null},
 nor:{male:1,hair:'short',hairCol:'#17100b',skin:'#a87450',top:'#3f8fd8',sleeve:'short',bottom:'trousers',bot:'#c8b89a',shoe:'#2a2a2a',beard:1,cover:null}};
// the brothers have no NPC entry in gamedata yet: their looks are ready for whoever places them (personV16({id:'shan',name:'Shan'}))
try{PPL_LOOKS.shan=PPL_LOOKS.shan||{male:1,hair:'short',top:'#e8a33c',sleeve:'long',bottom:'trousers'};PPL_LOOKS.nor=PPL_LOOKS.nor||{male:1,hair:'short',top:'#3f8fd8',sleeve:'short',bottom:'trousers',beard:1}}catch(e){}
function fnkHash(s){let h=2166136261;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return h>>>0}
// clothes colours: a bit brighter and more saturated, like painted toys (near-white and near-black stay)
function fnkBright(hex,k=1){const c=new THREE.Color(hex),h={};c.getHSL(h);if(h.l>.9||h.l<.09)return hex;
 h.s=Math.min(1,Math.max(h.s,.42*k)+.12);h.l=Math.min(.7,Math.max(.32,h.l*1.12+.04));return '#'+c.setHSL(h.h,h.s,h.l).getHexString()}
const FNK_SCARF=['#f2c14e','#e4572e','#3f8a5a','#4a90d9','#c94f7c','#f4f1ea','#7b61ff'];
function fnkLook(L,key){const o=Object.assign({},L);key=key||'';
 const id=key.startsWith('npc:')?key.slice(4):null;if(id&&FN_FAM[id])return Object.assign(o,FN_FAM[id]);
 let s=fnkHash(key+'|'+(L.top||'')+(L.skin||''));const r=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296};
 if(!o.robe){o.top=fnkBright(o.top||'#8899aa');o.bot=fnkBright(o.bot||'#333a45',.7);if(o.coat)o.coat=fnkBright(o.coat,.9)}
 if(o.cover&&!o.male&&!o.robe)o.cover=fnkBright(o.cover,.8);
 if(id)return o;
 const cold=/:(uk|scot|eu):/.test(key)||/^heist:/.test(key)||(!!o.coat&&!/:gulf:/.test(key));
 if(cold&&!o.robe&&r()<.55)o.scarf=FNK_SCARF[(r()*FNK_SCARF.length)|0];
 if(cold&&!o.cover&&r()<.3)o.hat=1;
 if(!o.robe&&r()<.45)o.shoe=['#f4f4f4','#ff6f61','#3ec1d3','#2a2a2a'][(r()*4)|0];
 return o}
// ---------- people kit ----------
function fnkPkLoad(gltf){gltf.scene.updateMatrixWorld(true);gltf.scene.traverse(o=>{if(!o.isMesh||!/^ppl_/.test(o.name))return;const g=o.geometry;
  if(o.isSkinnedMesh){g.userData.joints=o.skeleton.bones.map(b=>b.name);g.applyMatrix4(o.bindMatrix)}else g.applyMatrix4(o.matrixWorld);g.userData.keep=1;FNK.pk[o.name.slice(4)]=g})}
function fnkParts(L){const p=pkParts(L),s=L.male?'m':'f';p.push('sole_'+s);
 if(L.glasses)p.push('glasses');if(L.wrap)p.push('wrap');if(L.scarf)p.push('scarf');if(L.hat&&!L.cover)p.push('hair_cap');return p}
const FNK_R=[.5,.7,.7,.75,.5,.4,.45,.7,.45,.5,.35,.6,.8,.3,.75,.6];
function fnkBake(L,lod,bones){const parts=fnkParts(L),gs=[],C=new THREE.Color(),K=c=>new THREE.Color(c);
 const skin=K(L.skin),hair=K(L.hairCol);if(L.grey&&!L.beard)hair.lerp(K('#c8c8c8'),L.grey);const beard=K(L.hairCol);if(L.grey)beard.lerp(K('#bdbdbd'),L.grey);
 const lip=skin.clone().lerp(K('#ff6f7d'),.45),top=K(L.robe||L.top),coat=K(L.coat||'#24324f'),bot=K(L.bot),shoe=K(L.shoe),acc=K(L.bag||'#3a2a22'),cover=K(L.cover||'#ffffff');
 const scarf=K(L.scarf||'#f2c14e'),frame=K('#2a2230'),wrap=K(L.wrap||'#3d6fb6');
 const bi=bones?new Map(bones.map((b,i)=>[b.name,i])):null;
 for(const n of parts){const src=FNK.pk[n+'_'+lod]||FNK.pk[n+'_0'];if(!src)continue;const cnt=src.attributes.position.count,uv=src.attributes.uv,sc=src.attributes.color;
  const P=[skin,top,top,bot,L.tights?K(L.tights):skin,shoe,/shayla|ghutra/.test(n)?cover:/beard/.test(n)?beard:/cap/.test(n)?scarf:hair,coat,null,acc,lip,shoe,scarf,frame,wrap,cover];
  const g=new THREE.BufferGeometry();g.setIndex(src.index);g.setAttribute('position',src.attributes.position);g.setAttribute('normal',src.attributes.normal);
  const col=new Float32Array(cnt*3),pbr=new Float32Array(cnt*4);
  for(let i=0;i<cnt;i++){const s=uv?Math.round(uv.getX(i)*16):8,r=uv?uv.getY(i):0;let c=P[s];if(!c){if(sc)C.setRGB(sc.getX(i),sc.getY(i),sc.getZ(i));else C.setRGB(1,1,1);c=C}
   col[i*3]=c.r;col[i*3+1]=c.g;col[i*3+2]=c.b;pbr[i*4]=r>.01?r:(FNK_R[s]||.6)}
  g.setAttribute('color',new THREE.BufferAttribute(col,3));g.setAttribute('aPbr',new THREE.BufferAttribute(pbr,4));
  if(bi){const J=src.userData.joints||[],si=src.attributes.skinIndex,sw=src.attributes.skinWeight,a=new Uint16Array(cnt*4),w=new Float32Array(cnt*4);
   for(let i=0;i<cnt;i++){let t=0;for(let k=0;k<4;k++){const j=bi.get(J[si.getComponent(i,k)]);const x=sw.getComponent(i,k);if(j!=null&&x>0){a[i*4+k]=j;w[i*4+k]=x;t+=x}}
    if(t<=0){a[i*4]=bi.get('mixamorigHips')||0;w[i*4]=1;t=1}for(let k=0;k<4;k++)w[i*4+k]/=t}
   g.setAttribute('skinIndex',new THREE.BufferAttribute(a,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(w,4))}
  gs.push(g)}
 const m=mergeGeometries(gs,false);m.userData.keep=1;m.computeBoundingSphere();return m}
function fnkGeo(L,key,lod){const k=key+'|'+lod;return FNK.geo[k]||(FNK.geo[k]=fnkBake(fnkLook(L,key),lod,PPL.ref.bones))}
const fnkSkipKey=k=>/^npc:moomoo$/.test(k||'');
{const _pm=pplMake;pplMake=function(L,key){const fn=FN.on&&FNK.ok&&!fnkSkipKey(key)&&pplInit();let s0,s1;
  if(fn){try{s0=PPL.geo[key];s1=PPL.geo[key+'|1'];PPL.geo[key]=fnkGeo(L,key,0);PPL.geo[key+'|1']=fnkGeo(L,key,1)}catch(e){dbgNote('cartoon people',e);PPL.geo[key]=s0;PPL.geo[key+'|1']=s1}}
  let g;try{g=_pm(L,key)}finally{if(fn){if(s0)PPL.geo[key]=s0;else delete PPL.geo[key];if(s1)PPL.geo[key+'|1']=s1;else delete PPL.geo[key+'|1']}}
  if(g&&g.userData.ppl){const u=g.userData.ppl;u.fnL=L;u.fnKey=key;u.fnOn=!!fn}return g}}
function fnkPeople(on){if(!PPL.ref)return;for(const g of PPL.list){const u=g.userData.ppl;if(!u||!u.fnKey||!!u.fnOn===on||fnkSkipKey(u.fnKey))continue;const L=u.fnL,key=u.fnKey;
  try{if(on){u.mesh.geometry=fnkGeo(L,key,0);if(u.m1)u.m1.geometry=fnkGeo(L,key,1)}
   else{u.mesh.geometry=PPL.geo[key]||(PPL.geo[key]=pplBuild(L));if(u.m1)u.m1.geometry=PPL.geo[key+'|1']||(PPL.geo[key+'|1']=pkBake(L,1,PPL.ref.bones))}
   u.fnOn=on}catch(e){dbgNote('cartoon people',e)}}}
// ---------- cars and props ----------
function fnkKitLoad(gltf){gltf.scene.updateMatrixWorld(true);gltf.scene.traverse(o=>{if(!o.isMesh)return;const g=o.geometry;g.applyMatrix4(o.matrixWorld);
  if(o.material&&o.material.name==='KitPaint'){for(const k of['uv','uv1','color'])if(g.attributes[k])g.deleteAttribute(k);g.userData.keep=1;g.computeBoundingSphere()}else kitPrep(g);
  FNK.g[o.name]=g;FNK.obj[o.name]=o})}
function fnkMats(){if(FNK.leaf)return;const K=kcMats();
 FNK.leaf=kitMat(KIT.U,1.1);FNK.leaf.side=THREE.DoubleSide;FNK.leaf.name='KitLeaf';
 FNK.scrub=kitMat(KIT.U,1.1);FNK.scrub.side=THREE.DoubleSide;FNK.scrub.color.set(0xd8c48a);FNK.scrub.name='KitScrub';
 FNK.empty=new THREE.BufferGeometry();FNK.empty.setAttribute('position',new THREE.Float32BufferAttribute([],3));FNK.empty.userData.keep=1;
 // candy paint: the game's car colours (mostly white, grey, black) become a bright toy palette; taxis keep theirs
 const pm=K.pm,pc=pm.onBeforeCompile,pk=pm.customProgramCacheKey;
 pm.onBeforeCompile=(sh,r)=>{pc&&pc.call(pm,sh,r);sh.uniforms.uFnPaint=FNK.uPaint;
  sh.fragmentShader='uniform float uFnPaint;\n'+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
if(uFnPaint>.5){vec3 c=diffuseColor.rgb;bool taxi=distance(c,vec3(.807,.716,.527))<.03||distance(c,vec3(.578,.604,.63))<.03;
 if(!taxi){float h=fract(sin(dot(floor(c*61.)+.5,vec3(12.9898,78.233,37.719)))*43758.5453);int i=int(h*10.);
  vec3 P[10];P[0]=vec3(1.,.1,.12);P[1]=vec3(1.,.45,.0);P[2]=vec3(1.,.8,.05);P[3]=vec3(.12,.62,.22);P[4]=vec3(.05,.55,.68);
  P[5]=vec3(.06,.28,.85);P[6]=vec3(.42,.2,.95);P[7]=vec3(1.,.36,.55);P[8]=vec3(.92,.92,.9);P[9]=vec3(.85,.62,.42);diffuseColor.rgb=P[i];}}`)};
 pm.customProgramCacheKey=()=>(pk?pk.call(pm):'')+'fnpaint';pm.needsUpdate=true}
// rules: original {g, m?} <-> cartoon {g, m?}
function fnkRules(){if(FNK.rules)return FNK.rules;fnkMats();const R=[],add=(fg,fm,tg,tm)=>{if(fg&&tg)R.push({f:{g:fg,m:fm||null},t:{g:tg,m:tm||null}})},F=FNK.g;
 for(const n in F){if(FNK.g0[n]&&FNK.g0[n]!==F[n])add(FNK.g0[n],null,F[n],null)}
 for(const t in FNK.Tf){const a=FNK.T0[t],b=FNK.Tf[t];if(!a||!b)continue;for(let i=0;i<3;i++){add(a.paint[i],null,b.paint[i],null);add(a.full[i],null,b.full[i],null)}add(a.shadow,null,b.shadow,null)}
 const lods=(g)=>{const r=LODM.reg.get(g);return r?r.geos:[]};
 for(const [k,nm] of [['palm','palm'],['tree','tree']]){const S=MATS[k];if(!S)continue;
  for(const part of ['trunk','crown']){const m=S[part+'Mat'];add(S[part],m,F[nm+'_'+part+'_0'],FNK.leaf);lods(S[part]).forEach((g,i)=>add(g,m,F[nm+'_'+part+'_'+Math.min(2,i+1)],FNK.leaf))}}
 if(STV.shrubGeo){for(const [m,n,mt] of [[MATS.shrubF,'shrubf',FNK.leaf],[GRD.scrubMat,'shrub',FNK.scrub],[MATS.shrubG,'shrub',FNK.leaf],[null,'shrub',FNK.leaf]]){
   add(STV.shrubGeo,m,F[n+'_0'],mt);lods(STV.shrubGeo).forEach(g=>add(g,m,F[n+'_1'],mt))}}
 if(STV.hedgeGeo){add(STV.hedgeGeo,null,F.hedge_0,FNK.leaf);lods(STV.hedgeGeo).forEach(g=>add(g,null,F.hedge_1,FNK.leaf))}
 const sub=(root,pick)=>{if(!root)return;root.traverse(o=>{if(o.isMesh){const n=pick(o.name);if(n)add(o.geometry,null,n==='-'?FNK.empty:F[n],n==='-'?null:FNK.leaf)}})};
 sub(ASSET.plant,n=>/_pot$/.test(n)?'plant_0':'-');sub(ASSET.table,n=>/_table$/.test(n)?'table_0':'-');
 for(const r of R){(FNK.byFrom.get(r.f.g)||FNK.byFrom.set(r.f.g,[]).get(r.f.g)).push(r);(FNK.byTo.get(r.t.g)||FNK.byTo.set(r.t.g,[]).get(r.t.g)).push(r)}
 return FNK.rules=R}
function fnkPick(list,side,m){let any=null;for(const r of list){const s=r[side];if(s.m===m)return r;if(!s.m&&!any)any=r}return any}
function fnkSwap(root,on){if(!FNK.rules)return 0;let n=0;
 root.traverse(o=>{if(!(o.isMesh||o.isInstancedMesh)||o.isSkinnedMesh||!o.geometry)return;const u=o.userData;
  if(on){if(u.fn0)return;const L=FNK.byFrom.get(o.geometry);if(!L)return;const r=fnkPick(L,'f',o.material);if(!r)return;u.fn0={g:o.geometry,m:o.material};o.geometry=r.t.g;if(r.t.m)o.material=r.t.m;n++}
  else{if(u.fn0){o.geometry=u.fn0.g;o.material=u.fn0.m;delete u.fn0;n++;return}const L=FNK.byTo.get(o.geometry);if(!L)return;const r=fnkPick(L,'t',o.material);if(!r)return;
   o.geometry=r.f.g;if(r.f.m)o.material=r.f.m;else if(r.t.m)o.material=r.f.m||o.material;n++}});return n}
// switch the kit sources the game builds from (new places, new traffic, missions' cars)
function fnkSources(on){if(FNK.on===on)return;FNK.on=on;
 if(on){Object.assign(KIT.g,FNK.g);Object.assign(KIT.obj,FNK.obj)}else{for(const n in FNK.g){if(FNK.g0[n])KIT.g[n]=FNK.g0[n];else delete KIT.g[n];if(FNK.obj0[n])KIT.obj[n]=FNK.obj0[n];else delete KIT.obj[n]}}
 if(on){FNK.T0=KC.T;KC.T=FNK.Tf;FNK.lamp0=KIT.lamp;KIT.lamp=FNK.lampF;FNK.sw0=KIT.sw;KIT.sw=FNK.swF}
 else{FNK.Tf=KC.T;KC.T=FNK.T0;FNK.lampF=KIT.lamp;KIT.lamp=FNK.lamp0;FNK.swF=KIT.sw;KIT.sw=FNK.sw0}
 FNK.uPaint.value=on?1:0}
function fnkPrepare(){if(FNK.rules)return;try{lodInit()}catch(e){}
 FNK.byFrom.clear();FNK.byTo.clear();
 FNK.g0=Object.assign({},KIT.g);FNK.obj0=Object.assign({},KIT.obj);
 const types=['sedan','suv','hatch','coupe'];for(const t of types)try{kcT(t)}catch(e){}
 FNK.T0=KC.T;FNK.Tf={};KC.T=FNK.Tf;Object.assign(KIT.g,FNK.g);Object.assign(KIT.obj,FNK.obj);
 for(const t of types)try{kcT(t)}catch(e){dbgNote('cartoon cars',e)}
 KC.T=FNK.T0;Object.assign(KIT.g,FNK.g0);Object.assign(KIT.obj,FNK.obj0);for(const n in FNK.g)if(!FNK.g0[n]){delete KIT.g[n];delete KIT.obj[n]}
 FNK.lamp0=KIT.lamp;FNK.lampF={};FNK.sw0=KIT.sw;FNK.swF=null;
 // LODs for the cartoon props the game instances itself
 const F=FNK.g,reg=(a,b,d,o)=>{if(F[a])lodReg(F[a],b.map(n=>F[n]).filter(Boolean),d,o)};
 reg('palm_crown_0',['palm_crown_1','palm_crown_2'],[42,125,1e9],{cast1:1});reg('palm_trunk_0',['palm_trunk_1','palm_trunk_2'],[42,125,1e9],{cast1:1});
 reg('tree_crown_0',['tree_crown_1','tree_crown_2'],[40,115,1e9],{cast1:1});reg('tree_trunk_0',['tree_trunk_1','tree_trunk_2'],[40,115,1e9],{cast1:1});
 fnkRules()}
function fnkTaxiSigns(){try{const P=CARV.pool;if(!P)return;const rf=kcT('sedan').ud.roof;for(const g of P.cars)if(g.__cvSign)g.__cvSign.position.set(0,rf[0]+.055,rf[1]);P.dirty=true}catch(e){}}
function fnkApply(on){if(!FNK.ok)return;if(!MATS||!PPL||!window.HERG){if(on)setTimeout(()=>{if(FN.on&&!FNK.on)fnkApply(true)},500);return}
 try{fnkPrepare();fnkSources(on);fnkSwap(scene,on);fnkTaxiSigns();fnkPeople(on)}catch(e){dbgNote('cartoon kit',e)}}
function fnkLoad(){if(FNK.ok||FNK.loading)return;FNK.loading=true;const U=FNK.url,got={};
 const done=()=>{if(!(got.p&&got.c&&got.r))return;try{fnkPkLoad(got.p);fnkKitLoad(got.c);fnkKitLoad(got.r);FNK.ok=true;FNK.loading=false;if(FN.on)fnkApply(true)}catch(e){FNK.loading=false;dbgNote('cartoon kit',e)}};
 for(const k of ['p','c','r'])gl.load(AS['fn'+k]||U[k],g=>{got[k]=g;done()},undefined,e=>{FNK.loading=false;console.warn('cartoon kit',k,e);dbgNote('cartoon kit',e)})}
{const _fs=fnSet;fnSet=function(on,keep){const was=FN.on;_fs(on,keep);if(FN.on){fnkLoad();if(FNK.ok&&!FNK.on)fnkApply(true)}else if(FNK.on)fnkApply(false)}}
// a freshly built place: point its palms, trees, bushes, plants and tables (built from the shared originals) at the cartoon ones
{const _b=buildCity;buildCity=function(){const r=_b.apply(this,arguments);try{if(FN.on&&FNK.rules){fnkSources(true);fnkSwap(cityGroup,true)}}catch(e){dbgNote('cartoon kit',e)}return r}}
{const _b=buildHome;buildHome=function(){const r=_b.apply(this,arguments);try{if(FN.on&&FNK.rules){fnkSources(true);fnkSwap(cityGroup,true)}}catch(e){dbgNote('cartoon kit',e)}return r}}
// ---------- mission characters (Bean Gang, Full Fat, Abu Shawk, Sheikh Seagull, Mr Whiskers, gulls, bees...) ----------
// They are built in code from toon materials with ink shells. In the Cartoon look they get the same soft, slightly glossy
// shading as everything else and lose the ink (style B has none); their shapes and animation hooks are untouched.
const FNT={map:new Map(),t:0,list:new Set()};
function fnkSoft(m){let s=FNT.map.get(m);if(s)return s;
 s=new THREE.MeshStandardMaterial({color:m.color?m.color.clone():new THREE.Color(0xffffff),map:m.map||null,roughness:.42,metalness:0,envMapIntensity:.9,
  transparent:m.transparent,opacity:m.opacity,alphaTest:m.alphaTest,side:m.side,depthWrite:m.depthWrite,vertexColors:m.vertexColors,
  emissive:m.emissive?m.emissive.clone():new THREE.Color(0),emissiveIntensity:m.emissiveIntensity==null?1:m.emissiveIntensity});s.name=(m.name||'')+'_soft';FNT.map.set(m,s);return s}
function fnkToonRoots(){const r=[];try{if(typeof CB!=='undefined'){if(CB.boss&&CB.boss.g)r.push(CB.boss.g);for(const b of CB.beans||[])if(b&&b.g)r.push(b.g)}}catch(e){}return r}
function fnkToon(on){const seen=new Set();
 if(on){for(const root of fnkToonRoots())root.traverse(o=>{if(!o.isMesh||seen.has(o))return;seen.add(o);const u=o.userData;
   if(u.outline){if(o.visible){o.visible=false;u.fnInk=1;FNT.list.add(o)}return}
   const m=o.material;if(m&&!Array.isArray(m)&&m.isMeshToonMaterial&&!u.fnT0){u.fnT0=m;o.material=fnkSoft(m);FNT.list.add(o)}})}
 else{for(const o of FNT.list){const u=o.userData;if(u.fnInk){o.visible=true;delete u.fnInk}if(u.fnT0){o.material=u.fnT0;delete u.fnT0}}FNT.list.clear()}}
{const _lt=lookTick;lookTick=function(){_lt();try{if(FN.on){const t=performance.now();if(t-FNT.t>400){FNT.t=t;fnkToon(true)}}else if(FNT.list.size)fnkToon(false)}catch(e){}}}
// for other places' hide(): the geometry an object was built with, even while the cartoon twin is swapped in
function fnkOrigGeo(o){return o&&o.userData&&o.userData.fn0?o.userData.fn0.g:o&&o.geometry}
