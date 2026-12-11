// ---------- v18 fireworks: rockets that burst into words, hearts or plain blooms ----------
const FW={list:[],spr:null,free:false,lookT:0,cool:0,shots:0,btn:null};
const FW_WHITE=new THREE.Color(0xffffff);
function fwSprite(){if(FW.spr)return FW.spr;const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.3,'rgba(255,255,255,.75)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,64,64);return FW.spr=new THREE.CanvasTexture(c)}
function fwWrap(text,maxc){const out=[];for(const para of text.split('\n')){let line='';for(const w of para.split(' ')){if(line&&(line+' '+w).length>maxc){out.push(line);line=w}else line=line?line+' '+w:w}out.push(line)}return out}
// the lit pixels of some text, as points: x from -0.5 to 0.5 across the text, y to the same scale
function fwTextPts(lines,max=900){const c=document.createElement('canvas');c.width=1024;c.height=512;const x=c.getContext('2d',{willReadFrequently:true});let fs=150;x.font=`700 ${fs}px Fredoka,system-ui,sans-serif`;
 const wmax=Math.max(1,...lines.map(l=>x.measureText(l).width));fs=Math.max(24,Math.min(150,Math.floor(150*960/wmax),Math.floor(470/lines.length/1.12)));x.font=`700 ${fs}px Fredoka,system-ui,sans-serif`;x.textAlign='center';x.textBaseline='middle';x.fillStyle='#fff';
 const lh=fs*1.12,y0=256-(lines.length-1)*lh/2;lines.forEach((l,i)=>x.fillText(l,512,y0+i*lh));
 const d=x.getImageData(0,0,1024,512).data;let step=3,pts=[];for(;;){pts=[];for(let py=0;py<512;py+=step)for(let px=0;px<1024;px+=step)if(d[(py*1024+px)*4+3]>120)pts.push([px,py]);if(pts.length<=max||step>14)break;step++}
 if(!pts.length)return fwHeartPts();let x0=1e9,x1=-1e9;for(const p of pts){x0=Math.min(x0,p[0]);x1=Math.max(x1,p[0])}const w=Math.max(60,x1-x0),cx=(x0+x1)/2;return pts.map(p=>[(p[0]-cx)/w,(256-p[1])/w])}
function fwHeartPts(n=240){const o=[];for(let i=0;i<n;i++){const t=i/n*6.283,k=i%3===0?.6:i%3===1?.8:1,hx=16*Math.pow(Math.sin(t),3),hy=13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t);o.push([hx/34*k,(hy+2)/34*k])}return o}
function fwSfx(kind,quiet){if(!SND.ctx||!SND.on)return;const c=SND.ctx,t=c.currentTime,v=quiet?.4:1;try{
 if(kind==='rise'){const o=c.createOscillator(),g=c.createGain();o.type='sine';o.frequency.setValueAtTime(420,t);o.frequency.exponentialRampToValueAtTime(1500,t+.95);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.025*v,t+.1);g.gain.linearRampToValueAtTime(0,t+1);o.connect(g).connect(SND.master);o.start(t);o.stop(t+1.05)}
 else{const len=(c.sampleRate*.9)|0,b=c.createBuffer(1,len,c.sampleRate),d=b.getChannelData(0);for(let i=0;i<len;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/len,2.4);
  const s=c.createBufferSource();s.buffer=b;const f=c.createBiquadFilter();f.type='lowpass';f.frequency.value=520;const g=c.createGain();g.gain.value=.5*v;s.connect(f).connect(g).connect(SND.master);s.start(t);
  for(let i=0;i<7;i++)tone(1800+Math.random()*2600,t+.25+Math.random()*.9,.05,.012*v,'square')}}catch(e){}}
// o: {c centre, pts or null (plain bloom), w world width, color, hold, right, from, rise, R, n, quiet}
function fwLaunch(o){const pts=o.pts,N=pts?pts.length:(o.n||240),pos=new Float32Array(N*3),col=new Float32Array(N*3),dir=new Float32Array(N*3),tgt=new Float32Array(N*3),geo=new THREE.BufferGeometry();
 geo.setAttribute('position',new THREE.BufferAttribute(pos,3));geo.setAttribute('color',new THREE.BufferAttribute(col,3));
 const base=new THREE.Color(o.color||0xffd36b),k=new THREE.Color(),R=o.right||new THREE.Vector3(1,0,0),W=o.w||40,from=o.from||new THREE.Vector3(o.c.x,1,o.c.z);
 for(let i=0;i<N;i++){const u=Math.random()*2-1,a=Math.random()*6.283,s=Math.sqrt(1-u*u),r=.55+Math.random()*.45,j=i*3;dir[j]=s*Math.cos(a)*r;dir[j+1]=u*r;dir[j+2]=s*Math.sin(a)*r;
  if(pts){tgt[j]=o.c.x+R.x*pts[i][0]*W;tgt[j+1]=o.c.y+pts[i][1]*W;tgt[j+2]=o.c.z+R.z*pts[i][0]*W}
  k.copy(base);if(Math.random()>.8)k.lerp(FW_WHITE,.7);else k.multiplyScalar(.75+Math.random()*.5);col[j]=k.r;col[j+1]=k.g;col[j+2]=k.b;pos[j]=from.x;pos[j+1]=from.y;pos[j+2]=from.z}
 const m=new THREE.Points(geo,new THREE.PointsMaterial({size:o.size||(pts?Math.max(.7,W*.032):1.7),map:fwSprite(),vertexColors:true,transparent:true,opacity:1,blending:THREE.AdditiveBlending,depthWrite:false,fog:false,sizeAttenuation:true}));
 m.frustumCulled=false;m.userData.keepGeo=true;scene.add(m);
 FW.list.push({m,pos,dir,tgt,N,c:o.c.clone(),from,t:0,rise:o.rise==null?1:o.rise,hold:o.hold||2.8,R:o.R||(pts?W*.3:12+Math.random()*7),text:!!pts,boomed:false,quiet:o.quiet});fwSfx('rise',o.quiet);return m}
