// ---------- v19 anniversary: the long version (about 25-30 minutes), a journey through our places ----------
// 0 Downtown: the sky says it (cutscene) · 1 Kite Beach: catch the memory charms hanging from the kites, dodge the waves ·
// 2 Mama's house: Tiger ran off with Moomoo's present; Juju turns into Tiger (and the world turns bright and cartoony),
//   climbs the furniture, dodges the hoover, knocks Mama's cups over, brings the present down · 3 Edinburgh: three memory
//   stops, then the boss: Sir Haar, the grumpy rain cloud (hail, swoops, hit him while he's dizzy) · 4 Downtown: the rocket
//   ride, he holds her, her fireworks, the end cards. Models (Tiger, Sir Haar, kite, umbrella, sail) are made in Blender:
//   tools/3d/kit/build_anniv.py -> models/anniv_kit.glb. The stage is kept in S.got.anv2; MISSIONS.anniv.enter() resumes it.
// Every line Juju reads is in A2_TXT, so it can be changed in one place.
const A2_TXT={
 next:["Tonight I'm taking u everywhere that's ours.",'First stop: Kite Beach. Hold my hand.'],
 beachHi:['Kite Beach. Smell that? Sea, sun, and somebody\'s barbecue.','Every kite up there is carrying one of my memories of u.','Catch the hearts hanging off their tails. Jump for the high ones. And watch the waves!'],
 beach:['Kite Beach. One of our places.',"Sand in our shoes, and I didn't care.",'Every walk with u is my favourite walk.','U, laughing in the wind.',"I'd fly a hundred kites for that smile.",'The sea is big. What I feel for u is bigger.','Here, with u, everything goes quiet.','Okay. One more stop. Trust me.'],
 beachEnd:['That was all eight.','Next stop: Mama\'s. She said she has something for us.'],
 mamaHi:[["Mama","Juju habibti! Moomoo! Come in, come in."],["Mama","Bad news. Tiger took Moomoo's present for u and ran off with it."],["Mama","He's up there somewhere. On top of the cupboards. Again."]],
 moomooIdea:['Only a cat can get up there.','Juju… close ur eyes for a second. Trust me.'],
 tigerGo:['Meow?!','(You are Tiger now. Big jumps. Tiny paws.)'],
 tigerTips:['Jump from the sofa to the shelves, then along to the cupboards.','The hoover is NOT ur friend.','Bonus: Mama has three cups on the shelves. Tiger may… knock them off.'],
 tigerGot:['Got it! Now bring it down to Moomoo.'],
 tigerBack:['Juju! There u are. U make a very cute cat.','Open it. Go on.'],
 present:["It's a rocket. For two.",'For later. First: Edinburgh.'],
 edinHi:['Edinburgh. Our trip, together.','Three places to see. Follow the hearts.'],
 edin:['Edinburgh. Our trip, together.','Cold city, warm hands.',"I'd get lost in every city in the world, as long as it's with u."],
 haarIn:[['Sir Haar','WHO is having a lovely time in MY city?'],['Sir Haar','Nobody has a lovely time in Edinburgh. I forbid it. HAIL!']],
 haarTips:['Stay out of the shadows. That is where the hail lands.','When he swoops down at u, step aside. Then he gets dizzy. That is ur chance!'],
 haarWin:[['Sir Haar','…Fine. FINE. I suppose u two may have a lovely time.'],['Sir Haar','Just this once.'],['Moomoo','Did we just beat the weather? In Scotland?']],
 home:['One more thing, Juju. Back to Downtown.','That rocket isn\'t going to fly itself.'],
};
const A2={BEACH:'kite_beach_in',HOUSE:'mama_house_in',kit:null,kitLoading:false,kitWait:[],tiger:null,tigerOn:false,pop:false,popPass:null,look0:null,
 kites:[],wave:null,plats:[],cups:[],present:null,hoov:null,carry:false,ph:0,camD:null,beams:[],arena:null,hail:[],lastStage:-1};
const _a2={v:new THREE.Vector3(),w:new THREE.Vector3()};
const A2_URL=()=>window.__AK_URL||AS.ak||'models/anniv_kit.glb';
// ---- the Blender kit: loaded once, cloned by name ----
function a2Kit(cb){if(A2.kit){cb&&cb(A2.kit);return}if(cb)A2.kitWait.push(cb);if(A2.kitLoading)return;A2.kitLoading=true;
 gl.load(A2_URL(),g=>{const k={};g.scene.traverse(o=>{if(!o.name)return;k[o.name]=k[o.name]||o;if(o.isMesh){const m=o.material,c=m&&m.color?m.color.clone():new THREE.Color(0xffffff);
    const e=m&&m.emissive&&m.emissiveIntensity>0&&m.emissive.getHex()?m.emissive.clone():null;o.material=toonMat(c,e?{emissive:e,emissiveIntensity:.4}:{});o.castShadow=true}});
   A2.kit=k;const w=A2.kitWait;A2.kitWait=[];for(const f of w){try{f(k)}catch(e){dbgNote('anniversary kit',e)}}},undefined,e=>{A2.kitLoading=false;console.warn('anniv kit',e);dbgNote('anniversary kit',e)})}
function a2Clone(name){if(!A2.kit||!A2.kit[name])return null;const o=A2.kit[name].clone(true);o.position.set(0,0,0);o.traverse(c=>{c.userData.keepGeo=true});return o}
function a2Part(root,name){let f=null;root.traverse(o=>{if(!f&&o.name===name)f=o});return f}
// ---- places of our own: Kite Beach and Mama's house ----
{const _mi=mqInject;mqInject=function(){_mi();if(!GD||GD._a2)return;GD._a2=1;
  PLACES[A2.BEACH]={name:'Kite Beach · Dubai',region:'gulf',interior:1};PLACES[A2.HOUSE]={name:"Mama's house",region:'gulf',interior:1};
  (GD.memories.MEMORIES=GD.memories.MEMORIES||[]).push({id:'mem_tiger',title:'Tiger saves the day',description:'Turned into a cat, climbed the cupboards, knocked over three cups. Worth it.'});
  const q=GD.quests.find(q=>q.id==='q_anniv');if(q){q.steps=[{type:'mission',target:'anniv',hint:'Our places, one by one'}];q.rewardHearts=25}}}
{const _bh=buildHome;buildHome=function(){if(LOC===A2.BEACH)return a2BuildBeach();if(LOC===A2.HOUSE)return a2BuildHouse();_bh()}}
{const _ga=groundAt;groundAt=function(x,z){if(LOC===A2.HOUSE)return a2HouseGround(x,z);if(LOC===A2.BEACH)return 0;return _ga(x,z)}}
{const _tc=toggleCar;toggleCar=function(){if(LOC===A2.BEACH||LOC===A2.HOUSE)return;_tc()}}
function a2Box(w,h,d,c,x,y,z,o){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),toonMat(c,o));m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;cityGroup.add(m);return m}
function a2Tex(draw,w=256,h=256){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t}
function a2Palm(x,z,s=1){const g=new THREE.Group();for(let i=0;i<5;i++){const seg=new THREE.Mesh(new THREE.CylinderGeometry(.16-i*.015,.19-i*.015,1.3,8),toonMat(i%2?0x9a7650:0x8a6a48));seg.position.set(i*.08,.65+i*1.25,0);seg.rotation.z=-.06;g.add(seg)}
 for(let i=0;i<7;i++){const l=new THREE.Mesh(new THREE.ConeGeometry(.35,2.6,4),toonMat(i%2?0x4fa64a:0x3d8f3f));l.scale.z=.25;const a=i/7*6.283;l.position.set(.4+Math.cos(a)*1.1,6.3,Math.sin(a)*1.1);l.rotation.set(Math.sin(a)*1.2,0,-Math.cos(a)*1.2-0);l.rotation.order='YXZ';l.rotation.y=-a;l.rotation.x=1.15;g.add(l)}
 g.position.set(x,0,z);g.scale.setScalar(s);cityGroup.add(g);return g}
