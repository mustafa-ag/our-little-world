// plays the Damac interactions through the game's own functions; same file for the old build (--root repo/public) and the new one
const ev=window.__ev,sl=s=>new Promise(r=>setTimeout(r,s*1000)),R={pics:{},log:[]};
const pic=async n=>{R.pics[n]=await ev(`(composer.render(),renderer.domElement.toDataURL('image/jpeg',.85))`)};
const er=()=>(document.getElementById('dbg')||{}).textContent||'';
R.isNew=await ev(`typeof DMB!=='undefined'`);
// ---- pirate idea
R.pirate=await ev(`(()=>{const p=people.find(p=>p.userData.npc.id==='mama').position,s=spotFor(INTERACT.pirate_idea);const raw=[p.x+3,p.z+2];let q=GD.quests.find(q=>q.steps.some(s=>s.type==='interact'&&s.target==='pirate_idea'));const real=!!q;if(!q){q={id:'q_dmtest',title:'test',giver:'mama',steps:[{type:'interact',target:'pirate_idea',hint:'test'}],complete:'ok',rewardHearts:0};GD.quests.push(q)}
 const o={mama:[p.x,p.z],raw,rawNav:navOk(raw[0],raw[1]),spot:s,spotNav:navOk(s[0],s[1]),quest:real?q.id:'none in the data: test quest'};if(!q)return o;S.active=q.id;S.step=q.steps.findIndex(s=>s.type==='interact'&&s.target==='pirate_idea');S.count=0;o.step=S.step;spawnQuestThings();o.markers=markers.map(m=>[m.position.x,m.position.z,m.userData.target]);her.position.x=s[0]+.6;her.position.z=s[1];o.before=[S.active,S.step];return o})()`);
await sl(1.2);await pic('pirate');
R.pirate.toast0=(document.getElementById('toast')||{}).textContent;await ev(`action()`);await sl(1);R.pirate.after=await ev(`[S.active,S.step,S.done.slice(-2),dlg?dlg.name:null,(document.getElementById('toast')||{}).textContent]`);
for(let i=0;i<6;i++){await ev(`dlg&&dlgNext()`);await sl(.2)}
R.e1=er();
// ---- flowers for Mama, all phases
await ev(`(()=>{const q=GD.quests.find(q=>q.steps.some(s=>s.target==='mama_flowers'));mqStartNow(q.id,'dubai_damac','flowers_stage')})()`);
let last='';for(let i=0;i<150;i++){await sl(.45);const st=await ev(`[MS.on,MS.phase,SC.on,!!dlg,S.got.flowers_stage,+her.position.x.toFixed(1),+her.position.z.toFixed(1),S.active]`);const k=st[1]+'|'+st[4]+'|'+(st[2]?'scene':st[3]?'talk':'play');
 if(k!==last){last=k;R.log.push(k+' @'+st[5]+','+st[6]);if(st[2]){await sl(1.6);await pic('flw_'+R.log.length)}else if(!st[3]&&['bees','spr','boss','wind'].includes(st[1])){await sl(1);await pic('flw_'+st[1])}}
 if(!st[0]&&i>8&&!st[7]){R.flowersDone=true;break}
 if(i>3)R.lastCheat=await ev(`flwCheat()`)}
R.flowersEnd=await ev(`[S.active,S.got.flowers_stage,S.done.slice(-2),S.inv.slice(-2)]`);R.e2=er();for(let i=0;i<6;i++){await ev(`dlg&&dlgNext()`);await sl(.2)}
// ---- heist finale in Mama's garden, from several ways she can walk up
R.heist=await ev(`(()=>{const M=people.find(p=>p.userData.npc.id==='mama'),h=DMC.mama,out=[];const rc=new THREE.Raycaster(),ms=[];const root=FNP.root&&(DMB_NEAR());function DMB_NEAR(){return typeof DMB!=='undefined'&&DMB.near||FNP.root}
 root.updateMatrixWorld(true);root.traverse(o=>{if(o.isMesh)ms.push(o)});
 const near=(x,z,r,ys)=>{let b=9;for(const y of ys)for(let k=0;k<12;k++){const a=k/12*6.283;rc.set(new THREE.Vector3(x,y,z),new THREE.Vector3(Math.sin(a),0,Math.cos(a)));rc.far=r;const q=rc.intersectObjects(ms,false)[0];if(q)b=Math.min(b,q.distance)}return +b.toFixed(2)};
 for(const [lx,lz] of [[0,11.2],[0,10],[-1.5,9.6],[2.5,9.5],[-.9,7.4],[2.2,7.2]]){const P=toWorld(h,lx,lz),M0=M.position,d0=Math.hypot(P[0]-M0.x,P[1]-M0.z)||1,dx=(P[0]-M0.x)/d0,dz=(P[1]-M0.z)/d0,px=dz,pz=-dx;let sg=1;const at=(f,s)=>[M0.x+dx*f+px*s*sg,M0.z+dz*f+pz*s*sg];const a=at(.7,-2.9),b=at(.7,2.9);if(inBuilding(a[0],a[1],.4)&&!inBuilding(b[0],b[1],.4))sg=-1;
  const o={from:[lx,lz]};for(const [n,f,s,r,ys] of [['juju',1.05,0,.6,[.6,1.2]],['moomoo',1.5,1,.6,[.6,1.2]],['drawer',1.9,1.75,.5,[.45]],['cam',.7,-2.9,.5,[1.55]],['cam2',.5,-2.6,.5,[1.55]]]){const w=at(f,s);const q=[w[0]-h.x,w[1]-h.z],c=Math.cos(h.rot),sn=Math.sin(h.rot);o[n]=[+(q[0]*c-q[1]*sn).toFixed(2),+(q[0]*sn+q[1]*c).toFixed(2),'hit '+near(w[0],w[1],r,ys),'solid '+(inBuilding(w[0],w[1],.2)?1:0)]}out.push(o)}return out})()`);
for(const [i,l] of [[0,[0,11.2]],[1,[-1.5,9.6]],[2,[2.5,9.5]]]){
 await ev(`(()=>{const w=toWorld(DMC.mama,${l});her.position.set(w[0],0,w[1]);window.__hd=0;sceneHeistMama(people.find(p=>p.userData.npc.id==='mama'),()=>{window.__hd=1})})()`);await sl(1.6);await pic('heist'+i+'a');await sl(2.5);await pic('heist'+i+'b');if(i)await ev(`SC.on&&scSkip()`);else for(let k=0;k<50&&!window.__hd;k++)await sl(.5);await sl(1);R['heist'+i]=[!!window.__hd,await ev('SC.on')]}
R.e3=er();
// ---- opening shot
await ev(`(()=>{const p=CITY.spawn;her.position.set(p[0],0,p[1]);startCine()})()`);R.cine=await ev(`cine&&[cine.dur,cine.from.toArray(),cine.look.toArray()]`);await sl(.4);await pic('cine0');await sl(2.2);await pic('cine1');await sl(2);await pic('cine2');await sl(2.4);await pic('cine3');R.cineEnd=await ev(`!cine`);R.n=await ev('blds.length');R.e4=er();
return R;