function fwKill(f){scene.remove(f.m);f.m.geometry.dispose();f.m.material.dispose();FW.list=FW.list.filter(x=>x!==f)}
function fwTick(dt){for(const f of FW.list.slice()){f.t+=dt;const {pos,dir,tgt,N,c}=f,t=f.t;let op=1;
  if(t<f.rise){const k=t/f.rise,e=1-(1-k)*(1-k);for(let i=0;i<N;i++){const kk=Math.max(0,e-(i%16)/16*.1),j=i*3;pos[j]=f.from.x+(c.x-f.from.x)*kk;pos[j+1]=f.from.y+(c.y-f.from.y)*kk;pos[j+2]=f.from.z+(c.z-f.from.z)*kk}op=.9}
  else{if(!f.boomed){f.boomed=true;fwSfx('boom',f.quiet)}const b=t-f.rise,kb=Math.min(1,b/.5),eb=1-Math.pow(1-kb,3);
   if(f.text){const kf=Math.max(0,Math.min(1,(b-.3)/.9)),ef=kf*kf*(3-2*kf),end=1.2+f.hold,kd=b>end?(b-end)/1.6:0;
    for(let i=0;i<N;i++){const j=i*3,bx=c.x+dir[j]*f.R*eb,by=c.y+dir[j+1]*f.R*eb,bz=c.z+dir[j+2]*f.R*eb;
     pos[j]=bx+(tgt[j]-bx)*ef+dir[j]*kd*3;pos[j+1]=by+(tgt[j+1]-by)*ef-kd*kd*(6+dir[j+1]*4);pos[j+2]=bz+(tgt[j+2]-bz)*ef+dir[j+2]*kd*3}
    if(kd>=1){fwKill(f);continue}op=kd>0?1-kd:b>1.2?.84+.16*Math.sin(t*9):1}
   else{const g=b*b*2.2;for(let i=0;i<N;i++){const j=i*3;pos[j]=c.x+dir[j]*f.R*eb;pos[j+1]=c.y+dir[j+1]*f.R*eb-g;pos[j+2]=c.z+dir[j+2]*f.R*eb}op=Math.max(0,1-Math.max(0,b-.9)/1.3);if(b>2.2){fwKill(f);continue}}}
  f.m.material.opacity=op;f.m.geometry.attributes.position.needsUpdate=true}}
function fwView(){if(!SC.on)return new THREE.Vector3(-Math.sin(yaw),0,-Math.cos(yaw));const f=new THREE.Vector3();camera.getWorldDirection(f);f.y=0;if(f.lengthSq()<1e-6)f.set(0,0,-1);return f.normalize()}
// write something in the sky in front of the viewer, sized to fit the screen (phones in portrait get more, shorter lines)
function fwSay(text,o={}){// o.wrap: characters per line
 const f=o.dir||fwView(),right=new THREE.Vector3(-f.z,0,f.x),V=o.eye||(SC.on||!her?camera.position:her.position),D=o.dist||95,asp=camera.aspect,vis=2*D*Math.tan(camera.fov*Math.PI/360)*asp,heart=text==='♥';
 const W=Math.min(o.maxW||(heart?20:72),vis*.8),c=o.c||new THREE.Vector3(V.x+f.x*D+right.x*(o.side||0),o.y||(42+Math.random()*10),V.z+f.z*D+right.z*(o.side||0));
 return fwLaunch({c,pts:heart?fwHeartPts():fwTextPts(fwWrap(text,o.wrap||(asp<.8?11:asp<1.3?17:26))),w:W,color:o.color,hold:o.hold,right,rise:o.rise,quiet:o.quiet})}
// a cheeky face for the P.S.: one eye open, one winking, tongue out. Returns [face points, tongue points] (two colours, two shells)
function fwFacePts(){const f=[],tg=[],P=Math.PI;
 for(let i=0;i<96;i++){const a=i/96*2*P,k=i%2?.5:.47;f.push([Math.cos(a)*k,Math.sin(a)*k])}// head
 for(let i=0;i<16;i++){const a=i/16*2*P,k=i%2?.07:.035;f.push([-.19+Math.cos(a)*k,.14+Math.sin(a)*k*1.2])}// open eye
 for(let i=0;i<14;i++){const u=i/13;f.push([.09+u*.2,.11+Math.sin(u*P)*.07])}// the wink
 for(let i=0;i<34;i++){const a=P*(1.12+i/33*.76);f.push([Math.cos(a)*.3,.02+Math.sin(a)*.3])}// grin
 for(let i=0;i<30;i++){const u=i/29,a=P+u*P;tg.push([.1+Math.cos(a)*.085,-.3+Math.sin(a)*.15*(1+.0*u)]);if(i%3===0)tg.push([.1,-.28-u*.1])}// tongue, with its little line
 return[f,tg]}
function fwFace(c,right,W,hold){const [f,tg]=fwFacePts();fwLaunch({c,pts:f,w:W,color:0xffd36b,hold,right,size:Math.max(.9,W*.06)});fwLaunch({c,pts:tg,w:W,color:0xff5c8a,hold,right,size:Math.max(.9,W*.06),quiet:1})}
const FW_COLS=[0xffd36b,0xff6fa5,0x7fd4ff,0xc79bff,0x8cf5b0,0xff8a5c];
function fwBloom(o={}){const f=o.dir||fwView(),right=new THREE.Vector3(-f.z,0,f.x),V=o.eye||(SC.on||!her?camera.position:her.position),D=(o.dist||100)+Math.random()*30,s=(Math.random()*2-1)*(o.spread||38);
 return fwLaunch({c:new THREE.Vector3(V.x+f.x*D+right.x*s,(o.y||34)+Math.random()*26,V.z+f.z*D+right.z*s),color:o.color||FW_COLS[(Math.random()*6)|0],quiet:o.quiet,n:200})}

// ================= Mission: Happy Anniversary (starts by itself on 11 December; also in Menu → Missions) =================
// 1 the sky says it (cutscene) · 2 the rocket ride over the lake: heart gates, his words to fly through, rain clouds to
// shoot · 3 he holds her, a kiss and a photo · 4 her turn to light the sky · 5 the end cards and the door sign.
// all the words are Moomoo's own. Fireworks carry the short version; his full sentence shows underneath
const ANV_SKY=['I love you','Happy Anniversary',"It's all for u",'my princess da babi'];
const ANV_MEM=[['Thank you','Thank you for always being there for me.'],['Ur mine','I am always grateful that ur mine.'],['To dala3 u','That I have u to dala3,'],
 ['To take care of u','to take care of,'],['For everything','and to be there with me for everything.'],['Every day with you',"I can't wait for our 1 year, and for every single day with you."]];
