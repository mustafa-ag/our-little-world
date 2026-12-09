// ---------- model kit core: one shared material whose roughness / metalness / glow come from vertex data ----------
const KIT={g:{},obj:{},U:{uEm:{value:new THREE.Vector4(.5,.1,.3,1)},uPlate:{value:new THREE.Color(1,1,1)}},UP:{uEm:{value:new THREE.Vector4(.12,.08,.3,1)},uPlate:{value:new THREE.Color(1,1,1)}}};
function kitMat(U,env){const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:1,metalness:1,envMapIntensity:env||1.25});U=U||KIT.U;
 m.onBeforeCompile=sh=>{sh.uniforms.uEm=U.uEm;sh.uniforms.uPlate=U.uPlate;
  sh.vertexShader='attribute vec4 aPbr;varying vec4 vPbr;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvPbr=aPbr;');
  sh.fragmentShader='varying vec4 vPbr;uniform vec4 uEm;uniform vec3 uPlate;\n'+sh.fragmentShader
   .replace('#include <color_fragment>','#include <color_fragment>\nif(vPbr.w>3.5)diffuseColor.rgb*=uPlate;')
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(vPbr.x,.04,1.);')
   .replace('#include <metalnessmap_fragment>','float metalnessFactor=clamp(vPbr.y,0.,1.);')
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n{float k=vPbr.w;float e=k<.5?uEm.x:k<1.5?uEm.y:k<2.5?uEm.z:0.;totalEmissiveRadiance+=diffuseColor.rgb*vPbr.z*e;}')};
 m.customProgramCacheKey=()=>'kitmat';m.name='KitMat';return m}
function kitPrep(g){const uv=g.attributes.uv,u1=g.attributes.uv1,n=g.attributes.position.count,a=new Float32Array(n*4);
 for(let i=0;i<n;i++){a[i*4]=uv?uv.getX(i):.6;a[i*4+1]=uv?uv.getY(i):0;a[i*4+2]=u1?u1.getX(i):0;a[i*4+3]=u1?Math.round(u1.getY(i)):0}
 g.setAttribute('aPbr',new THREE.BufferAttribute(a,4));if(uv)g.deleteAttribute('uv');if(u1)g.deleteAttribute('uv1');
 if(!g.attributes.color){const c=new Float32Array(n*3).fill(1);g.setAttribute('color',new THREE.BufferAttribute(c,3))}
 else if(g.attributes.color.itemSize===4||g.attributes.color.normalized){const s=g.attributes.color,c=new Float32Array(n*3);for(let i=0;i<n;i++){c[i*3]=s.getX(i);c[i*3+1]=s.getY(i);c[i*3+2]=s.getZ(i)}g.setAttribute('color',new THREE.BufferAttribute(c,3))}
 g.userData.keep=1;g.computeBoundingSphere();return g}
function kitLoad(gltf){gltf.scene.updateMatrixWorld(true);gltf.scene.traverse(o=>{if(!o.isMesh)return;const g=o.geometry;g.applyMatrix4(o.matrixWorld);
  if(o.material&&o.material.name==='KitPaint'){for(const k of['uv','uv1','color'])if(g.attributes[k])g.deleteAttribute(k);g.userData.keep=1;g.computeBoundingSphere()}else kitPrep(g);
  KIT.g[o.name]=g;KIT.obj[o.name]=o})}
function kitXf(g,m){const q=g.clone();q.applyMatrix4(m);q.userData.keep=1;return q}
function kitMerge(list){const g=mergeGeometries(list,false);g.userData.keep=1;g.computeBoundingSphere();return g}
// ---------- people kit: modular parts (head, hands, tops, trousers, skirts, robes, coats, shoes, hair) baked into one mesh per look ----------
const PK={g:{},R:[.62,.86,.86,.88,.62,.5,.6,.82,.5,.6,.42,.9]};
function pkLoad(gltf){gltf.scene.updateMatrixWorld(true);gltf.scene.traverse(o=>{if(!o.isMesh||!/^ppl_/.test(o.name))return;const g=o.geometry;
  if(o.isSkinnedMesh){g.userData.joints=o.skeleton.bones.map(b=>b.name);g.applyMatrix4(o.bindMatrix)}else g.applyMatrix4(o.matrixWorld);
  g.userData.keep=1;PK.g[o.name.slice(4)]=g})}