function a2BuildBeach(){clearCity();CITY={spawn:[0,-3],pois:[],buildings:[],roadLines:[],footLines:[],land:[]};water.visible=false;car.visible=false;
 lands=[{p:[[[-30,-8],[30,-8],[30,12],[-30,12]]],bb:[-30,-8,30,12]}];
 const sandT=a2Tex((x,w,h)=>{x.fillStyle='#f3dcae';x.fillRect(0,0,w,h);for(let i=0;i<260;i++){x.fillStyle=Math.random()<.5?'rgba(255,246,214,.5)':'rgba(205,168,112,.35)';x.beginPath();x.arc(Math.random()*w,Math.random()*h,1+Math.random()*2.5,0,7);x.fill()}});
 sandT.wrapS=sandT.wrapT=THREE.RepeatWrapping;sandT.repeat.set(24,12);
 const sand=new THREE.Mesh(new THREE.PlaneGeometry(400,60).rotateX(-Math.PI/2),toonMat(0xffffff,{map:sandT}));sand.position.set(0,0,-18);sand.receiveShadow=true;cityGroup.add(sand);
 // the promenade behind the beach
 a2Box(400,.12,5,0xd8c9b0,0,.06,-12);for(let i=-7;i<=7;i++)a2Palm(i*8+((i*37)%5),-14.5,.9);
 // the sea
 const sea=new THREE.Mesh(new THREE.PlaneGeometry(1200,700).rotateX(-Math.PI/2),toonMat(0x2fa6d8,{emissive:0x0b4a70,emissiveIntensity:.35}));sea.position.set(0,-.06,362);cityGroup.add(sea);
 const shallow=new THREE.Mesh(new THREE.PlaneGeometry(400,10).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0x7fe0e6,transparent:true,opacity:.55,depthWrite:false}));shallow.position.set(0,-.03,16);cityGroup.add(shallow);
 // the wave that comes up the sand: a foam strip and a thin sheet of water behind it
 const foam=new THREE.Mesh(new THREE.PlaneGeometry(60,1.1).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.9,depthWrite:false}));foam.position.set(0,.03,12);cityGroup.add(foam);
 const sheet=new THREE.Mesh(new THREE.PlaneGeometry(60,1).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0x8fe3f0,transparent:true,opacity:.6,depthWrite:false}));sheet.position.set(0,.02,12);cityGroup.add(sheet);
 A2.wave={foam,sheet,t:0,period:7.5,front:12,hit:false};
 // lifeguard tower, umbrellas and the sail on the horizon (Blender models where the kit is ready)
 a2Box(.2,2.4,.2,0xffffff,-18,1.2,4);a2Box(.2,2.4,.2,0xffffff,-16.4,1.2,4);a2Box(2,.2,1.6,0xff4f5e,-17.2,2.5,4);a2Box(2,.9,.1,0xffffff,-17.2,3,3.25);a2Box(2.2,.15,2,0xffc23f,-17.2,3.5,4);
 a2Kit(()=>{if(LOC!==A2.BEACH)return;for(const [x,z,r] of[[-9,-4,.3],[7,-5,-.2],[15,-2,.5],[-24,-5,0]]){const u=a2Clone('umbrella');if(u){u.position.set(x,0,z);u.rotation.y=r;cityGroup.add(u)}}
  const s=a2Clone('sail');if(s){s.position.set(-150,0,240);s.rotation.y=.9;s.scale.setScalar(1.4);cityGroup.add(s)}});
 for(const [x,z] of[[-9,-3.2],[7,-4.2],[15,-1.2]]){a2Box(.8,.15,1.9,0xffffff,x+.9,.35,z);a2Box(.8,.4,.3,0xffffff,x+.9,.55,z-.8)}
 her.position.set(0,0,-3);her.visible=true;driving=false;A2.kites=[];
 // Look = Fortnite: swap in the Blender-built beach (tools/3d/kit/style_kitebeach*.py); the props above stay until it arrives
 if(typeof FN!=='undefined'&&FN.on){const keep=new Set([A2.wave.foam,A2.wave.sheet]),old=cityGroup.children.filter(o=>!keep.has(o));a2FnBeach(old)}}
function a2FnBeach(old){const put=g=>{if(LOC!==A2.BEACH)return;for(const o of old)o.parent&&o.parent.remove(o);const b=g.clone(true);b.rotation.y=Math.PI;b.traverse(o=>{o.userData.keepGeo=true;if(o.isMesh){o.castShadow=true;o.receiveShadow=true}});cityGroup.add(b);
  if(A2.wave){A2.wave.foam.position.y=.06;A2.wave.sheet.position.y=.05}
  try{scene.fog.density*=.35;SKYU.uFogQ.value.w*=.4}catch(e){}};
 if(A2.fnBeach){put(A2.fnBeach);return}gl.load(AS.akb||'models/kitebeach_fn.glb',g=>{A2.fnBeach=g.scene;put(g.scene)},undefined,e=>console.warn('fortnite beach',e))}
// Mama's house: living room in front, kitchen at the back. Furniture tops are platforms (only a cat gets onto the high ones).
const A2_PLATS=[// x0,z0,x1,z1,top,colour
 [-6,2.4,-2,3.4,.5,0x8a6fb0],[-6,3.4,-2,4,1.05,0x7a5f9e],// sofa seat and back
 [-1.2,1.2,.2,2.2,.48,0x8a5a33],// coffee table
 [-7.4,-1.2,-6.6,1.6,2.05,0x6b4f3a],// bookshelf
 [-7.4,-4.6,-4.6,-2.7,2.75,0x6b4f3a],// wall shelf (a deep one: easy to land on)
 [-3.8,-4.6,3.4,-3.7,3.45,0xfff3e0],// tops of the kitchen cupboards
 [-3.8,-4.6,3.4,-3.4,.95,0xd9dde6],// the counter (lower, in front of them)
 [4.2,-4.6,5.4,-3.4,2.3,0xe6ebf2],// fridge
 [5.6,1,7.2,2.6,.75,0xa0703f]];// dining table