const ANV_USER=['I love you','I adore u','My princess','Da babi','My girl','My wife','My everything','Ur mine'];
function annivToday(){const d=new Date();return d.getMonth()===11&&d.getDate()===11}
{const _mi=mqInject;mqInject=function(){_mi();if(!GD||GD._anv)return;GD._anv=1;
  (GD.memories.MEMORIES=GD.memories.MEMORIES||[]).push({id:'mem_anniv',title:'Our anniversary',description:'Fireworks over the lake. The whole sky said it for me.'});
  GD.quests.unshift({id:'q_anniv',title:'Happy Anniversary',giver:'moomoo',intro:'',steps:[{type:'mission',target:'anniv',hint:'Look up'}],
   complete:"I adore u. My princess, my girl, my wife, my everything.",rewardHearts:11,rewardCoins:0,rewardNpc:'moomoo',rewardMemory:'mem_anniv'});
  const y=new Date().getFullYear();if(annivToday()&&S.got.anniv!==y)setTimeout(()=>{if(S.got.anniv!==y&&!(MS.on&&MS.id==='anniv'))annivStart()},1800)}}
// the anniversary quest is never "offered": it only runs when it has been started (by the date, or from the Menu)
{const _ok=stepOk;stepOk=function(st){if(st.type==='mission'&&st.target==='anniv')return S.active==='q_anniv';return _ok(st)}}
function annivStart(){if(!GD)return;if(SC.on)scSkip();if(dlg)closeDlg();if(document.body.classList.contains('panel'))closePanel();if(driving)toggleCar();
 S.done=S.done.filter(d=>d!=='q_anniv');S.active='q_anniv';S.step=0;S.count=0;save();if(LOC!=='dubai_downtown')travel('dubai_downtown');else{refreshQuestCard();spawnQuestThings()}}
function annivSpot(){const sp=CITY.spawn,sh=(DTC&&DTC.shore)||[];let b=null,bd=1e9;for(const p of sh){const x=p.x-p.nx*2.6,z=p.z-p.nz*2.6,d=Math.hypot(x-sp[0],z-sp[1]);if(d<bd&&navOk(x,z)&&navOk(p.x-p.nx*5.5,p.z-p.nz*5.5)&&navOk(x-p.nz*1.5,z+p.nx*1.5)&&navOk(x+p.nz*1.5,z-p.nx*1.5)){bd=d;b={x,z,face:Math.atan2(p.nx,p.nz)}}}
 if(!b)b={x:sp[0],z:sp[1],face:dtFace()};if(DTF&&DTF.c){const a=Math.atan2(DTF.c[0]-b.x,DTF.c[1]-b.z);if(Math.cos(a-b.face)>.5)b.face=a}return b}
// the anniversary happens at night; when she leaves Downtown afterwards the day comes back (only if we were the ones to switch it)
function annivNight(){if(!night){FW.nightBy=1;setNight(true)}}
{const _tv=travel;travel=function(id){if(FW.nightBy&&id!=='dubai_downtown'){FW.nightBy=0;try{if(night)setNight(false)}catch(e){}}return _tv.apply(this,arguments)}}
// ---- the rocket ride: the two of them on a firework rocket, looping over the lake on a set course ----
// She steers inside the course (left/right/up/down), flies through six heart gates (each one sets off one of his lines,
// written in fireworks on the course ahead so she flies straight through the words), and shoots the grumpy rain clouds.
const RK={on:false,g:null,s:0,r:0,y:0,vr:0,vy:0,v:0,R:50,C:[0,0],alt:17,items:[],line:0,pops:0,next:0,end:0,soak:0,cd:0,go:0,done:null,fr:0};
const _rk={a:new THREE.Vector3(),b:new THREE.Vector3(),c:new THREE.Vector3(),t:new THREE.Vector3()};
function rkPos(s,r,y,out){const th=s/RK.R;return out.set(RK.C[0]+RK.R*Math.cos(th)-Math.cos(th)*r,RK.alt+2.5*Math.sin(th*2)+y,RK.C[1]+RK.R*Math.sin(th)-Math.sin(th)*r)}// r = metres to the rider's right
function rkTan(s,out){const th=s/RK.R;return out.set(-Math.sin(th),0,Math.cos(th))}
function rkPlan(){const c=(DTF&&DTF.c)||[MS.spot.x+Math.sin(MS.spot.face)*45,MS.spot.z+Math.cos(MS.spot.face)*45];RK.C=[c[0],c[1]];RK.alt=17;RK.R=0;
 // the widest loop whose whole width only passes over low things (planters, lamps): she can dip to alt-7.5
 const top=R=>{let mx=0;for(let i=0;i<60;i++){const th=i/60*6.283;for(const k of[R-9,R,R+9]){const x=c[0]+Math.cos(th)*k,z=c[1]+Math.sin(th)*k;for(const b of blds){const q=b.bb;if(x<q[0]-5||x>q[2]+5||z<q[1]-5||z>q[3]+5)continue;if(inRing(x,z,b.r)||ringDist(x,z,b.r)<5)mx=Math.max(mx,b.h||0)}}}return mx};
 for(const R of[56,50,44,38,32])if(top(R)<8){RK.R=R;break}
 if(!RK.R){RK.R=40;RK.alt=top(40)+12}}
function rkMesh(){const g=new THREE.Group(),bg=new THREE.CylinderGeometry(.42,.42,3,18);bg.rotateX(Math.PI/2);const body=tMesh(bg,0xff4f5e);g.add(body);
 for(const z of[-.9,.5]){const sg=new THREE.CylinderGeometry(.435,.435,.34,18);sg.rotateX(Math.PI/2);const st=new THREE.Mesh(sg,toonMat(0xffffff));st.position.z=z;g.add(st)}
 const ng=new THREE.ConeGeometry(.42,1,18);ng.rotateX(Math.PI/2);const nose=tMesh(ng,0xffc23f);nose.position.z=2;g.add(nose);
 for(let i=0;i<3;i++){const f=tMesh(new THREE.BoxGeometry(.06,.7,.8),0xffc23f),a=i*2.094+Math.PI;f.position.set(Math.sin(a)*.55,Math.cos(a)*.55,-1.3);f.rotation.z=-a;g.add(f)}
 const fl=new THREE.Mesh(new THREE.SphereGeometry(.2,12,10),new THREE.MeshBasicMaterial({color:0xffe08a}));fl.position.z=-1.75;fl.scale.z=1.8;g.add(fl);g.userData.flame=fl;return g}
