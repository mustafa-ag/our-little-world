// ---------- v20 heroes: Juju, Moomoo and Tiger in the Cartoon look (Menu → Look = Cartoon) ----------
// Juju and Moomoo are the "pro" models (stylized-realistic, hand-painted atlas): models/juju_pro.glb (tools/3d/kit/
// style_jujupro.py: a MakeHuman base fitted to her skeleton, her outfit and long wavy hair clumps) and models/moomoo_pro.glb
// (style_moomoopro.py: his Avaturn avatar restyled, sculpted curls). Painted by tools/3d/kit/paint_heroes.py. One skinned
// mesh each, a 1024 px painted atlas (map) times COLOR_0 (the hair is painted per vertex; everything else is white there).
// (older cartoon versions: models/juju_fn.glb, moomoo_fn.glb, built by style_juju_fn.py / style_moomoo_fn.py; Tiger: models/tiger_fn.glb)
// (style_tiger_fn.py). Juju and Moomoo are one skinned mesh each, authored on the game's own skeletons (her mixamo rig,
// his Avaturn rig) in their bind poses, and bound here to the very bones the game animates: every clip, limb pose,
// cutscene, hand-hold, carry and drive keeps working. The original meshes are only hidden (and shown again with
// fnSet(false)). Tiger keeps anniv_kit's part names and pivots, so the anniversary code animates the new one; it is the
// one character with a thin ink outline in this look.
const FNH={url:{j:'models/juju_pro.glb',m:'models/moomoo_pro.glb',t:'models/tiger_fn.glb'},g:{},loading:{},wait:{},mat:null,tmat:null,ink:null,
 her:null,mm:null,on:false};
function fnhMat(){if(!FNH.mat){FNH.mat=pkMat();FNH.mat.name='HeroKit'}return FNH.mat}
// painted heroes: the atlas times the vertex colours, matte, with a soft warm rim light (fresnel) so they read against the world
function fnhProMat(map){FNH.pmat=FNH.pmat||new Map();if(FNH.pmat.has(map))return FNH.pmat.get(map);
 if(map){map.colorSpace=THREE.SRGBColorSpace;map.anisotropy=4;map.needsUpdate=true}
 const m=new THREE.MeshStandardMaterial({map,vertexColors:true,roughness:.66,metalness:0,envMapIntensity:.55});m.name='HeroPro';
 m.onBeforeCompile=sh=>{sh.uniforms.uRim={value:new THREE.Color(1.,.95,.9)};sh.uniforms.uRimK=FNH.rimK||(FNH.rimK={value:.4});
  // a matte top-light gradient (world up), so skin and cloth never read as flat colour
  sh.vertexShader='varying float vWNy;\n'+sh.vertexShader.replace('#include <defaultnormal_vertex>','#include <defaultnormal_vertex>\nvWNy=normalize(mat3(modelMatrix)*objectNormal).y;');
  sh.fragmentShader='varying float vWNy;\n'+sh.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.rgb*=mix(.8,1.08,smoothstep(-.7,.85,vWNy));');
  sh.fragmentShader='uniform vec3 uRim;uniform float uRimK;\n'+sh.fragmentShader.replace('#include <lights_fragment_end>',
  '#include <lights_fragment_end>\n{float fr=pow(1.-clamp(dot(normalize(normal),normalize(vViewPosition)),0.,1.),3.);reflectedLight.indirectDiffuse+=diffuseColor.rgb*.05;totalEmissiveRadiance+=uRim*fr*uRimK*diffuseColor.rgb*1.6;}')};
 FNH.pmat.set(map,m);return m}
function fnhPrepPro(g){const s=g.attributes.color,n=g.attributes.position.count;
 if(s&&(s.itemSize===4||s.normalized)){const c=new Float32Array(n*3);for(let i=0;i<n;i++){c[i*3]=s.getX(i);c[i*3+1]=s.getY(i);c[i*3+2]=s.getZ(i)}g.setAttribute('color',new THREE.BufferAttribute(c,3))}
 if(!s){const c=new Float32Array(n*3).fill(1);g.setAttribute('color',new THREE.BufferAttribute(c,3))}
 g.userData.keep=1;return g}