function a2HouseGround(x,z){let g=0;for(const p of A2_PLATS)if(x>=p[0]&&x<=p[2]&&z>=p[1]&&z<=p[3])g=Math.max(g,p[4]);return g}
function a2BuildHouse(){clearCity();CITY={spawn:[0,4.6],pois:[],buildings:[],roadLines:[],footLines:[],land:[]};water.visible=false;car.visible=false;
 const W=8,D0=-5,D1=6,H=4.4;lands=[{p:[[[-W,D0],[W,D0],[W,D1],[-W,D1]]],bb:[-W,D0,W,D1]}];
 const ft=a2Tex((x,w,h)=>{x.fillStyle='#e9dcc4';x.fillRect(0,0,w,h);for(let i=0;i<4;i++)for(let j=0;j<4;j++){x.fillStyle=(i+j)%2?'#efe4cf':'#e3d4b8';x.fillRect(i*64+1,j*64+1,62,62)}});ft.wrapS=ft.wrapT=THREE.RepeatWrapping;ft.repeat.set(8,6);
 const floor=new THREE.Mesh(new THREE.PlaneGeometry(W*2,D1-D0).rotateX(-Math.PI/2),toonMat(0xffffff,{map:ft}));floor.position.set(0,.005,(D0+D1)/2);floor.receiveShadow=true;cityGroup.add(floor);
 a2Box(120,1,120,0x2a2430,0,-.52,0);
 const WC=0xf6e7d8;a2Box(W*2+1,H,.5,WC,0,H/2,D0-.25);a2Box(.5,H,D1-D0,0xf1dcc8,-W-.25,H/2,(D0+D1)/2);a2Box(.5,H,D1-D0,0xf1dcc8,W+.25,H/2,(D0+D1)/2);a2Box(W*2+1,H,.5,WC,0,H/2,D1+.25);a2Box(1.6,2.4,.1,0x8a5a33,0,1.2,D1-.02);
 for(const r of[[-W-15,D0-15,-W,D1+15],[W,D0-15,W+15,D1+15],[-W-15,D0-15,W+15,D0],[-W-15,D1,W+15,D1+15]])mallSolid(r[0],r[1],r[2],r[3],H);
 // furniture (drawn from the platform list), with a few details
 for(const p of A2_PLATS){const w=p[2]-p[0],d=p[3]-p[1];if(p[5]===0xfff3e0)continue;a2Box(w,p[4],d,p[5],(p[0]+p[2])/2,p[4]/2,(p[1]+p[3])/2)}
 a2Box(7.2,3.45-.95,.9,0xfff3e0,-.2,.95+(3.45-.95)/2,-4.15);for(let i=0;i<6;i++)a2Box(.04,.5,.02,0xc9a24a,-3.3+i*1.25,1.5,-3.68);// upper cupboards, handles
 for(let i=0;i<4;i++)a2Box(.6,.12,.6,[0xff8fc4,0x7fd4ff,0xffd36b,0x8cf5b0][i],-.7+i*.15,.54,1.7);// magazines on the table
 for(const y of[.7,1.35])a2Box(.8,.05,2.8,0x5b4330,-7,y,.2);for(let i=0;i<9;i++)a2Box(.5,.35,.12,[0xff6fa5,0x7fd4ff,0xffd36b,0x8cf5b0,0xc79bff][i%5],-7.05,.9+((i/5)|0)*.65,-.9+(i%5)*.5+((i/5)|0)*.2);
 {const rug=new THREE.Mesh(new THREE.CircleGeometry(2.2,32).rotateX(-Math.PI/2),toonMat(0xc79bff));rug.position.set(-1.6,.01,2.3);cityGroup.add(rug)}
 {const win=new THREE.Mesh(new THREE.PlaneGeometry(4,2),new THREE.MeshBasicMaterial({map:a2Tex((x,w,h)=>{const g=x.createLinearGradient(0,0,0,h);g.addColorStop(0,'#ffb36b');g.addColorStop(1,'#ff7fa8');x.fillStyle=g;x.fillRect(0,0,w,h);x.strokeStyle='#fff';x.lineWidth=10;x.strokeRect(5,5,w-10,h-10);x.beginPath();x.moveTo(w/2,0);x.lineTo(w/2,h);x.stroke()})}));win.rotation.y=-Math.PI/2;win.position.set(W-.01,2.2,3);cityGroup.add(win)}
 {const l=new THREE.PointLight(0xfff6ee,9,22,1.4);l.position.set(0,3.8,1);cityGroup.add(l)}
 her.position.set(0,0,4.6);her.visible=true;driving=false;camDist=Math.min(camDist,4.6)}
// ---- the bright cartoony look (from the moment she turns into Tiger to the end of the night) ----
function a2PopInit(){if(A2.popPass)return;A2.popPass=new ShaderPass({uniforms:{tDiffuse:{value:null},uAmt:{value:1}},vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`uniform sampler2D tDiffuse;uniform float uAmt;varying vec2 vUv;
void main(){vec4 c0=texture2D(tDiffuse,vUv);vec3 c=c0.rgb;float l=dot(c,vec3(.299,.587,.114));
 c=mix(vec3(l),c,1.+.6*uAmt);c=(c-.5)*(1.+.14*uAmt)+.5;c+=vec3(.025,.015,.05)*uAmt*(1.-l);
 c=pow(clamp(c,0.,1.),vec3(1.-.14*uAmt));vec3 q=floor(c*6.+.5)/6.;c=mix(c,q,.18*uAmt);
 vec2 d=vUv-.5;c*=1.-.12*uAmt*dot(d,d)*2.;gl_FragColor=vec4(c,c0.a);}`});A2.popPass.enabled=false;composer.addPass(A2.popPass)}
function a2Pop(on){if(A2.pop===on)return;A2.pop=on;try{a2PopInit();A2.popPass.enabled=on;if(on){if(A2.look0==null)A2.look0=LOOK.on;LOOK.on=true;LOOK.pass.enabled=true}
  else if(A2.look0!=null){LOOK.on=A2.look0;LOOK.pass.enabled=A2.look0;A2.look0=null}skyApply()}catch(e){dbgNote('bright look',e)}}
{const _sa=skyApply;skyApply=function(){_sa();if(!A2.pop||!sun)return;try{renderer.toneMappingExposure*=1.12;hemiL.intensity*=1.25;if(bloom)bloom.strength=Math.max(bloom.strength,.35)}catch(e){}}}
// ---- Tiger ----
function a2TigerMake(){if(A2.tiger)return A2.tiger;const t=a2Clone('tiger');if(!t)return null;const g=new THREE.Group();g.add(t);t.scale.setScalar(1.2);
 // keep her a cool grey under warm room light: a touch bluer, and a little self-lit
 t.traverse(o=>{if(o.isMesh&&o.material&&o.material.color){o.material=o.material.clone();o.material.color.multiply(new THREE.Color(.9,.95,1.1));o.material.emissive=o.material.color.clone().multiplyScalar(.12)}});
 const P={head:a2Part(t,'tg_head'),tail:[a2Part(t,'tg_tail1'),a2Part(t,'tg_tail2'),a2Part(t,'tg_tail3')],legs:['tg_leg_l','tg_leg_r'].map(n=>a2Part(t,n)),arms:['tg_arm_l','tg_arm_r'].map(n=>a2Part(t,n)),body:a2Part(t,'tg_body'),inner:t};
 g.userData.P=P;g.visible=false;scene.add(g);A2.tiger=g;return g}
function a2TigerSet(on){const g=a2TigerMake();if(!g){if(on)dbgNote('tiger','the Blender kit is not loaded');return}A2.tigerOn=on;g.visible=on;her.visible=!on;
 if(on){A2.camD=camDist;camDist=Math.min(camDist,4.2)}else if(A2.camD){camDist=A2.camD;A2.camD=null}}