function rkGate(sg){const r=(Math.random()*2-1)*6,y=-1.5+Math.random()*5,g=new THREE.Group(),m=new THREE.MeshBasicMaterial({color:0xff6fa5});
 for(let i=0;i<26;i++){const t=i/26*6.283,hx=16*Math.pow(Math.sin(t),3)/16*3,hy=(13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t))/16*3+.4,b=new THREE.Mesh(new THREE.SphereGeometry(.2,8,6),m);b.position.set(hx,hy,0);g.add(b)}
 rkPos(sg,r,y,g.position);rkTan(sg,_rk.t);g.rotation.y=Math.atan2(_rk.t.x,_rk.t.z);scene.add(g);RK.items.push({k:'gate',s:sg,r,y,g})}
function rkCloud(sc){const r=(Math.random()*2-1)*7,y=-2+Math.random()*6,g=cloudMesh();g.scale.setScalar(3);rkPos(sc,r,y-3,g.position);rkTan(sc,_rk.t);g.rotation.y=Math.atan2(-_rk.t.x,-_rk.t.z);scene.add(g);RK.items.push({k:'cloud',s:sc,r,y,g,dead:0})}
function rkStart(done){rkStop();rkPlan();const sp=MS.spot;RK.on=true;RK.done=done;RK.s=Math.atan2(sp.z-RK.C[1],sp.x-RK.C[0])*RK.R;RK.r=RK.y=RK.vr=RK.vy=RK.v=0;RK.line=RK.pops=RK.end=RK.soak=RK.cd=RK.fr=RK.wt=0;RK.go=3.2;RK.next=RK.s+70;
 if(driving)toggleCar();if(!RK.g){RK.g=rkMesh();RK.g.rotation.order='YXZ'}scene.add(RK.g);SC.lock=true;her.visible=true;hbInit();annivNight();try{if(DTF&&!DTF.show)startShow(false,0)}catch(e){}
 ACT.her=(B,f)=>{poseHips(B,0,-.36,0);poseApply(B,f,POSES.sit,1);poseApply(B,f,{LA:[.15,-.55,.8],LF:[-.1,-.2,1],RA:[-.15,-.55,.8],RF:[.1,-.2,1]},1)};
 ACT.mm=(B,f)=>{poseHips(B,0,-.4,0);poseApply(B,f,POSES.sit,1);poseApply(B,f,{LA:[.32,-.3,.9],LF:[-.3,-.1,1],RA:[-.32,-.3,.9],RF:[.3,-.1,1]},1)};
 toast(mobile?'Steer with the stick. Boom shoots!':'Steer: WASD. Shoot: F or Space')}
function rkStop(){for(const it of RK.items)scene.remove(it.g);RK.items=[];if(RK.g)scene.remove(RK.g);if(!RK.on)return;RK.on=false;SC.lock=false;SC.cam=null;MM.hold=null;ACT.her=ACT.mm=null;ps.vy=0;
 const sp=MS.spot;if(sp&&LOC==='dubai_downtown'){her.position.set(sp.x,groundAt(sp.x,sp.z),sp.z);ps.face=sp.face;yaw=sp.face+Math.PI;if(MM.ready)mmPlace()}}
function rkFire(){if(!RK.on||RK.cd>0||RK.go>0)return;RK.cd=.28;sfx('swing');const nose=rkPos(RK.s+2.4,RK.r,RK.y,new THREE.Vector3());let tg=null,bd=80;
 for(const it of RK.items)if(it.k==='cloud'&&!it.dead){const ds=it.s-RK.s;if(ds>3&&ds<bd){bd=ds;tg=it}}
 if(tg){tg.dead=.3;fwLaunch({c:tg.g.position.clone().setY(tg.g.position.y+3),from:nose,rise:.3,n:110,R:5,size:.55,color:FW_COLS[RK.pops%6],quiet:1})}
 else fwLaunch({c:rkPos(RK.s+42,RK.r+(Math.random()*2-1)*6,RK.y+3+Math.random()*5,new THREE.Vector3()),from:nose,rise:.45,n:150,R:7,size:.6,color:FW_COLS[(Math.random()*6)|0],quiet:1})}
