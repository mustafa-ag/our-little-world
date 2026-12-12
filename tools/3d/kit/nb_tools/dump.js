(()=>{
// tagger: every cityGroup child gets userData.nbT = which build step added it
if(!window.__nbTag){window.__nbTag=1;
 const FNS=['roofPrep','placesPreV16','oldPost','roofDetail','placeSO2','placeDT','placeDamac','placeYas','placeAD','placeLondon','placeEdi','placeAmman','placeDean','placeHW','placeFra','placeOadby','ukRoofs','deanPost','hwPost','placesV16','parkedCarsV16','streetV15','groundV16'];
 const st={last:'start'};const mark=t=>{for(const c of cityGroup.children)if(c.userData.nbT==null)c.userData.nbT=t};
 for(const f of FNS){let fn;try{fn=eval(f)}catch(e){continue}if(typeof fn!=='function')continue;
  const w=function(){mark('after_'+st.last);const r=fn.apply(this,arguments);mark(f);st.last=f;return r};eval(f+'=w')}
 const _b=buildCity;buildCity=function(){st.last='start';return _b.apply(this,arguments)};
}
window.__nbDump=function(){
 const R=v=>Math.round(v*100)/100,RR=r=>r.map(q=>[R(q[0]),R(q[1])]),P=p=>p.map(RR);
 const keys=new Map();const reg=(g,k)=>{if(g&&g.isBufferGeometry&&!keys.has(g))keys.set(g,k)};
 try{reg(MATS.palm.trunk,'palmT');reg(MATS.palm.crown,'palmC');reg(MATS.tree.trunk,'treeT');reg(MATS.tree.crown,'treeC')}catch(e){}
 for(const k in STV)reg(STV[k],'STV.'+k);for(const k in GRD)reg(GRD[k],'GRD.'+k);
 const regSet=(S,pre)=>{if(!S)return;const sc=S.scene||S;sc.children.forEach(r=>r.traverse(o=>{if(o.isMesh)reg(o.geometry,pre+r.name)}))};
 for(const k in ASSET){const a=ASSET[k];if(a&&a.traverse)a.traverse(o=>{if(o.isMesh)reg(o.geometry,'ASSET.'+k)})}
 try{regSet(ASSET_SET,'SET.')}catch(e){}try{regSet(DAM_SET,'DAM.')}catch(e){}try{regSet(BABA_SET,'BABA.')}catch(e){}
 const kids=cityGroup.children.map((c,i)=>{const o={i,t:c.userData.nbT||'tail',ty:c.type,n:c.name||''};
  const ms=new Set();c.traverse(q=>{if(q.isMesh)(Array.isArray(q.material)?q.material:[q.material]).forEach(m=>ms.add(m.name||('#'+(m.color?m.color.getHexString():''))))});o.m=[...ms].slice(0,6);
  if(c.geometry){o.g=keys.get(c.geometry)||'';o.v=c.geometry.attributes.position.count}
  if(!c.isInstancedMesh&&!c.isMesh){o.p=[R(c.position.x),R(c.position.y),R(c.position.z),R(c.rotation.y)]}
  if(c.isInstancedMesh){o.c=c.count;if(c.count<=3000&&!/GRD|blob/.test(o.g||'')){const M=new THREE.Matrix4(),p=new THREE.Vector3(),q=new THREE.Quaternion(),s=new THREE.Vector3(),e=new THREE.Euler();o.L=[];
   for(let k=0;k<c.count;k++){c.getMatrixAt(k,M);M.decompose(p,q,s);e.setFromQuaternion(q,'YXZ');o.L.push([R(p.x),R(p.y),R(p.z),R(e.y),R(s.x),R(s.y),R(s.z)])}}}
  return o});
 const C=CITY;const city={spawn:C.spawn,half:C.half,buildings:C.buildings.map(b=>({h:b.h,y0:b.y0||0,v:b.v,n:b.n||'',p:P(b.p)})),roads:C.roads.map(P),grass:(C.grass||[]).map(P),sand:(C.sand||[]).map(P),pools:(C.pools||[]).map(P),water:(C.water||[]).map(P),land:C.land.map(P),greens:(C.greens||[]).map(P),roadLines:C.roadLines.map(r=>({w:r.w,p:RR(r.p)})),footLines:(C.footLines||[]).map(RR),golfHoles:C.golfHoles||[]};
 const plain=o=>{if(!o)return null;const r={};for(const k in o){const v=o[k];if(typeof v==='number')r[k]=R(v);else if(Array.isArray(v)&&v.length<400&&v.every(x=>typeof x==='number'))r[k]=v.map(R);else if(v&&typeof v==='object'&&!v.isObject3D&&!v.isMaterial&&!v.isTexture&&('x' in v)&&('z' in v)){const q={};for(const kk in v)if(typeof v[kk]==='number')q[kk]=R(v[kk]);r[k]=q}else if(Array.isArray(v)&&v.length<400&&v.every(x=>x&&typeof x==='object'&&'x' in x)){r[k]=v.map(x=>{const q={};for(const kk in x)if(typeof x[kk]==='number')q[kk]=R(x[kk]);return q})}}return r};
 const crafted={CR:plain(CR),cafe:CR&&plain(CR.cafe),DMC:plain(DMC),YSC:plain(YSC)};
 if(DMC&&DMC.rad){crafted.lagR=[];for(let i=0;i<72;i++)crafted.lagR.push(R(DMC.rad(i/72*Math.PI*2)))}
 const solids=blds.map(b=>[R(b.h),RR(b.r)]);
 return JSON.stringify({loc:LOC,night,city,crafted,solids,kids,pad:'x'.repeat(130000)})};
return 'ok'})()