function a2TigerTick(dt,t){const g=A2.tiger;if(!g||!A2.tigerOn)return;const P=her.position,u=g.userData.P;her.visible=false;g.visible=!SC.on||A2.tigerScene;
 g.position.copy(P);g.rotation.y=ps.face;const sp=ps.speed;A2.ph+=dt*(2+sp*2.3);const air=!ps.ground,k=Math.min(1,sp/3);
 // two little legs and two little arms: a waddle on the ground, arms up in the air
 u.legs.forEach((l,i)=>{if(!l)return;l.rotation.x=air?(i?-.5:.35):Math.sin(A2.ph+i*Math.PI)*.75*k});
 u.arms.forEach((a,i)=>{if(!a)return;const s=i?1:-1;a.rotation.x=A2.carry?-1.35:air?-2.4:-Math.sin(A2.ph+i*Math.PI)*.6*k;a.rotation.y=0;a.rotation.z=air?s*.3:s*(.08+.05*Math.sin(t*2))});
 if(u.inner)u.inner.rotation.z=Math.sin(A2.ph)*.07*k;
 u.tail.forEach((s,i)=>{if(s){s.rotation.x=(air?-.3:0)+Math.sin(t*3+i*.7)*.12;s.rotation.y=Math.sin(t*2.4+i*.9)*(.25+i*.12)}});
 if(u.head){u.head.rotation.x=Math.sin(A2.ph*2)*.05*k;u.head.rotation.y=Math.sin(t*.7)*.15*(1-k)}
 if(u.inner)u.inner.position.y=Math.abs(Math.sin(A2.ph))*.05*k;
 // a cat is quicker than a person
 if(!SC.lock&&!dlg&&sp>.3){const nx=P.x+Math.sin(ps.face)*sp*dt*.3,nz=P.z+Math.cos(ps.face)*sp*dt*.3;if(walkable(nx,nz)&&!inBuilding(nx,nz,.3)&&groundAt(nx,nz)-P.y<=.8){P.x=nx;P.z=nz}}
 // the present rides on her back
 if(A2.present&&A2.carry){A2.present.position.set(P.x+Math.sin(ps.face)*.32,P.y+.42,P.z+Math.cos(ps.face)*.32);A2.present.rotation.y=ps.face}}
{const _j=jump;jump=function(){if(A2.tigerOn&&!dlg&&!SC.lock&&ps.ground&&!driving){ps.vy=9.4;ps.ground=false;sfx('boing');return}_j()}}
{const _pt=poseTick;poseTick=function(dt,t){_pt(dt,t);try{a2TigerTick(dt,t)}catch(e){dbgNote('tiger',e)}}}
// everything of ours goes when a mission stops
function a2Cleanup(){if(A2.tigerOn)a2TigerSet(false);if(A2.tiger)A2.tiger.visible=false;her.visible=true;A2.carry=false;A2.kites=[];A2.cups=[];A2.present=null;A2.hoov=null;A2.beams=[];
 for(const h of A2.hail){try{h.g.parent&&h.g.parent.remove(h.g);h.s.parent&&h.s.parent.remove(h.s)}catch(e){}}A2.hail=[]}
{const _ms=mqStop;mqStop=function(k){try{a2Cleanup()}catch(e){dbgNote('anniversary stop',e)}_ms(k)}}
// ================= Kite Beach =================
function a2KitesBuild(){const P=[[-12,-5,1.25],[-6,2,1.9],[0,7.5,1.3],[5,-1,2.15],[10,5,1.4],[15,9,2],[-15,4,1.95],[19,-4,1.3]];A2.kites=[];
 P.forEach(([x,z,h],i)=>{const g=new THREE.Group(),k=a2Clone('kite')||(()=>{const f=new THREE.Mesh(new THREE.OctahedronGeometry(.6,0),toonMat(0xff4f5e));f.scale.z=.15;return f})();
  k.scale.setScalar(1.6);g.add(k);const charm=new THREE.Group(),hm=new THREE.MeshBasicMaterial({color:0xff4f93});
  for(let j=0;j<14;j++){const t=j/14*6.283,hx=16*Math.pow(Math.sin(t),3)/16*.28,hy=(13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t))/16*.28;const b=new THREE.Mesh(new THREE.SphereGeometry(.06,6,5),hm);b.position.set(hx,hy,0);charm.add(b)}
  const glow=new THREE.Mesh(new THREE.SphereGeometry(.34,12,10),new THREE.MeshBasicMaterial({color:0xffc2de,transparent:true,opacity:.35,depthWrite:false}));charm.add(glow);
  const str=new THREE.Mesh(new THREE.CylinderGeometry(.008,.008,1,4),new THREE.MeshBasicMaterial({color:0xffffff}));
  mqAdd(g);mqAdd(charm);mqAdd(str);A2.kites.push({g,charm,str,x,z,h,i,ph:i*1.7,got:false,y:8+(i%3)*1.2})});}
function a2KitesTick(dt,t){const M=MS,P=her.position;let got=0;
 for(const K of A2.kites){const sx=K.x+Math.sin(t*.35+K.ph)*2.6,sz=K.z+Math.sin(t*.27+K.ph*1.3)*.8,ky=K.y+Math.sin(t*1.1+K.ph)*.5;K.g.position.set(sx,ky,sz);K.g.rotation.set(Math.sin(t*1.7+K.ph)*.15,Math.PI,Math.sin(t*1.3+K.ph)*.25);
  if(K.got){got++;K.charm.visible=false;K.str.visible=false;continue}
  const cy=K.h+Math.sin(t*2+K.ph)*.12;K.charm.position.set(sx,cy,sz);K.charm.rotation.y=t*2;const L=ky-1.2-cy;K.str.scale.y=Math.max(.1,L);K.str.position.set(sx,cy+L/2,sz);
  const dh=Math.hypot(P.x-sx,P.z-sz),dy=cy-(P.y+1.05);if(dh<1.05&&Math.abs(dy)<.72){K.got=true;got++;M.a2n=(M.a2n||0)+1;chime('heart');_a2.v.set(sx,cy,sz);splash(_a2.v,12,0xff6fa5,1.1);
   scCap('Moomoo',A2_TXT.beach[Math.min(M.a2n,A2_TXT.beach.length)-1],3.6)}
  else if(dh<1.4&&dy>.72&&ps.ground)cbTip('jumpk','Jump for that one!',4)}
 return got}
function a2WaveTick(dt,P){const W=A2.wave;if(!W)return;W.t+=dt;const k=W.t%W.period;let f=12;if(k>3.4&&k<5.2)f=12-6.8*Math.sin((k-3.4)/1.8*Math.PI/2);else if(k>=5.2&&k<7.2)f=5.2+6.8*((k-5.2)/2);if(k<.1)W.hit=false;
 W.front=f;W.foam.position.z=f;W.sheet.scale.z=Math.max(.01,12-f);W.sheet.position.z=(f+12)/2;W.foam.material.opacity=f<11.9?.95:.35;
 if(k>2.4&&k<3.4)cbTip('wave','A wave is coming!',7);
 if(!W.hit&&k>3.4&&k<5.6&&P.z>f+.2&&ps.ground&&!SC.lock){W.hit=true;sfx('spill');_a2.v.set(P.x,.3,P.z);splash(_a2.v,16,0x8fe3f0,1.3);ps.vy=4.6;ps.ground=false;CB.kb={x:0,z:-6,t:.45};
  toast(['Splash! Soaked.','The sea says hi.','Wet socks. Again.'][(W.t/W.period|0)%3])}}
// ================= Mama's house: Tiger =================
function a2HouseThings(){const M=MS;A2.cups=[];const cupAt=(x,y,z,c)=>{const g=new THREE.Group(),b=new THREE.Mesh(new THREE.CylinderGeometry(.11,.08,.22,12),toonMat(c));b.position.y=.11;g.add(b);
  const h=new THREE.Mesh(new THREE.TorusGeometry(.06,.018,6,12),toonMat(c));h.position.set(.13,.12,0);g.add(h);g.position.set(x,y,z);mqAdd(g);A2.cups.push({g,x,z,y,down:false,vy:0})};
 cupAt(-7,2.05,1.2,0xff6fa5);cupAt(-5.4,2.75,-3.4,0x7fd4ff);cupAt(4.8,2.3,-4,0xffd36b);
 // fish treats along the way up
 M.a2fish=[];for(const [x,y,z] of[[-4,1.05,3.7],[-7,2.05,-.6],[-6,2.75,-3.25],[-2.5,3.45,-4.15],[1,3.45,-4.15]]){const f=new THREE.Group(),b=new THREE.Mesh(new THREE.SphereGeometry(.12,10,8),toonMat(0xff9a5c));b.scale.set(1.6,.8,.6);f.add(b);
  const tl=new THREE.Mesh(new THREE.ConeGeometry(.1,.16,4),toonMat(0xff9a5c));tl.rotation.z=Math.PI/2;tl.position.x=-.22;f.add(tl);f.position.set(x,y+.35,z);mqAdd(f);M.a2fish.push({g:f,x,y,z,got:false})}
 // the present, on top of the cupboards
 if(!A2.present){const g=new THREE.Group(),b=new THREE.Mesh(new THREE.BoxGeometry(.5,.4,.5),toonMat(0xff4f93));b.position.y=.2;g.add(b);
  for(const r of[0,Math.PI/2]){const rb=new THREE.Mesh(new THREE.BoxGeometry(.52,.42,.08),toonMat(0xffd36b));rb.position.y=.2;rb.rotation.y=r;g.add(rb)}
  for(const s of[-1,1]){const bow=new THREE.Mesh(new THREE.TorusGeometry(.09,.03,6,12),toonMat(0xffd36b));bow.position.set(s*.08,.45,0);bow.rotation.y=Math.PI/2;g.add(bow)}
  A2.present=g;mqAdd(g,false)}
 A2.present.position.set(2.6,3.45,-4.15);A2.carry=false;
 // the robot hoover, out on the floor
 if(typeof hstHooverMesh==='function'){const g=hstHooverMesh();mqAdd(g);A2.hoov={g,x:0,z:.5,ph:0,cd:0}}}