function rkTick(dt,t){if(!RK.on)return;const ix=(keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0)+joy.x,iy=(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0)+joy.y;
 RK.cd-=dt;if(RK.go>0){const b=Math.ceil(RK.go);RK.go-=dt;const a=Math.ceil(RK.go);if(a!==b){if(a>0){toast(String(a));sfx('beep')}else{toast('Hold on!');sfx('go')}}}
 if(RK.soak>0)RK.soak-=dt;const vt=RK.go>0?0:RK.soak>0?8:14.5+RK.line*.5;RK.v+=(vt-RK.v)*Math.min(1,dt*1.6);RK.s+=RK.v*dt;
 RK.vr+=(Math.max(-1,Math.min(1,ix))*9-RK.vr)*Math.min(1,dt*5);RK.vy+=(Math.max(-1,Math.min(1,iy))*7-RK.vy)*Math.min(1,dt*5);RK.r=Math.max(-9,Math.min(9,RK.r+RK.vr*dt));RK.y=Math.max(-5,Math.min(7,RK.y+RK.vy*dt));
 const pos=rkPos(RK.s,RK.r,RK.y,_rk.a),T=rkTan(RK.s,_rk.t),face=Math.atan2(T.x,T.z),bob=RK.go>0?Math.sin(t*3)*.12:0;pos.y+=bob;
 RK.g.position.copy(pos);RK.g.rotation.set(-RK.vy*.035,face,-RK.vr*.04);RK.g.userData.flame.scale.set(1+Math.random()*.3,1+Math.random()*.3,1.5+Math.random()*1.2);
 her.position.set(pos.x+T.x*.35,pos.y-.02,pos.z+T.z*.35);ps.face=face;her.rotation.y=face;ps.vy=0;ps.speed=0;
 if(MM.ready){MM.goal=null;MM.hold={x:pos.x-T.x*.5,z:pos.z-T.z*.5,face,y:pos.y-.02}}
 if((RK.fr++&1)===0&&RK.v>2){rkPos(RK.s-2,RK.r,RK.y,_rk.b);splash(_rk.b,1,0xffc23f,.6)}
 rkPos(RK.s-10,RK.r*.6,RK.y*.6+3.6,_rk.b);rkPos(RK.s+14,RK.r*.8,RK.y*.8+1.2,_rk.c);if(RK.wt>0){RK.wt-=dt;_rk.c.lerp(RK.wc,.45*Math.min(1,RK.wt,(4-RK.wt)*2))}SC.cam=[[_rk.b.x,_rk.b.y,_rk.b.z],[_rk.c.x,_rk.c.y,_rk.c.z]];
 if(RK.next&&RK.next-RK.s<75){rkGate(RK.next);RK.next=0}
 for(const it of RK.items.slice()){const ds=it.s-RK.s,kill=()=>{scene.remove(it.g);RK.items=RK.items.filter(x=>x!==it)};
  if(it.k==='gate'){it.g.scale.setScalar(1+Math.sin(t*5)*.06);if(ds<0){kill();
    if(Math.hypot(RK.r-it.r,RK.y-it.y)<3.5){const m=ANV_MEM[RK.line];chime('heart');splash(pos,14,0xff6fa5,1.4);RK.line++;
     {const wc=rkPos(it.s+62,0,3.5,new THREE.Vector3()),wd=wc.clone().sub(rkPos(it.s+30,0,0,_rk.b)).setY(0).normalize();RK.wc=wc;RK.wt=4;fwSay(m[0],{c:wc,dir:wd,dist:30,rise:.35,from:pos.clone(),maxW:22,wrap:12,color:FW_COLS[RK.line%6],hold:2.4})}scCap('Moomoo',m[1],4.4);
     for(const d of[74,86,98])rkCloud(it.s+d);if(RK.line<ANV_MEM.length)RK.next=it.s+128;else{RK.end=it.s+112;for(let k=0;k<5;k++)setTimeout(()=>{if(RK.on)fwLaunch({c:rkPos(RK.s+40+Math.random()*25,(Math.random()*2-1)*16,4+Math.random()*10,new THREE.Vector3()),rise:.5,n:170,R:8,size:.6,color:FW_COLS[k%6],quiet:k>1})},700+k*520)}}
    else{toast('Missed it! Here it comes again');RK.next=it.s+58}}}
  else{it.g.position.y+=Math.sin(t*2+it.s)*dt*.4;if(it.dead){it.dead-=dt;if(it.dead<=0){kill();RK.pops++;sfx('pop');continue}}
   if(ds<0&&!it.dead){if(Math.hypot(RK.r-it.r,RK.y-it.y)<2.6){RK.soak=1.1;toast('Soaked!');sfx('spill');splash(pos,12,0x7fb2ff,1.2)}kill()}}}
 mqCard(`Fly through the hearts · ${RK.line}/${ANV_MEM.length} · clouds popped ${RK.pops}`);
 if(RK.end&&RK.s>RK.end){RK.end=0;const d=RK.done;RK.done=null;scnFade(true);setTimeout(()=>{rkStop();scnFade(false);d&&d()},480)}}
{const _j=jump;jump=function(){if(RK.on){rkFire();return}_j()}}
{const _ms=mqStop;mqStop=function(k){try{rkStop()}catch(e){}_ms(k)}}
MISSIONS.anniv={
 mine(){return MS.on&&MS.id==='anniv'},
 enter(){const M=MS;M.phase='';mqHud(false);mqCard('Happy Anniversary');
  if(LOC!=='dubai_downtown'||!DTC){const go=()=>{if(!this.mine()||LOC==='dubai_downtown')return;if(SC.on){setTimeout(go,600);return}if(dlg)closeDlg();travel('dubai_downtown')};setTimeout(go,900);return}
  annivNight();M.spot=annivSpot();
  let waited=0;const go=()=>{if(!this.mine()||MS.phase)return;if(!MM.ready&&waited<9){waited+=.4;setTimeout(go,400);return}// wait for his avatar: he should be there for this
   cine=null;if(dlg)closeDlg();if(document.body.classList.contains('panel'))closePanel();annivNight();M.spot=annivSpot();M.phase='intro';
   try{sceneAnnivIntro(()=>this.startFlight())}catch(e){dbgNote('anniversary intro',e);if(SC.on)scEnd();this.startFlight()}};setTimeout(go,1000)},
 // 2 ---- the rocket ride
 startFlight(){const M=MS;if(!this.mine())return;M.phase='fly';mqNoGoal();
  const after=()=>{if(!this.mine())return;M.phase='talk';say('Moomoo',["That's my girl.",'Now come here.'],()=>this.startDance(),MM.root)};
  try{scnFade(true);setTimeout(()=>{if(!this.mine())return;try{rkStart(after)}catch(e){dbgNote('rocket',e);rkStop();after()}scnFade(false)},460)}catch(e){dbgNote('rocket',e);after()}},
 startDance(){const M=MS,s=M.spot;M.phase='dance';mqGoal(s.x,s.z,'Moomoo');mqCard('Go to Moomoo');if(MM.ready)MM.goal={x:s.x,z:s.z,speed:3.4,stop:.4};
  for(let i=0;i<16;i++){const t=i/16*6.283,hx=16*Math.pow(Math.sin(t),3)/16*2.6,hz=(13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t))/16*2.6,c=Math.cos(s.face),sn=Math.sin(s.face);
   const l=new THREE.Mesh(new THREE.SphereGeometry(.09,10,8),new THREE.MeshBasicMaterial({color:0xffc98a}));l.position.set(s.x+c*hx+sn*hz,.12,s.z-sn*hx+c*hz);l.userData.keepGeo=true;mqAdd(l,false)}},
 startLaunch(){const M=MS;if(!this.mine())return;M.phase='launch';FW.shots=0;FW.free=true;mqNoGoal();toast(mobile?'Your turn. Tap Boom!':'Your turn. Press F!')},
 tick(dt,t){const M=MS,P=her.position;
  if(M.phase==='fly')rkTick(dt,t);
  else if(M.phase==='dance'){const s=M.spot;if(Math.hypot(P.x-s.x,P.z-s.z)<2.1&&!driving){M.phase='talk';mqNoGoal();MM.goal=null;try{sceneAnnivDance(()=>this.startLaunch())}catch(e){dbgNote('dance',e);if(SC.on)scEnd();this.startLaunch()}}}
  else if(M.phase==='launch'){mqCard(`Light the sky (${mobile?'Boom':'F'}) · ${Math.min(FW.shots,7)}/7`);
   if(FW.shots>=7&&FW.cool<-1.6){M.phase='talk';try{sceneAnnivTrailer(()=>{S.got.anniv=new Date().getFullYear();save();mqWin()})}catch(e){dbgNote('trailer',e);if(SC.on)scEnd();S.got.anniv=new Date().getFullYear();mqWin()}}}}};