// the hero kit's colour data: COLOR_0 = colour, uv.y = roughness (uv.x is the colour slot, always "fixed" here)
function fnhPrep(g){const uv=g.attributes.uv,n=g.attributes.position.count,a=new Float32Array(n*4);
 for(let i=0;i<n;i++){a[i*4]=uv?Math.max(.08,uv.getY(i)):.55;a[i*4+1]=0;a[i*4+2]=0;a[i*4+3]=0}
 g.setAttribute('aPbr',new THREE.BufferAttribute(a,4));for(const k of['uv','uv1'])if(g.attributes[k])g.deleteAttribute(k);
 const s=g.attributes.color;if(s&&(s.itemSize===4||s.normalized)){const c=new Float32Array(n*3);for(let i=0;i<n;i++){c[i*3]=s.getX(i);c[i*3+1]=s.getY(i);c[i*3+2]=s.getZ(i)}g.setAttribute('color',new THREE.BufferAttribute(c,3))}
 g.userData.keep=1;return g}
function fnhLoad(k,cb){if(FNH.g[k]){cb&&cb(FNH.g[k]);return}(FNH.wait[k]=FNH.wait[k]||[]).push(cb);if(FNH.loading[k])return;FNH.loading[k]=1;
 gl.load(AS['fnh'+k]||FNH.url[k],g=>{FNH.g[k]=g;FNH.loading[k]=0;for(const f of FNH.wait[k].splice(0))try{f&&f(g)}catch(e){dbgNote('cartoon hero',e)}},undefined,e=>{FNH.loading[k]=0;dbgNote('cartoon hero',e)})}
// bind a cartoon body to the skeleton of an existing character (root = her, or Moomoo's inner scene)
function fnhBind(root,gltf){let host=null;root.traverse(o=>{if(o.isSkinnedMesh&&!o.userData.fnHero&&!host)host=o});if(!host)return null;
 let src=null;gltf.scene.updateMatrixWorld(true);gltf.scene.traverse(o=>{if(o.isSkinnedMesh&&!src)src=o});if(!src)return null;
 const pro=!!(src.material&&src.material.map);if(pro)return fnhBindPro(root,host,src);
 const geo=fnhPrep(src.geometry.clone());
 // the kit's mesh space is the host's (both exported from the same rig in its bind pose): no transform
 const names=host.skeleton.bones.map(b=>b.name),map=src.skeleton.bones.map(b=>names.indexOf(b.name)),si=geo.attributes.skinIndex,sw=geo.attributes.skinWeight;
 const hips=Math.max(0,names.findIndex(n=>/Hips$/.test(n)));
 for(let i=0;i<si.count;i++){let t=0;const w=[0,0,0,0],j=[0,0,0,0];for(let k=0;k<4;k++){const m=map[si.getComponent(i,k)],x=sw.getComponent(i,k);if(m>=0&&x>0){j[k]=m;w[k]=x;t+=x}}
  if(t<=0){j[0]=hips;w[0]=1;t=1}for(let k=0;k<4;k++){si.setComponent(i,k,j[k]);sw.setComponent(i,k,w[k]/t)}}
 si.needsUpdate=sw.needsUpdate=true;geo.computeBoundingSphere();
 const m=new THREE.SkinnedMesh(geo,pro?fnhProMat(src.material.map):fnhMat());m.name='cartoon_hero';m.userData.fnHero=true;m.userData.keepGeo=true;m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;
 host.parent.add(m);m.position.copy(host.position);m.quaternion.copy(host.quaternion);m.scale.copy(host.scale);m.updateMatrixWorld(true);
 m.skeleton=host.skeleton;m.bindMode=host.bindMode;m.bindMatrix.copy(host.bindMatrix);m.bindMatrixInverse.copy(host.bindMatrixInverse);m.visible=false;
 const orig=[];root.traverse(o=>{if(o.isMesh&&!o.userData.fnHero&&o!==m&&!o.userData.outline&&!o.userData.ink)orig.push(o)});
 return {m,orig,root}}