function a2HouseTick(dt,t){const M=MS,P=her.position;
 for(const c of A2.cups){if(c.down){if(c.y>0){c.vy-=18*dt;c.y=Math.max(0,c.y+c.vy*dt);c.g.position.y=c.y;c.g.rotation.z+=dt*9;if(c.y===0){sfx('thud');_a2.v.set(c.x,.1,c.z);splash(_a2.v,10,0xffffff,.9)}}continue}
  if(Math.hypot(P.x-c.x,P.z-c.z)<.55&&Math.abs(P.y-c.y)<.4){c.down=true;c.vy=2.5;c.x+=Math.sin(ps.face)*.5;c.z+=Math.cos(ps.face)*.5;c.g.position.x=c.x;c.g.position.z=c.z;M.a2cups=(M.a2cups||0)+1;
   scCap('Mama',['TIGER! My good cup!',"That was a wedding present!","…I didn't even like that one."][Math.min(2,M.a2cups-1)],2.6)}}
 for(const f of M.a2fish||[]){if(f.got)continue;f.g.rotation.y=t*2;f.g.position.y=f.y+.35+Math.sin(t*3+f.x)*.06;if(Math.hypot(P.x-f.x,P.z-f.z)<.6&&Math.abs(P.y-f.y)<.6){f.got=true;f.g.visible=false;sfx('grab');M.a2fishN=(M.a2fishN||0)+1;toast(`Fish treat ${M.a2fishN}/5`)}}
 const h=A2.hoov;if(h){h.ph+=dt*.55;h.x=Math.sin(h.ph)*5.2;h.z=.6+Math.sin(h.ph*1.7)*1.6;h.g.position.set(h.x,0,h.z);h.g.rotation.y=h.ph*3;h.cd-=dt;
  if(P.y<.3&&h.cd<=0&&Math.hypot(P.x-h.x,P.z-h.z)<.75){h.cd=1.4;sfx('boing');ps.vy=6;ps.ground=false;const a=Math.atan2(P.x-h.x,P.z-h.z);CB.kb={x:Math.sin(a)*5,z:Math.cos(a)*5,t:.35};toast(['HOOVER! Tiger hates the hoover.','Hsssss!','Not the hoover!'][(t|0)%3])}}
 if(A2.present&&!A2.carry){A2.present.rotation.y=t;if(Math.hypot(P.x-A2.present.position.x,P.z-A2.present.position.z)<.8&&P.y>3.2){A2.carry=true;chime('quest');scCap('Juju (as Tiger)',A2_TXT.tigerGot[0],2.8);
   if(MM.ready){MM.hold=null;MM.goal={x:-1,z:4.6,speed:3,stop:.3}}}}}
// ================= Edinburgh: three stops and Sir Haar =================
function a2Openness(x,z){let n=0;for(const r of[2.5,4.5,6.5])for(let i=0;i<12;i++){const a=i/12*6.283;if(navOk(x+Math.cos(a)*r,z+Math.sin(a)*r))n++}return n}
function a2EdinPlan(){const sp=CITY.spawn,P=her.position;const c=[];for(let i=0;i<300;i++){const a=Math.random()*6.283,r=10+Math.random()*60,x=P.x+Math.cos(a)*r,z=P.z+Math.sin(a)*r;if(navOk(x,z))c.push({x,z,r,o:a2Openness(x,z)})}
 c.sort((a,b)=>b.o-a.o||a.r-b.r);const arena=c[0]||{x:P.x,z:P.z};const stops=[];
 for(const q of c.slice().sort((a,b)=>a.r-b.r)){if(stops.length>=2)break;if(q.o<14)continue;if(Math.hypot(q.x-arena.x,q.z-arena.z)<18)continue;if(stops.some(s=>Math.hypot(s.x-q.x,s.z-q.z)<16))continue;if(q.r<20)continue;stops.push(q)}
 while(stops.length<2)stops.push({x:P.x+(stops.length?6:-6),z:P.z+4});stops.push(arena);A2.arena=arena;return stops}
function a2HaarSpawn(){cbInit();const A=A2.arena,g=new THREE.Group(),m=a2Clone('haar');if(m){m.position.set(0,0,0);g.add(m)}else{const c=cloudMesh();c.scale.setScalar(2.2);g.add(c)}
 const stars=new THREE.Group();for(let i=0;i<5;i++){const s=new THREE.Mesh(new THREE.OctahedronGeometry(.13,0),new THREE.MeshBasicMaterial({color:0xffd23f}));const a=i/5*6.283;s.position.set(Math.cos(a)*.9,0,Math.sin(a)*.9);stars.add(s)}stars.visible=false;mqAdd(stars,false);
 const line=new THREE.Mesh(new THREE.PlaneGeometry(1.1,1).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0xff4f5e,transparent:true,opacity:.45,depthWrite:false}));line.visible=false;mqAdd(line,false);
 mqAdd(g,false);const P=her.position;
 const B={g,m,x:A.x,z:A.z,y:6,ax:A.x,az:A.z,AR:7.5,rad:1.7,hp:12,hp0:12,stage:0,st:'enter',t:0,face:0,gone:false,stars,line,hailT:1.5,dx:0,dz:0,sw:0,
  frown:m&&a2Part(m,'hr_frown'),smile:m&&a2Part(m,'hr_smile'),brows:m&&a2Part(m,'hr_brows'),hitFn:a2HaarHit,tickFn:a2HaarTick};
 if(B.smile)B.smile.visible=false;B.face=Math.atan2(P.x-B.x,P.z-B.z);g.position.set(B.x,groundAt(B.x,B.z)+B.y,B.z);CB.boss=B;return B}
function a2HailDrop(B,x,z){const gy=groundAt(x,z),s=new THREE.Mesh(new THREE.CircleGeometry(.95,20).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0x1c2030,transparent:true,opacity:.0,depthWrite:false}));s.position.set(x,gy+.04,z);mqAdd(s,false);
 const g=a2Clone('hr_hail')||new THREE.Mesh(new THREE.IcosahedronGeometry(.16,0),toonMat(0xffffff));g.scale.setScalar(1.6);g.visible=false;mqAdd(g,false);A2.hail.push({s,g,x,z,gy,t:0,T:1.05-B.stage*.12,from:B.g.position.clone()})}
function a2HailTick(dt,P){for(const h of A2.hail.slice()){h.t+=dt;const k=h.t/h.T;h.s.material.opacity=Math.min(.55,k*.55);h.s.scale.setScalar(.5+.5*Math.min(1,k));
  if(k>.55){h.g.visible=true;const u=(k-.55)/.45;h.g.position.set(h.from.x+(h.x-h.from.x)*u,h.from.y+(h.gy-h.from.y)*u,h.from.z+(h.z-h.from.z)*u)}
  if(k>=1){_a2.v.set(h.x,h.gy+.2,h.z);splash(_a2.v,8,0xeaf4ff,1);sfx('thud');if(Math.hypot(P.x-h.x,P.z-h.z)<.95&&P.y-h.gy<1)cbHurt(h.x,h.z,6);
   h.s.parent&&h.s.parent.remove(h.s);h.g.parent&&h.g.parent.remove(h.g);A2.hail=A2.hail.filter(x=>x!==h)}}}