// her own fireworks, always out over the lake (never into the buildings); the camera turns to look
function fwUser(){if(RK.on){rkFire();return}if(dlg||SC.on||driving||FW.cool>0||LOC!=='dubai_downtown'||document.body.classList.contains('panel'))return;if(!(FW.free||(MS.on&&MS.id==='anniv'&&MS.phase==='launch')))return;
 const P=her.position,L=(DTF&&DTF.c)||[P.x-Math.sin(yaw)*80,P.z-Math.cos(yaw)*80],dx=L[0]-P.x,dz=L[1]-P.z,D0=Math.hypot(dx,dz)||1,dir=new THREE.Vector3(dx/D0,0,dz/D0),dist=Math.min(105,Math.max(62,D0+10));
 FW.cool=.55;FW.yawT=Math.atan2(-dx,-dz);const i=FW.shots++,w=ANV_USER[(i>>1)%ANV_USER.length];
 if(i%2===0)fwSay(w,{dir,eye:P,dist,color:FW_COLS[i%6],y:36+Math.random()*6,side:(Math.random()*2-1)*8,hold:2.4});else{fwSay('♥',{dir,eye:P,dist,color:0xff3f86,side:(Math.random()*2-1)*22,y:30+Math.random()*14,hold:1.8});fwBloom({dir,eye:P,dist:dist-20,spread:24,quiet:1,y:26})}FW.lookT=3.4}
{const b=document.createElement('button');b.id='fwbtn';b.textContent='Boom';b.style.display='none';document.querySelector('.btns').prepend(b);b.addEventListener('pointerdown',e=>{e.stopPropagation();fwUser()});FW.btn=b;
 addEventListener('keydown',e=>{if(!e.repeat&&e.code==='KeyF')fwUser()});
 const st=document.createElement('style');st.textContent=`#fwbtn{background:rgba(255,194,63,.6)}
#trl{position:fixed;inset:0;z-index:8;display:none;place-items:end center;text-align:center;pointer-events:none;padding:14vh 6vw 27vh}#trl.on{display:grid}
#trl div{opacity:0;transition:opacity .9s;max-width:760px}#trl div.on{opacity:1}
#trl h2{margin:0;font:700 clamp(30px,7.5vw,60px)/1.05 Fredoka,system-ui,sans-serif;text-shadow:0 3px 18px #000,0 0 4px #000;text-wrap:balance}
#dnd{position:fixed;inset:0;z-index:16;background:#0b0c18;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;opacity:0;pointer-events:none;transition:opacity .8s;padding:24px}#dnd.on{opacity:1}
#dnd b{display:block;width:min(230px,60vw);margin:0 auto 22px;padding:58px 18px 26px;border-radius:26px;background:#ff4f93;color:#fff;font:700 clamp(24px,6vw,32px)/1.1 Fredoka,system-ui,sans-serif;position:relative;transform:rotate(-4deg);box-shadow:0 14px 40px rgba(255,79,147,.35)}
#dnd b::before{content:'';position:absolute;left:50%;top:16px;width:30px;height:30px;margin-left:-15px;border-radius:50%;background:#0b0c18}
#dnd span{font:500 clamp(16px,3.8vw,20px)/1.4 Fredoka,system-ui,sans-serif;color:#ffd1e3}
#trl p{margin:12px 0 0;font:500 clamp(16px,3.6vw,22px)/1.4 Fredoka,system-ui,sans-serif;color:#ffd1e3;text-shadow:0 2px 10px #000,0 0 3px #000;text-wrap:balance}`;document.head.append(st);
 {const n=document.createElement('div');n.id='dnd';const b=document.createElement('b');b.textContent='Do not disturb';const s=document.createElement('span');s.textContent='Apartment 1701 · the rest of tonight is just for us';n.append(b,s);document.body.append(n)}
 const d=document.createElement('div');d.id='trl';const i=document.createElement('div');i.append(document.createElement('h2'),document.createElement('p'));d.append(i);document.body.append(d)}
{const _pf=placesFrame;placesFrame=function(dt){_pf(dt);try{fwTick(dt);FW.cool-=dt;
   MM.beside=!!(FW.free||(MS.on&&MS.id==='anniv'))&&LOC==='dubai_downtown';const can=RK.on||(FW.free||(MS.on&&MS.id==='anniv'&&MS.phase==='launch'))&&LOC==='dubai_downtown'&&!SC.on&&!driving;FW.btn.style.display=can?'block':'none';
   if(FW.lookT>0&&!SC.on&&!RK.on){FW.lookT-=dt;pitch+=(-.22-pitch)*Math.min(1,dt*2.5);if(FW.yawT!=null)yaw=angLerp(yaw,FW.yawT,Math.min(1,dt*2.2));FW.back=1}else if(FW.back&&!SC.on&&!RK.on){FW.yawT=null;pitch+=(.18-pitch)*Math.min(1,dt*1.2);if(pitch>.12)FW.back=0}}catch(e){dbgNote('fireworks',e)}}}