function pkParts(L){const s=L.male?'m':'f',p=[];
 if(L.robe)p.push('robe_'+s);
 else{if(L.coat)p.push('coat_'+s);else if(L.blazer)p.push(s==='f'?'blazer_f':'coat_m');else{p.push((L.sleeve==='short'?'topshort_':'toplong_')+s);if(L.sleeve==='short')p.push('arms_'+s)}
  if(L.bottom==='skirt'&&!L.male){if((L.skirtLen||.9)>.75)p.push('skirtlong');else p.push('skirtknee','legs_f')}else p.push('trousers_'+s)}
 p.push('head_'+s,'face_'+s,'hands_'+s,'shoes_'+s);
 if(L.cover){p.push(L.male?'hair_ghutra':'hair_shayla');if(L.agal)p.push('agal')}else p.push('hair_'+(L.male?'short':(['long','bun','pony'].includes(L.hair)?L.hair:'long')));
 if(L.beard)p.push('hair_beard');if(L.bag)p.push('bag');return p}
function pkBake(L,lod,bones){const parts=pkParts(L),gs=[],C=new THREE.Color(),K=c=>new THREE.Color(c);
 const skin=K(L.skin),hair=K(L.hairCol);if(L.grey&&!L.beard)hair.lerp(K('#c8c8c8'),L.grey);const beard=K(L.hairCol);if(L.grey)beard.lerp(K('#bdbdbd'),L.grey);
 const lip=skin.clone().lerp(K(L.male?'#8a4a40':'#c2475a'),L.male?.35:.5),top=K(L.robe||L.top),coat=K(L.coat||'#24324f'),bot=K(L.bot),shoe=K(L.shoe),acc=K(L.bag||'#3a2a22'),cover=K(L.cover||'#ffffff');
 const bi=bones?new Map(bones.map((b,i)=>[b.name,i])):null;
 for(const n of parts){const src=PK.g[n+'_'+lod]||PK.g[n+'_0'];if(!src)continue;const cnt=src.attributes.position.count,uv=src.attributes.uv,sc=src.attributes.color;
  const P=[skin,top,top,bot,L.tights?K(L.tights):skin,shoe,/shayla|ghutra/.test(n)?cover:/beard/.test(n)?beard:hair,coat,null,acc,lip,shoe];
  const g=new THREE.BufferGeometry();g.setIndex(src.index);g.setAttribute('position',src.attributes.position);g.setAttribute('normal',src.attributes.normal);
  const col=new Float32Array(cnt*3),pbr=new Float32Array(cnt*4);
  for(let i=0;i<cnt;i++){const s=uv?Math.round(uv.getX(i)*16):8,r=uv?uv.getY(i):0;let c=P[s];if(!c){if(sc)C.setRGB(sc.getX(i),sc.getY(i),sc.getZ(i));else C.setRGB(1,1,1);c=C}
   col[i*3]=c.r;col[i*3+1]=c.g;col[i*3+2]=c.b;pbr[i*4]=r>.01?r:(PK.R[s]||.7)}
  g.setAttribute('color',new THREE.BufferAttribute(col,3));g.setAttribute('aPbr',new THREE.BufferAttribute(pbr,4));
  if(bi){const J=src.userData.joints||[],si=src.attributes.skinIndex,sw=src.attributes.skinWeight,a=new Uint16Array(cnt*4),w=new Float32Array(cnt*4);
   for(let i=0;i<cnt;i++){let t=0;for(let k=0;k<4;k++){const j=bi.get(J[si.getComponent(i,k)]);const x=sw.getComponent(i,k);if(j!=null&&x>0){a[i*4+k]=j;w[i*4+k]=x;t+=x}}
    if(t<=0){a[i*4]=bi.get('mixamorigHips')||0;w[i*4]=1;t=1}for(let k=0;k<4;k++)w[i*4+k]/=t}
   g.setAttribute('skinIndex',new THREE.BufferAttribute(a,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(w,4))}
  gs.push(g)}
 const m=mergeGeometries(gs,false);m.userData.keep=1;m.computeBoundingSphere();return m}
function pkMat(){const m=kitMat(null,.6);const ob=m.onBeforeCompile;m.onBeforeCompile=sh=>{ob(sh);sh.fragmentShader=sh.fragmentShader.replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.indirectDiffuse+=diffuseColor.rgb*.06;')};
 m.customProgramCacheKey=()=>'kitppl';m.name='KitPeople';return m}