function a2HaarHit(who){const B=CB.boss;if(!B||B.gone||B.st==='lose')return;
 if(B.st!=='dizzy'){if(who==='her')cbTip('haarhigh',"He's too high! Wait for the swoop, then hit him while he's dizzy.",5);return}
 B.hp--;B.pulse=.25;sfx('bonk');_a2.v.set(B.x,B.g.position.y+.6,B.z);splash(_a2.v,10,0xeaf4ff,1.1);
 if(B.hp<=0){B.st='lose';B.t=0;B.stars.visible=false;return}
 const stage=B.hp<=4?2:B.hp<=8?1:0;if(stage>B.stage){B.stage=stage;B.st='angry';B.t=0;B.stars.visible=false;toast(stage===1?'Sir Haar is getting cross! More hail!':'FURIOUS cloud! Keep going!')}}
function a2HaarTick(B,dt,t,P){B.t+=dt;const gy=groundAt(B.x,B.z);let ty=3.4,sy=1,rz=0;
 const toP=Math.atan2(P.x-B.x,P.z-B.z);
 if(B.st==='enter'){B.y+=(3.4-B.y)*Math.min(1,dt*1.5);if(B.t>2.2){B.st='drift';B.t=0}}
 else if(B.st==='drift'){const a=t*.5;const tx=B.ax+Math.sin(a)*B.AR*.6,tz=B.az+Math.cos(a*1.3)*B.AR*.6;B.x+=(tx-B.x)*Math.min(1,dt*.8);B.z+=(tz-B.z)*Math.min(1,dt*.8);B.face=angLerp(B.face,toP,dt*2);
  B.y+=(ty-B.y)*Math.min(1,dt*2);B.hailT-=dt;if(B.hailT<=0){B.hailT=Math.max(.45,1.05-B.stage*.25);for(let i=0;i<1+B.stage;i++){const r=i?1.5+Math.random()*2.5:Math.random()*1.2,a=Math.random()*6.283,x=P.x+Math.cos(a)*r+Math.sin(ps.face)*ps.speed*.5,z=P.z+Math.sin(a)*r+Math.cos(ps.face)*ps.speed*.5;if(navOk(x,z))a2HailDrop(B,x,z)}}
  if(B.t>6.5-B.stage){B.st='aim';B.t=0}}
 else if(B.st==='aim'){B.y+=(1.1-B.y)*Math.min(1,dt*3);B.face=angLerp(B.face,toP,dt*6);const L=Math.min(14,Math.hypot(P.x-B.x,P.z-B.z)+4);B.dx=Math.sin(B.face);B.dz=Math.cos(B.face);B.sw=L;
  B.line.visible=true;B.line.scale.set(1,1,L);B.line.position.set(B.x+B.dx*L/2,gy+.05,B.z+B.dz*L/2);B.line.rotation.y=B.face;B.line.material.opacity=.25+.25*Math.abs(Math.sin(t*12));
  if(B.t>1.25){B.st='swoop';B.t=0;B.line.visible=false;sfx('go')}}
 else if(B.st==='swoop'){const v=12+B.stage*2,step=v*dt;const nx=B.x+B.dx*step,nz=B.z+B.dz*step;B.sw-=step;B.x=nx;B.z=nz;B.y=1.1;rz=.15;
  if(Math.hypot(P.x-B.x,P.z-B.z)<B.rad&&P.y-gy<1.6)cbHurt(B.x,B.z,9);
  if(B.sw<=0||Math.hypot(B.x-B.ax,B.z-B.az)>B.AR+4){B.st='dizzy';B.t=0;sfx('thud');CB.shake=.3;toast("He's dizzy! Hit him!")}}
 else if(B.st==='dizzy'){B.y=.9;rz=Math.sin(t*6)*.3;sy=.85;B.stars.visible=true;B.stars.position.set(B.x,gy+B.y+2.2,B.z);B.stars.rotation.y=t*4;if(B.t>3.6-B.stage*.4){B.stars.visible=false;B.st='drift';B.t=0;B.hailT=1}}
 else if(B.st==='angry'){B.y+=(3.4-B.y)*Math.min(1,dt*3);rz=Math.sin(t*30)*.08;sy=1+.1*Math.sin(t*20);if(B.t>1.2){B.st='drift';B.t=0}}
 else if(B.st==='lose'){B.y+=(4.5-B.y)*Math.min(1,dt*1.2);sy=1;if(B.frown)B.frown.visible=false;if(B.brows)B.brows.visible=false;if(B.smile)B.smile.visible=true;B.face=angLerp(B.face,toP,dt*3);
  if(B.t>1.6&&!B.gone){B.gone=true;for(const h of A2.hail){h.s.parent&&h.s.parent.remove(h.s);h.g.parent&&h.g.parent.remove(h.g)}A2.hail=[];CB.onBoss&&CB.onBoss();}}
 if(B.pulse>0){B.pulse-=dt;sy*=1-B.pulse*.8}
 B.g.position.set(B.x,gy+B.y+Math.sin(t*1.6)*.12,B.z);B.g.rotation.set(0,B.face,rz);B.g.scale.set(1/Math.sqrt(sy),sy,1/Math.sqrt(sy));
 if(B.st!=='lose')a2HailTick(dt,P);
 if(!driving&&B.y<1.5&&B.st!=='swoop'){const dx=P.x-B.x,dz=P.z-B.z,d=Math.hypot(dx,dz)||.01,m=B.rad;if(d<m){P.x=B.x+dx/d*m;P.z=B.z+dz/d*m}}}
// a photo that carries on whether she taps "Keep it" or the panel's Close
function a2Photo(caption,done){const once=scnOnce(()=>{clearInterval(iv);done()});let seen=false;const iv=setInterval(()=>{const pn=document.body.classList.contains('panel');if(pn)seen=true;else if(seen)once()},250);
 try{takePhoto(caption,once)}catch(e){once()}setTimeout(()=>{if(!seen&&!document.body.classList.contains('panel'))once()},6000)}