// ---- scene 1: the sky says it ----
function sceneAnnivIntro(done){const sp=MS.spot,F=scnFrame(sp.x,sp.z,sp.face),hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},mm=scnMM();let flag={};
 const fin=scnOnce(()=>{try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('anniversary',e)}}),bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{hbInit();const dir=new THREE.Vector3(Math.sin(sp.face),0,Math.cos(sp.face)),eye=new THREE.Vector3(sp.x,2,sp.z),sky=(text,o={})=>fwSay(text,Object.assign({dir,eye,dist:92},o));
  const back=(k,cut)=>scnCam(F,1.25-.4*k,2.7,-5.8-.5*k,0,15,60,cut),front=(k,cut)=>scnCam(F,1.5-.6*k,1.5,4.3-.3*k,0,1.3,0,cut),up={NK:[0,1,-.45]};
  const place=()=>{const h=F.pt(.45,0),m=F.pt(-.5,0);hs.pin=h;hs.face=sp.face;her.position.x=h[0];her.position.z=h[1];ps.face=sp.face;her.rotation.y=sp.face;if(mm){MM.goal=null;MM.hold={x:m[0],z:m[1],face:sp.face};MM.root.position.x=m[0];MM.root.position.z=m[1];MM.face=sp.face}
   annivNight();try{if(DTF&&!DTF.show)startShow(false,0)}catch(e){}};
  const hearts=()=>{sky('♥',{color:0xff3f86,side:-26,y:58,maxW:15,hold:2.2,quiet:1});sky('♥',{color:0xff3f86,side:26,y:58,maxW:15,hold:2.2,quiet:1})};
  const steps=[
   {dur:.5,enter(){scnFade(true)},exit(){place();scnFade(false);back(0,true)}},
   {dur:5.2,enter(){flag={};scnPose(hs,up);if(mm)scnPose(ms,up)},tick(k,dt,sec){back(k*.3);if(sec>.3&&!flag.a){flag.a=1;sky(ANV_SKY[0],{color:0xff6fa5,hold:3.4,y:48})}if(sec>2.7&&!flag.b){flag.b=1;scCap('Moomoo','Look up, Juju.',2.4)}}},
   {dur:5.6,enter(){flag={}},tick(k,dt,sec){back(.3+k*.3);if(sec>.2&&!flag.a){flag.a=1;sky(ANV_SKY[1],{color:0xffd36b,hold:3.6,y:50})}if(sec>1.4&&!flag.b){flag.b=1;hearts();scnPose(hs,Object.assign({},POSES.cheer,up))}}},
   {dur:4.6,enter(){flag={};front(0,true);scnPose(hs,null);hs.face=sp.face-1.1;if(mm){scnPose(ms,null);MM.hold.face=sp.face+1.1;mmNod(1)}scCap('Moomoo','Happy anniversary, my princess.',3.4);fwBloom({dir,eye,quiet:1});fwBloom({dir,eye,quiet:1})},tick(k){front(k)},
    exit(){hs.face=sp.face;if(mm&&MM.hold)MM.hold.face=sp.face}},
   {dur:5.4,enter(){flag={};back(.6,true);scnPose(hs,up);if(mm)scnPose(ms,up)},tick(k,dt,sec){back(.6+k*.2);if(sec>.2&&!flag.a){flag.a=1;sky(ANV_SKY[2],{color:0x7fd4ff,hold:3.4,y:50})}}},
   {dur:5.4,enter(){flag={}},tick(k,dt,sec){back(.8+k*.2);if(sec>.2&&!flag.a){flag.a=1;sky(ANV_SKY[3],{color:0xff6fa5,hold:3.4,y:48})}if(sec>1.3&&!flag.b){flag.b=1;hearts()}}},
   {dur:2.8,enter(){scnPose(hs,null);if(mm)scnPose(ms,null);scCap('Moomoo','Hold on to me. I have things to tell u. Up there.',2.6)},tick(){back(1)}}];
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);ACT.extra.push(()=>{if(dlg)closeDlg()});// nothing else gets to talk over this
  scPlay(scnSteps('anniversary intro',steps,bail),fin,()=>{});
 }catch(e){dbgNote('anniversary intro',e);fin()}}
// ---- scene 2: he holds her, a kiss, and a photo (he asked for no dance) ----
function sceneAnnivDance(done){const sp=MS.spot,F=scnFrame(sp.x,sp.z,sp.face),hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},mm=scnMM(),kiss={a:0,r:.34,lift:0};let flag={},a0=sp.face+Math.PI/2;
 const fin=scnOnce(()=>{try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('dance',e)}}),bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 try{hbInit();const dir=new THREE.Vector3(Math.sin(sp.face),0,Math.cos(sp.face)),eye=new THREE.Vector3(sp.x,2,sp.z);
  const pair=(a,r=.36)=>{const sx=Math.sin(a)*r,sz=Math.cos(a)*r;hs.pin=[sp.x+sx,sp.z+sz];hs.face=a+Math.PI;if(mm)MM.hold={x:sp.x-sx,z:sp.z-sz,face:a}};
  const sway=s=>t=>({LA:[.22,.32,1],LF:[-.12,.3,1],RA:[-.22,.32,1],RF:[.12,.3,1],NK:[0,1,-.18],hx:.035*Math.sin(t*2.2)*s}),hold=s=>t=>({LA:[.3,-.5,.8],LF:[-.2,-.15,1],RA:[-.3,-.5,.8],RF:[.2,-.15,1],NK:[0,1,.2],hx:.035*Math.sin(t*2.2)*s});
  const steps=[
   {dur:.5,enter(){scnFade(true)},exit(){pair(a0);her.position.x=hs.pin[0];her.position.z=hs.pin[1];ps.face=hs.face;if(mm){MM.goal=null;MM.root.position.x=MM.hold.x;MM.root.position.z=MM.hold.z;MM.face=MM.hold.face}try{if(DTF&&!DTF.show)startShow(false,0)}catch(e){}scnFade(false);scnCam(F,2.6,1.6,2.4,0,1.2,0,true)}},
   // no dance: he just holds her and says it, with the lake behind them
   {dur:8.6,enter(){flag={};pair(a0,.33);scnPose(hs,{LA:[.2,.5,1],LF:[-.2,.55,.7],RA:[-.2,.5,1],RF:[.2,.55,.7],NK:[0,1,-.22]});// her arms round his neck, looking up at him
     if(mm)scnPose(ms,{LA:[.3,-.4,.85],LF:[-.9,-.05,.4],RA:[-.3,-.4,.85],RF:[.9,-.05,.4],NK:[0,1,.3]})},// his round her back, looking down at her
    tick(k,dt,sec){pair(a0,.33);const pa=a0+Math.PI/2,d=3.5-1.1*k,sl=.5-k;scCam(sp.x+Math.sin(pa)*d+Math.sin(a0)*sl,F.y+1.5+.1*k,sp.z+Math.cos(pa)*d+Math.cos(a0)*sl,sp.x,F.y+1.3,sp.z,sec<dt*1.5);
     if(sec>.8&&!flag.a){flag.a=1;scCap('Moomoo','I adore u.',2.8)}if(sec>4.2&&!flag.b){flag.b=1;scCap('Moomoo','My princess. My girl. My wife. My everything.',4.2)}
     if(sec>4.6&&!flag.c){flag.c=1;for(const sd of[-16,16])fwSay('♥',{dir,eye,color:0xff6fa5,side:sd,y:13,maxW:8,hold:2.2,quiet:1,dist:62})}}},
   // the kiss: side on, from the waist up; she is lifted until their faces meet, with a heart going off behind them
   {dur:4.6,enter(){flag={};kiss.a=a0;kiss.r=.34;kiss.lift=0;scCap();scnPose(hs,{LA:[.2,.5,1],LF:[-.2,.55,.7],RA:[-.2,.5,1],RF:[.2,.55,.7],NK:[0,1,-.3]});
     if(mm)scnPose(ms,{LA:[.3,-.4,.85],LF:[-.9,-.05,.4],RA:[-.3,-.4,.85],RF:[.9,-.05,.4],SP:[0,1,.28],NK:[0,1,.5]});// his arms wrap round her back
     hs.after=B=>{if(!mm||!B.Head||!MM.bones.Head)return;poseHips(B,0,kiss.lift,0);const h=B.Head.getWorldPosition(new THREE.Vector3()),m=MM.bones.Head.getWorldPosition(new THREE.Vector3());
      kiss.lift=Math.max(0,Math.min(.5,kiss.lift+(m.y-.03-h.y)*.3));kiss.r=Math.max(.1,Math.min(.45,kiss.r+(Math.hypot(m.x-h.x,m.z-h.z)-.19)*-.12))};
     const pa=kiss.a+Math.PI/2;fwSay('♥',{dir:new THREE.Vector3(-Math.sin(pa),0,-Math.cos(pa)),eye,color:0xff3f86,y:15,maxW:11,hold:6,quiet:1,dist:46,rise:.6})},
    tick(k,dt,sec){pair(kiss.a,kiss.r);const pa=kiss.a+Math.PI/2,d=2.1-.5*k;scCam(sp.x+Math.sin(pa)*d,F.y+1.62,sp.z+Math.cos(pa)*d,sp.x,F.y+1.6,sp.z,sec<dt*1.5);if(k>.45&&!flag.k){flag.k=1;chime('heart')}},
    exit(){hs.after=null}},
   // the photo: both turn to the camera, out over the water
   {enter(){const h=F.pt(.34,0),m=F.pt(-.38,0);hs.pin=h;hs.face=sp.face;if(mm)MM.hold={x:m[0],z:m[1],face:sp.face};scnPose(hs,{NK:[-.25,1,.05],SP:[-.1,1,0]});if(mm)scnPose(ms,{LA:[.75,-.2,.2],LF:[.9,-.1,.3]});
     scnCam(F,.1,1.45,3.1,0,1.25,0,true);
     scCap('Moomoo','One for the wall. Smile.',2.4);hs.ph=0;const nx=()=>{if(hs.ph<2){hs.ph=2;scNext()}};try{takePhoto('Our anniversary',nx)}catch(e){nx()}},
    tick(){scnCam(F,.1,1.45,3.1,0,1.25,0);const p=document.body.classList.contains('panel');if(hs.ph===0&&p)hs.ph=1;else if(hs.ph===1&&!p){hs.ph=2;scNext()}}},// closing the photo any other way moves on too
   {dur:1.2,enter(){scnPose(hs,null);if(mm)scnPose(ms,null)}}];
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);scPlay(scnSteps('dance scene',steps,bail),fin,()=>{if(document.body.classList.contains('panel'))closePanel();photoReq=null});
 }catch(e){dbgNote('dance scene',e);fin()}}