// the pro heroes keep their OWN skeleton (heroic proportions: longer legs) and copy the game skeleton's joint rotations every
// frame (and the hips' motion, scaled to the longer legs). Same bone names and rest orientations as the game rigs.
function fnhBindPro(root,host,src){const srig=src.parent,hrig=host.parent;if(!srig||!hrig||!hrig.parent)return null;
 src.geometry=fnhPrepPro(src.geometry);src.material=fnhProMat(src.material.map);src.name='cartoon_hero';src.userData.fnHero=true;src.userData.keepGeo=true;
 src.castShadow=true;src.receiveShadow=true;src.frustumCulled=false;src.visible=false;
 hrig.parent.add(srig);srig.position.copy(hrig.position);srig.quaternion.copy(hrig.quaternion);srig.scale.copy(hrig.scale);
 const hb={};for(const b of host.skeleton.bones)hb[b.name]=b;const pairs=[];let hips=null;
 for(const b of src.skeleton.bones){const h=hb[b.name];if(!h)continue;pairs.push([b,h]);if(/Hips$/.test(b.name))hips=[b,h]}
 const ry=(m,b)=>{const i=m.skeleton.bones.indexOf(b);return new THREE.Vector3().setFromMatrixPosition(m.skeleton.boneInverses[i].clone().invert()).y};
 const k=hips?ry(src,hips[0])/Math.max(.1,ry(host,hips[1])):1;
 const pb={};for(const b of src.skeleton.bones)pb[b.name.replace(/^mixamorig:?/,'')]=b;
 const sync=(force)=>{if(!src.visible&&!force)return;for(const [b,h] of pairs)b.quaternion.copy(h.quaternion);if(hips)hips[0].position.copy(hips[1].position).multiplyScalar(k);srig.position.copy(hrig.position);srig.quaternion.copy(hrig.quaternion);srig.updateMatrixWorld(true)};
 const orig=[];root.traverse(o=>{if(o.isMesh&&!o.userData.fnHero&&!o.userData.outline&&!o.userData.ink)orig.push(o)});
 return {m:src,orig,root,sync,k,pb,hostHips:hips&&hips[1]}}
// props held in a hand (cups, tools) sit in the PRO hands while the look is on (their shoulders are higher)
{const _hp=handPos;handPos=function(B,S,out){const H=FN.on?(B===HB?FNH.her:(typeof MM!=='undefined'&&B===MM.bones?FNH.mm:null)):null;
  if(H&&H.pb&&H.m.visible){try{H.sync(true);const hd=H.pb[S+'Hand'],m=H.pb[S+'HandMiddle1'];if(hd){hd.getWorldPosition(out);if(m){const v=m.getWorldPosition(new THREE.Vector3());out.lerp(v,.7)}return out}}catch(e){}}
  return _hp(B,S,out)}}
