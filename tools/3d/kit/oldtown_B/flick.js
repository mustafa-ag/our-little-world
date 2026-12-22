// 1: does anything vanish while the camera turns/moves (picture with view skipping against picture without)? 2: cost of building squares along a drive
const S=s=>new Promise(r=>setTimeout(r,s*1000)),E=c=>__ev(c),R=window.__RR={log:[],gfx:document.getElementById('gfx').textContent,ph:E('PH.on')};
E(`window.__loop=requestAnimationFrame;window.requestAnimationFrame=()=>0`);await S(.3); // hold the game still
R.turn=JSON.parse(E(`(()=>{const W=108,H=215,cv=document.createElement('canvas');cv.width=W;cv.height=H;const x=cv.getContext('2d',{willReadFrequently:true}),out=[],i0=phCone;
 const shot=()=>{renderer.shadowMap.needsUpdate=true;composer.render();x.drawImage(renderer.domElement,0,0,W,H);return x.getImageData(0,0,W,H).data},dif=(a,b)=>{let n=0;for(let i=0;i<a.length;i+=4)if(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>48)n++;return n};
 const all=()=>{phCone=()=>null;OTB.last[3]=null;try{lodUpdate(true)}catch(e){}const p=shot();phCone=i0;OTB.last[3]=null;try{lodUpdate(true)}catch(e){}return p};
 for(const [n,X,Z] of [['spawn',-175.9,-165.9],['grass',90,246],['mile',288.7,31],['princes',-150,-245]]){let worst=0,at=0,noise=0,turned=1e9,control=0,prev=null;
  camera.position.set(X,groundAt(X,Z)+2.4,Z);camera.rotation.set(0,0,0);shot();
  for(let k=0;k<24;k++){const a=k*Math.PI/12;for(let q=0;q<3;q++){camera.rotation.set(-.08,a-(2-q)*.09,0,'YXZ');camera.updateMatrixWorld();if(q<2)composer.render()}
   const p1=shot(),p2=shot(),p3=all();noise=Math.max(noise,dif(p1,p2));const d=dif(p2,p3);if(prev)turned=Math.min(turned,dif(prev,p2));prev=p2;{const ks=Object.values(OTB.kinds).flatMap(K=>K.ims.flat()),v=ks.map(m=>m.count);for(const m of ks)m.count=0;const o=otbLod;otbLod=()=>{};control=Math.max(control,dif(p2,shot()));otbLod=o;ks.forEach((m,i)=>m.count=v[i])}if(d>worst){worst=d;at=k*15}shot()}
  out.push([n,'worst px of 23220',worst,'at',at,'same picture twice',noise,'control: 15 degree turn at least',turned,'control: props hidden, most',control])}
 return JSON.stringify(out)})()`));
R.drive=JSON.parse(E(`(()=>{const P=[[-170,-240],[60,-262],[250,-60],[288,31],[160,8],[154,215],[60,246],[-120,120],[-175,-165]];let mw=0,ml=0,late=0,lateM=0,f=0,sw=0,h=[0,0,0,0];
 for(const s of OTB.cells)if(s.gen){for(const g of s.gen){OTB.root.remove(g);g.geometry.dispose()}s.o=s.o.filter(o=>!s.gen.includes(o));s.gen=null}OTB.job=null;camera.position.set(P[0][0],4,P[0][1]);otbLod(true);
 for(let i=0;i<P.length-1;i++){const a=P[i],b=P[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1]),N=Math.ceil(L/.25);camera.rotation.set(0,Math.atan2(a[0]-b[0],a[1]-b[1]),0,'YXZ');
  for(let k=0;k<N;k++){camera.position.set(a[0]+(b[0]-a[0])*k/N,4,a[1]+(b[1]-a[1])*k/N);camera.updateMatrixWorld();const t0=performance.now();otbWork();const t1=performance.now();otbLod(false);const t2=performance.now();
   mw=Math.max(mw,t1-t0);ml=Math.max(ml,t2-t1);sw+=t2-t0;f++;const u=t1-t0;h[u<2?0:u<4?1:u<8?2:3]++;const w=OTB.cells.filter(s=>s.on&&s.rec&&!s.gen);if(w.length){late++;for(const s of w)lateM=Math.max(lateM,OTB.R[s.l]-s.d)}}}
 return JSON.stringify({frames:f,workMax:+mw.toFixed(2),lodMax:+ml.toFixed(2),mean:+(sw/f).toFixed(3),hist_lt2_4_8_more:h,framesWithLateSquare:late,lateMetres:+lateM.toFixed(1)})})()`));
E(`window.requestAnimationFrame=window.__loop`);return R;