// ---- scene 3: the end card. This is the trailer; the rest is still being built ----
function sceneAnnivTrailer(done){const sp=MS.spot,F=scnFrame(sp.x,sp.z,sp.face),hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},mm=scnMM(),box=$('trl'),card=box.firstChild;let last=-1;
 const fin=scnOnce(()=>{box.classList.remove('on');card.classList.remove('on');$('dnd').classList.remove('on');try{scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('trailer',e)}}),bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
 const CARDS=[['Our Little World','made by Moomoo, for his Juju'],["It's a work in progress",'but I hope u love it'],["It's all for u",'my princess da babi'],["I can't wait for our 1 year",'and for every single day with you'],['I love you','happy anniversary'],['P.S.','I want my 500 AED btw 😜']];
 try{hbInit();const dir=new THREE.Vector3(Math.sin(sp.face),0,Math.cos(sp.face)),eye=new THREE.Vector3(sp.x,2,sp.z),up={NK:[0,1,-.4]};
  const show=i=>{card.classList.remove('on');setTimeout(()=>{if(!SC.on)return;card.firstChild.textContent=CARDS[i][0];card.lastChild.textContent=CARDS[i][1];card.classList.add('on')},i?700:50)};
  const steps=[
   {dur:.4,enter(){const h=F.pt(.42,0),m=F.pt(-.46,0);hs.pin=h;hs.face=sp.face;if(mm){MM.goal=null;MM.hold={x:m[0],z:m[1],face:sp.face}}scnPose(hs,up);if(mm)scnPose(ms,up);box.classList.add('on');scnCam(F,2.4,3.1,-7.5,0,15,60,true)}},
   {dur:31,tick(k,dt,sec){scnCam(F,2.4-4.8*k,3.1+.4*k,-7.5-1.5*k,0,15+3*k,60);const i=Math.min(5,Math.floor(sec/5));if(i!==last){last=i;show(i);
      if(i===4){fwSay(ANV_SKY[0],{dir,eye,dist:105,color:0xffd36b,hold:3.2,y:56});}
      if(i===5){fwSay('I want my 500 AED btw',{dir,eye,dist:105,color:0x8cf5b0,hold:3.6,y:58});const rt=new THREE.Vector3(-dir.z,0,dir.x);fwFace(new THREE.Vector3(eye.x+dir.x*105,34,eye.z+dir.z*105),rt,23,3.6)}}
     if(((sec/1.15)|0)!==(((sec-dt)/1.15)|0)){if(Math.random()<.35)fwSay('♥',{dir,eye,color:0xff3f86,side:(Math.random()*2-1)*40,y:30+Math.random()*20,maxW:13,hold:1.4,quiet:1,dist:110});else fwBloom({dir,eye,quiet:Math.random()<.6,y:26})}}},
   {dur:1.2,enter(){card.classList.remove('on')}},
   // and then they went home. The camera stays outside.
   {dur:5.2,enter(){$('dnd').classList.add('on');chime('heart')},exit(){$('dnd').classList.remove('on')}},
   {dur:.9}];
  scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);scPlay(scnSteps('trailer',steps,bail),fin,()=>{});
 }catch(e){dbgNote('trailer',e);fin()}}