// her embraces: with the taller heroic builds, arms raised round his neck would pass through his head: open them a little
{const _pa=poseApply;poseApply=function(B,face,pose,w){if(FN.on&&B===HB&&pose&&(pose.LA||pose.RA)){const q={};let ch=0;
  for(const k in pose){const v=pose[k];if(v&&(k==='LA'||k==='RA'||k==='LF'||k==='RF')&&v[1]>.15){const sg=k[0]==='L'?1:-1;q[k]=[v[0]+sg*(k[1]==='A'?.32:.22),v[1],v[2]+.08,v[3]];ch=1}else q[k]=v}
  if(ch)pose=q}return _pa(B,face,pose,w)}}
{const _r=renderer.render.bind(renderer);renderer.render=function(s,c){try{if(FNH.her&&FNH.her.sync)FNH.her.sync();if(FNH.mm&&FNH.mm.sync)FNH.mm.sync()}catch(e){if(!FNH.serr){FNH.serr=1;dbgNote('hero sync',e)}}return _r(s,c)}}
function fnhShow(H,on){if(!H)return;H.m.visible=on;for(const o of H.orig){if(on){if(o.userData.fnVis==null)o.userData.fnVis=o.visible;o.visible=false}else if(o.userData.fnVis!=null){o.visible=o.userData.fnVis;delete o.userData.fnVis}}}
// kept in step every half second from lookTick: loads, binds (her and Moomoo can arrive later), shows / hides
function fnhEnsure(){const on=!!FN.on;
 if(on){fnhLoad('j');fnhLoad('m');fnhLoad('t');
  if(!FNH.her&&FNH.g.j&&her)FNH.her=fnhBind(her,FNH.g.j);
  if(!FNH.mm&&FNH.g.m&&MM.ready&&MM.inner)FNH.mm=fnhBind(MM.inner,FNH.g.m)}
 if(FNH.her&&FNH.her.m.visible!==on)fnhShow(FNH.her,on);
 if(FNH.mm&&FNH.mm.m.visible!==on)fnhShow(FNH.mm,on);
 if(FNH.rimK)FNH.rimK.value=(typeof night!=='undefined'&&night)?.14:.4;
 FNH.on=on;fnhTigerSwap()}
{const _lt=lookTick;lookTick=function(){_lt();const t=performance.now();if(t-(FNH.t||0)>500||FNH.on!==!!FN.on){FNH.t=t;try{fnhEnsure()}catch(e){if(!FNH.err){FNH.err=1;dbgNote('cartoon heroes',e)}}}}}
// ---- Tiger ----
// a ShaderMaterial (no .color) so a2TigerMake's per-material tint leaves the ink alone
function fnhInk(){return FNH.ink||(FNH.ink=new THREE.ShaderMaterial({side:THREE.BackSide,uniforms:{uC:{value:new THREE.Color(0x3a3440)}},
 vertexShader:'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform vec3 uC;void main(){gl_FragColor=vec4(uC,1.);}'}))}
function fnhInflate(g,th){const q=g.clone(),p=q.attributes.position,n=q.attributes.normal;for(let i=0;i<p.count;i++)p.setXYZ(i,p.getX(i)+n.getX(i)*th,p.getY(i)+n.getY(i)*th,p.getZ(i)+n.getZ(i)*th);q.deleteAttribute('color');q.userData.keep=1;return q}
function fnhTigerKit(){const g=FNH.g.t;if(!g)return null;if(FNH.tk)return FNH.tk;const root=g.scene.getObjectByName('tiger')||g.scene;
 FNH.tmat=FNH.tmat||(()=>{const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.78,metalness:0,envMapIntensity:.7});m.name='TigerFur';return m})();
 const ms=[];root.traverse(o=>{if(o.isMesh&&!o.userData.ink)ms.push(o)});ms.forEach(o=>{const gg=o.geometry,s=gg.attributes.color;if(s&&(s.itemSize===4||s.normalized)){const n=s.count,c=new Float32Array(n*3);for(let i=0;i<n;i++){c[i*3]=s.getX(i);c[i*3+1]=s.getY(i);c[i*3+2]=s.getZ(i)}gg.setAttribute('color',new THREE.BufferAttribute(c,3))}
  o.material=FNH.tmat;o.castShadow=true;o.receiveShadow=true;const ink=new THREE.Mesh(fnhInflate(gg,.0048),fnhInk());ink.userData.outline=1;ink.userData.ink=1;ink.castShadow=false;o.add(ink)});
 return FNH.tk=root}
{const _c=a2Clone;a2Clone=function(name){if(name==='tiger'&&FN.on){const k=fnhTigerKit();if(k){const o=k.clone(true);o.position.set(0,0,0);o.traverse(c=>{c.userData.keepGeo=true});
   return o}}return _c(name)}}
function fnhTigerSwap(){try{if(typeof A2==='undefined'||!A2.tiger)return;const was=A2.tiger,cartoon=!!was.userData.fnCartoon;if(cartoon===!!(FN.on&&FNH.g.t))return;
  scene.remove(was);A2.tiger=null;const g=a2TigerMake();if(!g){A2.tiger=was;scene.add(was);return}g.userData.fnCartoon=!!(FN.on&&FNH.g.t);
  g.visible=was.visible;g.position.copy(was.position);g.rotation.copy(was.rotation)}catch(e){dbgNote('cartoon tiger',e)}}
{const _tm=a2TigerMake;a2TigerMake=function(){const fresh=!A2.tiger;const g=_tm();if(g&&fresh)g.userData.fnCartoon=!!(FN.on&&FNH.g.t);return g}}
