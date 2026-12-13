// test helper (not part of the game build): same-camera views of Silicon Oasis for the kit look. In the ?dbg page:
//   eval(<this file>)  then KSHOT('start'|'so2'|'cafe'|'villas'|'above'|'night'|'street')
window.KSHOT=function(k){return __ev(`(()=>{const k=${JSON.stringify(k)};const P=her.position;let x,z;
 for(let i=0;i<12&&dlg;i++)dlgNext();
 if(night&&k!=='night')setNight(false);if(k==='night'&&!night)setNight(true);
 if(k==='start'||k==='night'){[x,z]=CITY.spawn;faceSpawn();pitch=.22;camDist=4.6}
 if(k==='so2'){[x,z]=toWorld(CR,6,SO2D/2+12);yaw=CR.rot;ps.face=CR.rot+Math.PI;pitch=.32;camDist=15}
 if(k==='street'){[x,z]=toWorld(CR,-3,SO2D/2+30);yaw=CR.rot-.5;ps.face=yaw+Math.PI;pitch=-.05;camDist=9}
 if(k==='cafe'){const c=CR.cafe;[x,z]=toWorld(c,3.5,17);yaw=Math.atan2(x-c.x,z-c.z);ps.face=yaw+Math.PI;pitch=.2;camDist=9}
 if(k==='villas'){x=-118;z=-28;yaw=-2.3;ps.face=yaw+Math.PI;pitch=.25;camDist=10}
 if(k==='above'){[x,z]=CITY.spawn;yaw=CR.rot+.6;ps.face=yaw+Math.PI;pitch=.75;camDist=95}
 P.set(x,groundAt(x,z),z);her.rotation.y=ps.face;ps.speed=0;
 const t=new THREE.Vector3(x,P.y+1.45,z);camera.position.set(t.x+Math.sin(yaw)*Math.cos(pitch)*camDist,t.y+Math.sin(pitch)*camDist+.3,t.z+Math.cos(yaw)*Math.cos(pitch)*camDist);camera.lookAt(t);
 return [x,z,yaw,FN.on,!!dlg]})()`)};
{const st=document.getElementById('kscss')||document.createElement('style');st.id='kscss';st.textContent='body>*:not(canvas):not(script):not(style){visibility:hidden!important}#tags *,#dlg *{visibility:hidden!important}';document.head.appendChild(st)}
'kshots ready'
