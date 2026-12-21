const ev=window.__ev;
return ev(`(async()=>{const I=renderer.info,r={dirs:[]};const p0=camera.position.clone(),q0=camera.quaternion.clone();const M=DMC.mama;
 const meas=()=>{I.autoReset=false;const s=renderer.shadowMap.autoUpdate;renderer.shadowMap.autoUpdate=false;composer.render();I.reset();composer.render();const o=[I.render.triangles,I.render.calls];renderer.shadowMap.autoUpdate=s;I.autoReset=true;return o};
 r.start=meas();FNP.root.visible=false;const w=meas();FNP.root.visible=true;r.place=[r.start[0]-w[0],r.start[1]-w[1]];
 const sp=CITY.spawn;for(let k=0;k<8;k++){const a=k*Math.PI/4;camera.position.set(sp[0],2.7,sp[1]);camera.lookAt(sp[0]+Math.sin(a)*10,2.2,sp[1]+Math.cos(a)*10);camera.updateMatrixWorld();r.dirs.push(meas())}
 camera.position.copy(p0);camera.quaternion.copy(q0);r.ph=typeof PH!=='undefined'?[PH.on,PH.err]:0;
 const t={};scene.traverse(o=>{if(!o.isMesh)return;let v=o;while(v){if(!v.visible)return;v=v.parent}const n=(o.geometry.index?Math.min(o.geometry.index.count,o.geometry.drawRange.count):o.geometry.attributes.position.count)/3*(o.isInstancedMesh?o.count:1);let q=o;while(q.parent&&q.parent!==cityGroup&&q.parent!==scene)q=q.parent;const k=(q===FNP.root?(o.name||'').replace(/_\\d+$/,''):(q.userData.nbT||'?')+(q.name||'')+'|'+(o.material.name||''));t[k]=(t[k]||0)+Math.round(n)});r.t=Object.entries(t).sort((a,b)=>b[1]-a[1]).slice(0,22);return r})()`)