// ================= Mission =================
function a2Stage(n){S.got.anv2=n;save()}
{const _as=annivStart;annivStart=function(){S.got.anv2=0;S.got.anv2t=0;return _as.apply(this,arguments)}}
MISSIONS.anniv={
 mine(){return MS.on&&MS.id==='anniv'},
 need(st){return st===1?A2.BEACH:st===2?A2.HOUSE:st===3?'edinburgh_oldtown':'dubai_downtown'},
 enter(){const M=MS,st=S.got.anv2||0;M.phase='';mqHud(false);mqCard('Happy Anniversary');a2Pop(!!(st>=3||(st===2&&S.got.anv2t)));
  const need=this.need(st);
  if(LOC!==need){mqCard(['Happy Anniversary','Off to Kite Beach…',"Off to Mama's…",'Off to Edinburgh…','Home to Downtown…'][st]);const go=()=>{if(!this.mine()||LOC===need)return;if(SC.on||dlg){setTimeout(go,600);return}travel(need)};setTimeout(go,900);return}
  a2Kit(null);
  let waited=0;const go=()=>{if(!this.mine()||MS.phase)return;if((!MM.ready||!A2.kit||cine)&&waited<9){waited+=.4;setTimeout(go,400);return}cine=null;if(dlg)closeDlg();if(document.body.classList.contains('panel'))closePanel();
   try{if(st===0)this.startIntro();else if(st===1)this.startBeach();else if(st===2)this.startHouse();else if(st===3)this.startEdin();else this.startFinale()}catch(e){dbgNote('anniversary start',e)}};setTimeout(go,900)},
 // 0 ---- Downtown: the sky says it
 startIntro(){const M=MS;annivNight();M.spot=annivSpot();M.phase='intro';
  const next=()=>{if(!this.mine())return;M.phase='talk';say('Moomoo',A2_TXT.next,()=>{if(!this.mine())return;a2Stage(1);travel(A2.BEACH)},MM.root)};
  try{sceneAnnivIntro(next)}catch(e){dbgNote('anniversary intro',e);if(SC.on)scEnd();next()}},
 // 1 ---- Kite Beach
 startBeach(){const M=MS;M.phase='talk';M.a2n=0;a2KitesBuild();say('Moomoo',A2_TXT.beachHi,()=>{if(this.mine()){M.phase='beach';toast(mobile?'Catch the hearts! Tap Jump for the high ones':'Catch the hearts! Space jumps')}},MM.root)},
 beachTick(dt,t){const M=MS,P=her.position;const got=a2KitesTick(dt,t);a2WaveTick(dt,P);mqCard(`Kite Beach · catch the hearts ${got}/${A2.kites.length} · mind the waves`);
  if(got>=A2.kites.length){M.phase='talk';chime('quest');const fin=()=>{if(!this.mine())return;say('Moomoo',A2_TXT.beachEnd,()=>{if(!this.mine())return;a2Stage(2);travel(A2.HOUSE)},MM.root)};
   try{this.beachPhoto(fin)}catch(e){dbgNote('beach photo',e);fin()}}},
 beachPhoto(done){const P=her.position,face=0;const F=scnFrame(P.x,Math.min(P.z,6),Math.PI*0);const hs={sit:0,pose:null,pw:0},ms={sit:0,pose:null,pw:0},mm=scnMM();let flag={};
  const fin=scnOnce(()=>{try{scnFade(false);scEnd()}catch(e){}SC.lock=false;try{done&&done()}catch(e){dbgNote('beach scene',e)}}),bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
  const place=()=>{const h=F.pt(.45,0),m=F.pt(-.45,0);hs.pin=h;hs.face=face;her.position.x=h[0];her.position.z=h[1];ps.face=face;her.rotation.y=face;if(mm){MM.goal=null;MM.hold={x:m[0],z:m[1],face};MM.root.position.x=m[0];MM.root.position.z=m[1];MM.face=face}};
  const steps=[{dur:.45,enter(){scnFade(true)},exit(){place();scnFade(false);scnCam(F,0,1.5,-3.6,0,2.4,8,true)}},
   {dur:4.2,enter(){scnPose(hs,{SP:[-.1,1,0],NK:[-.15,1,.05]});if(mm)scnPose(ms,{LA:[.8,-.15,-.1],LF:[.9,-.1,.25]});scCap('Moomoo','Look at them all up there.',2.2)},tick(k,dt,sec){scnCam(F,.6*k,1.5,-3.6+.4*k,0,2.6+k,8);if(sec>2.3&&!flag.a){flag.a=1;scCap('Juju','Every single one was us.',1.8)}}},
   {enter(){scnCam(F,0,1.3,3.2,0,1.2,0,true);scCap('Moomoo','Kite Beach. Smile.',2.2);hs.ph=0;const nx=()=>{if(hs.ph<2){hs.ph=2;scNext()}};try{takePhoto('Kite Beach',nx)}catch(e){nx()}},
    tick(){scnCam(F,0,1.3,3.2,0,1.2,0);const pn=document.body.classList.contains('panel');if(hs.ph===0&&pn)hs.ph=1;else if(hs.ph===1&&!pn){hs.ph=2;scNext()}}}];
  try{hbInit();scStart();ACT.her=scnActor(hs,true);ACT.mm=scnActor(ms,false);scPlay(scnSteps('beach scene',steps,bail),fin,()=>{if(document.body.classList.contains('panel'))closePanel();photoReq=null})}catch(e){dbgNote('beach scene',e);fin()}},
 // 2 ---- Mama's house: Tiger
 startHouse(){const M=MS;M.phase='talk';M.a2fishN=0;M.a2cups=0;a2HouseThings();if(MM.ready){MM.goal=null;MM.hold={x:-1,z:4.6,face:Math.PI}}
  if(S.got.anv2t){this.startTiger(true);return}
  const lines=A2_TXT.mamaHi.slice(),step=()=>{if(!this.mine())return;const l=lines.shift();if(l)say(l[0],[l[1]],step);else say('Moomoo',A2_TXT.moomooIdea,()=>this.transform(),MM.root)};step()},
 transform(){const M=MS;if(!this.mine())return;M.phase='talk';const P=her.position,F=scnFrame(P.x,P.z,ps.face);let flag={};
  const fin=scnOnce(()=>{A2.tigerScene=false;try{scnFade(false);scEnd()}catch(e){}SC.lock=false;this.startTiger(false)}),bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
  const swirl=(n,col)=>{for(let i=0;i<n;i++){const a=Math.random()*6.283;_a2.v.set(P.x+Math.cos(a)*.6,P.y+.3+Math.random()*1.4,P.z+Math.sin(a)*.6);splash(_a2.v,3,col,.8)}};
  const steps=[{dur:2.2,enter(){scnCam(F,1.4,1.4,2.6,0,1.1,0,true);scCap('Moomoo','Three… two… one…',2)},tick(k){scnCam(F,1.4-.6*k,1.4,2.6-.8*k,0,1.1,0);if(Math.random()<.5)swirl(1,[0xffd36b,0xff6fa5,0xc79bff][(Math.random()*3)|0])}},
   {dur:1.4,enter(){sfx('go');for(let i=0;i<5;i++)setTimeout(()=>swirl(6,0xffffff),i*120);chime('quest')},tick(k){scnCam(F,.8,1.4,1.8,0,1,0);if(k>.5&&!flag.s){flag.s=1;A2.tigerScene=true;a2TigerSet(true);a2Pop(true);S.got.anv2t=1;save()}}},
   {dur:3,enter(){scnCam(F,.6,.7,1.7,0,.55,0,true);scCap('Tiger',A2_TXT.tigerGo[0],1.4)},tick(k,dt,sec){scnCam(F,.6+.4*k,.7+.4*k,1.7+.6*k,0,.55,0);if(sec>1.4&&!flag.b){flag.b=1;scCap(null,A2_TXT.tigerGo[1],1.6)}}}];
  try{scStart();scPlay(scnSteps('tiger scene',steps,bail),fin,()=>{})}catch(e){dbgNote('tiger scene',e);fin()}},
 startTiger(resumed){const M=MS;if(!this.mine())return;if(!A2.tigerOn)a2TigerSet(true);a2Pop(true);M.phase='talk';
  say('Moomoo',resumed?['Tiger! Get the present. It is on top of the cupboards.']:A2_TXT.tigerTips,()=>{if(this.mine()){M.phase='tiger';mqGoal(2.6,-4.15,'Present',true)}},MM.root)},
 tigerTick(dt,t){const M=MS,P=her.position;a2HouseTick(dt,t);
  if(!A2.carry)mqCard(`Climb up to the present · fish ${M.a2fishN||0}/5 · cups ${M.a2cups||0}/3`);
  else{mqCard('Bring the present down to Moomoo');if(markers[0])markers[0].position.set(MM.ready?MM.root.position.x:-1,0,MM.ready?MM.root.position.z:4.6);else mqGoal(-1,4.6,'Moomoo',true);
   const R=MM.ready?MM.root.position:{x:-1,z:4.6};if(Math.hypot(P.x-R.x,P.z-R.z)<1.6&&P.y<.3){M.phase='talk';mqNoGoal();this.unTiger()}}},
 unTiger(){const M=MS;const P=her.position,F=scnFrame(P.x,P.z,ps.face);let flag={};
  const fin=scnOnce(()=>{try{scnFade(false);scEnd()}catch(e){}SC.lock=false;if(!this.mine())return;
    say('Moomoo',A2_TXT.tigerBack,()=>say('Moomoo',A2_TXT.present,()=>{if(!this.mine())return;S.got.anv2t=0;a2Stage(3);travel('edinburgh_oldtown')},MM.root),MM.root)}),bail=()=>setTimeout(()=>{if(SC.steps)scSkip();else fin()},0);
  const steps=[{dur:1.6,enter(){A2.tigerScene=true;scnCam(F,1.6,1.2,2.4,0,.6,0,true);scCap('Tiger','Mrrrp.',1.2);sfx('grab')},tick(k){if(Math.random()<.4){_a2.v.set(P.x+(Math.random()-.5),P.y+Math.random()*1.4,P.z+(Math.random()-.5));splash(_a2.v,2,0xffd36b,.7)}}},
   {dur:1.2,enter(){chime('quest')},tick(k){if(k>.4&&!flag.s){flag.s=1;A2.carry=false;a2TigerSet(false);A2.tigerScene=false;if(A2.present){A2.present.position.set(P.x+Math.sin(ps.face)*.7,0,P.z+Math.cos(ps.face)*.7)}}}},
   {dur:3.2,enter(){scnCam(F,1.6,1.6,3.2,0,1.2,0,true);scCap('Moomoo','Welcome back.',2);if(A2.present){A2.present.visible=true}},tick(k){if(k>.6&&A2.present&&!flag.o){flag.o=1;_a2.v.copy(A2.present.position);_a2.v.y+=.5;splash(_a2.v,16,0xff6fa5,1.3);A2.present.visible=false;sfx('pop')}}}];
  try{scStart();scPlay(scnSteps('tiger back',steps,bail),fin,()=>{if(A2.tigerOn)a2TigerSet(false)})}catch(e){dbgNote('tiger back',e);a2TigerSet(false);fin()}},
 // 3 ---- Edinburgh: three memory stops, then Sir Haar
 startEdin(){const M=MS;M.phase='talk';a2Pop(true);M.a2stops=a2EdinPlan();M.a2si=0;
  say('Moomoo',A2_TXT.edinHi,()=>{if(!this.mine())return;M.phase='walk';const s=M.a2stops[0];mqGoal(s.x,s.z,'Our place')},MM.root)},
 walkTick(dt,t){const M=MS,P=her.position,s=M.a2stops[M.a2si];mqCard(`Edinburgh · our places ${M.a2si}/${M.a2stops.length}`);
  if(s&&Math.hypot(P.x-s.x,P.z-s.z)<2.6&&!driving){chime('heart');_a2.v.set(s.x,1.4,s.z);splash(_a2.v,14,0xff6fa5,1.2);const line=A2_TXT.edin[M.a2si]||'';M.a2si++;M.phase='talk';mqNoGoal();
   say('Moomoo',[line],()=>{if(!this.mine())return;if(M.a2si<M.a2stops.length){M.phase='walk';const n=M.a2stops[M.a2si];mqGoal(n.x,n.z,'Our place')}else this.startHaar()},MM.root)}},
 startHaar(){const M=MS;M.phase='talk';const B=a2HaarSpawn();B.st='enter';B.t=0;cbStart();mqHud('boss');$('mbn').textContent='Sir Haar';$('mhb').style.width='100%';
  const lines=A2_TXT.haarIn.slice(),step=()=>{if(!this.mine())return;const l=lines.shift();if(l)say(l[0],[l[1]],step,B.g);else say('Moomoo',A2_TXT.haarTips,()=>{if(this.mine()){M.phase='boss';cbLives()}},MM.root)};
  setTimeout(step,1200);
  CB.onKO=()=>{M.phase='talk';say('Moomoo',["Breathe. He's just weather.",'Shadows mean hail. Swoop means chance.'],()=>{if(!this.mine())return;const B=CB.boss;if(B){B.hp=Math.max(B.hp,B.hp0-B.stage*4);B.st='drift';B.t=0}cbLives();M.phase='boss'},MM.root)};
  CB.onBoss=()=>{M.phase='talk';mqHud(false);mqCard('Edinburgh · Sir Haar is a nice cloud now');for(const h of A2.hail){h.s.parent&&h.s.parent.remove(h.s);h.g.parent&&h.g.parent.remove(h.g)}A2.hail=[];
   const lines=A2_TXT.haarWin.slice(),step=()=>{if(!this.mine())return;const l=lines.shift();if(l)say(l[0],[l[1]],step,l[0]==='Moomoo'?MM.root:(CB.boss&&CB.boss.g));else this.edinPhoto()};step()}},
 bossTick(dt,t){const B=CB.boss;if(!B)return;$('mhb').style.width=Math.max(0,B.hp/B.hp0*100)+'%';
  mqCard(B.st==='dizzy'?"He's dizzy! Hit him!":B.st==='aim'?'He is going to swoop! Step out of the red line':B.st==='swoop'?'Swoop!':'Stay out of the shadows · wait for the swoop')},
 edinPhoto(){const done=()=>{if(!this.mine())return;cbStop();if(CB.boss&&CB.boss.g)CB.boss.g.visible=false;say('Moomoo',A2_TXT.home,()=>{if(!this.mine())return;a2Stage(4);travel('dubai_downtown')},MM.root)};
  a2Photo('Edinburgh, together',done)},
 // 4 ---- Downtown: the rocket ride, the embrace and kiss, her fireworks, the end cards
 startFinale(){const M=MS;annivNight();a2Pop(true);M.spot=annivSpot();M.phase='fly';mqNoGoal();
  const after=()=>{if(!this.mine())return;M.phase='talk';say('Moomoo',["That's my girl.",'Now come here.'],()=>this.startDance(),MM.root)};
  say('Moomoo',['Remember the present?','Hold on tight.'],()=>{if(!this.mine())return;try{scnFade(true);setTimeout(()=>{if(!this.mine())return;try{rkStart(after)}catch(e){dbgNote('rocket',e);rkStop();after()}scnFade(false)},460)}catch(e){dbgNote('rocket',e);after()}},MM.root)},
 startDance(){const M=MS,s=M.spot;M.phase='dance';mqGoal(s.x,s.z,'Moomoo');mqCard('Go to Moomoo');if(MM.ready)MM.goal={x:s.x,z:s.z,speed:3.4,stop:.4}},
 startLaunch(){const M=MS;if(!this.mine())return;M.phase='launch';M.t7=null;FW.shots=0;FW.free=true;mqNoGoal();toast(mobile?'Your turn. Tap Boom!':'Your turn. Press F!')},
 win(){S.got.anniv=new Date().getFullYear();S.got.anv2=0;S.got.anv2t=0;save();a2Pop(false);mqWin()},
 tick(dt,t){const M=MS,P=her.position;
  if(M.phase==='beach')this.beachTick(dt,t);
  else if(M.phase==='tiger')this.tigerTick(dt,t);
  else if(M.phase==='walk')this.walkTick(dt,t);
  else if(M.phase==='boss')this.bossTick(dt,t);
  else if(M.phase==='fly')rkTick(dt,t);
  else if(M.phase==='dance'){const s=M.spot;if(Math.hypot(P.x-s.x,P.z-s.z)<2.1&&!driving){M.phase='talk';mqNoGoal();MM.goal=null;try{sceneAnnivDance(()=>this.startLaunch())}catch(e){dbgNote('dance',e);if(SC.on)scEnd();this.startLaunch()}}}
  else if(M.phase==='launch'){mqCard(`Light the sky (${mobile?'Boom':'F'}) · ${Math.min(FW.shots,7)}/7`);if(FW.shots>=7&&M.t7==null)M.t7=0;if(M.t7!=null)M.t7+=dt;
   // the end cards start once she pauses, or 3.5 s after the 7th firework even if she keeps tapping
   if(FW.shots>=7&&(FW.cool<-1.6||M.t7>3.5)){M.phase='talk';try{sceneAnnivTrailer(()=>this.win())}catch(e){dbgNote('trailer',e);if(SC.on)scEnd();this.win()}}}}};
// the kite-beach waves and the tiger also run while a line of dialogue is up (the mission tick pauses for dialogue)
{const _pf=placesFrame;placesFrame=function(dt){_pf(dt);try{if(MS.on&&MS.id==='anniv'&&LOC===A2.BEACH&&A2.kites.length&&!SC.on){a2KitesTick(0,clock.elapsedTime)}}catch(e){dbgNote('kites',e)}}}
