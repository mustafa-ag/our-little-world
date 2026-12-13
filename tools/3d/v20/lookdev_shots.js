// test helper (not part of the game build): the before/after cameras for Silicon Oasis. In the ?dbg page console:
//   fetch('<raw url of this file>').then(r=>r.text()).then(eval)   then SHOT('start'|'so2'|'street'|'cafe'|'night'|'wide')
window.SHOT=function(k){return __ev(`(()=>{const k=${JSON.stringify(k)};const P=her.position;let x,z;
 for(let i=0;i<12&&dlg;i++)dlgNext();
 if(night&&k!=='night')setNight(false);if(k==='night'&&!night)setNight(true);
 if(k==='start'){[x,z]=CITY.spawn;faceSpawn();pitch=.22;camDist=4.6}
 if(k==='so2'||k==='night'){[x,z]=toWorld(CR,6,SO2D/2+12);yaw=CR.rot;ps.face=CR.rot+Math.PI;pitch=.32;camDist=15}
 if(k==='wide'){[x,z]=toWorld(CR,-3,SO2D/2+30);yaw=CR.rot-.5;ps.face=yaw+Math.PI;pitch=-.12;camDist=9}
 if(k==='street'){let b=null;for(const r of CITY.roadLines){if(r.w<10)continue;for(let i=0;i<r.p.length-1;i++){const a=r.p[i],q=r.p[i+1],d=Math.hypot(a[0]-CITY.spawn[0],a[1]-CITY.spawn[1]);if(!b||d<b.d)b={d,a,q,w:r.w}}}
  const dx=b.q[0]-b.a[0],dz=b.q[1]-b.a[1],L=Math.hypot(dx,dz);x=b.a[0]+dx/L*4+dz/L*(b.w/2+1.5);z=b.a[1]+dz/L*4-dx/L*(b.w/2+1.5);yaw=Math.atan2(-dx,-dz);ps.face=yaw+Math.PI;pitch=.12;camDist=7}
 if(k==='cafe'){const c=CR.cafe;[x,z]=toWorld(c,3.5,17);yaw=Math.atan2(x-c.x,z-c.z);ps.face=yaw+Math.PI;pitch=.2;camDist=7}
 if(k==='villa'){[x,z]=toWorld(CR,-40,SO2D/2+20);yaw=CR.rot+1.2;ps.face=yaw+Math.PI;pitch=.1;camDist=6}
 P.set(x,groundAt(x,z),z);her.rotation.y=ps.face;ps.speed=0;
 // snap the camera (no easing) so both builds get the same frame
 const t=new THREE.Vector3(x,P.y+1.45,z);camera.position.set(t.x+Math.sin(yaw)*Math.cos(pitch)*camDist,t.y+Math.sin(pitch)*camDist+.3,t.z+Math.cos(yaw)*Math.cos(pitch)*camDist);camera.lookAt(t);
 return [x,z,yaw,FN.on,!!dlg]})()`)};
{const st=document.getElementById('lpcss')||document.createElement('style');st.id='lpcss';st.textContent='body>*:not(canvas):not(script):not(style){visibility:hidden!important}#tags *,#dlg *{visibility:hidden!important}';document.head.appendChild(st)}
'shots ready'
