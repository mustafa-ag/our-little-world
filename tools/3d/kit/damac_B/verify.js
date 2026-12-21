const ev=window.__ev;const sl=s=>new Promise(r=>setTimeout(r,s*1000));const out={};
out.n=await ev(`blds.length`);
out.spots=await ev(`(()=>{const o={};const L=flwLayout()||FL.L;const nv=p=>+navOk(p[0],p[1]);o.gate=nv(FL.L.gate);o.beds=FL.L.beds.map(nv);o.sprs=FL.L.sprs.map(nv);o.arena=nv(FL.L.arena);const M=DMC.mama;o.mama=nv(DMC.mamaSpot);o.idea=nv([DMC.mamaSpot[0]+3,DMC.mamaSpot[1]+2]);o.spawn=nv(CITY.spawn);
 o.path=[];for(let z=15;z>=7.5;z-=.5)o.path.push(nv(toWorld(M,0,z)));FL.L=null;return o})()`);
// house spots in the model against the game's own instance lists
out.match=await ev(`(()=>{const r={};const all=[];for(const k of['th_a','th_b','th_c'])for(const m of nbPlaces(DAM_SET.scene.getObjectByName(k)))all.push([k,m.elements[12],m.elements[14],Math.atan2(m.elements[8],m.elements[0])]);
 r.game=all.length;let far=0,rot=0;const mine=[];for(const K of DMB.K)if(/^house/.test(K.k))for(const s of K.S)mine.push(s);r.mine=mine.length;
 for(const a of all){let b=1e9,h=null;for(const s of mine){const d=Math.hypot(s[0]-a[1],s[1]-a[2]);if(d<b){b=d;h=s}}far=Math.max(far,b);const e=Math.abs(Math.sin((h[2]-a[3])/2));rot=Math.max(rot,e)}r.maxOff=+far.toFixed(4);r.maxRot=+rot.toFixed(4);return r})()`);
const vis=()=>ev(`(()=>{let n=0,h=0;for(const c of cityGroup.children){if(c.visible)n++;else h++}return [n,h,renderer.info.memory.geometries,renderer.info.memory.textures,!!FNP.root,DMB.root?1:0,blds.length,SKYPRE[skyRegion()].el]})()`);
out.a=await vis();await ev(`fnSet(false)`);await sl(3);out.bright=await vis();out.shot=0;await ev(`fnSet(true)`);await sl(4);out.b=await vis();await ev(`fnSet(false)`);await sl(2);await ev(`fnSet(true)`);await sl(4);out.c=await vis();
return out;
