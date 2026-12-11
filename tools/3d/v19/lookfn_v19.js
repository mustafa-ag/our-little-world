// ---------- v19 Look: a third look (shown in the Menu as "Cartoon"; the older cel look is shown as "Bright") ----------
// Soft 3D shading (characters keep their normal materials: no flat cel bands, no ink), the flat hand-drawn ground,
// a brighter warm sun with a strong sky-blue fill, glow (bloom) on bright things, less haze, and a punchy grade.
// Menu → Look cycles Bright (old cel look) → Cartoon (this one) → Realistic. Saved per device in localStorage 'olw3d_fn'.
const FN={on:false,pass:null,world:false,bloom0:null};
function fnInit(){if(FN.pass)return;FN.pass=new ShaderPass({uniforms:{tDiffuse:{value:null},uAmt:{value:1}},vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`uniform sampler2D tDiffuse;uniform float uAmt;varying vec2 vUv;
void main(){vec4 c0=texture2D(tDiffuse,vUv);vec3 c=c0.rgb;float l=dot(c,vec3(.299,.587,.114));
 c=mix(vec3(l),c,1.+.42*uAmt);                       // richer colour
 c=(c-.5)*(1.+.08*uAmt)+.5;                           // a little contrast
 c+=vec3(-.01,.0,.035)*uAmt*(1.-l)*(1.-l);            // cool, clean shadows
 c+=vec3(.03,.015,-.01)*uAmt*l*l;                     // warm highlights
 c=pow(clamp(c,0.,1.),vec3(1.-.08*uAmt));
 vec2 d=vUv-.5;c*=1.-.07*uAmt*dot(d,d)*2.;gl_FragColor=vec4(c,c0.a);}`});FN.pass.enabled=false;composer.addPass(FN.pass)}
function fnSet(on,keep){FN.on=on;try{localStorage.setItem('olw3d_fn',on?'1':'0')}catch(e){}
 try{fnInit();FN.pass.enabled=on;if(on){LOOK.on=false;LOOK.pass.enabled=false;if(FN.bloom0==null)FN.bloom0=bloom.enabled;bloom.enabled=true}
  else{if(FN.bloom0!=null){bloom.enabled=FN.bloom0;FN.bloom0=null}if(FN.world){try{lookWorld(false)}catch(e){}FN.world=false;LOOK.world=null}}
  if(typeof A2!=='undefined'&&A2.pop&&A2.popPass){A2.popPass.enabled=!on}
  skyApply()}catch(e){dbgNote('bright look',e)}}
// light and colour on top of each region's preset
{const _sa=skyApply;skyApply=function(){_sa();if(!FN.on||!sun)return;try{
  if(!night){renderer.toneMappingExposure*=1.1;hemiL.intensity=Math.max(.95,hemiL.intensity*1.7);sun.intensity*=1.08;scene.fog.density*=.45;SKYU.uFogQ.value.w*=.5;bloom.strength=.38;bloom.threshold=.82}
  else{hemiL.intensity*=1.6;bloom.strength=.5}
  if(SKY.grade){const g=SKY.grade.uniforms;g.uSat.value*=1.12;g.uVig.value*=.4}}catch(e){dbgNote('bright sky',e)}}}
// keep it that way every frame: flat drawn ground on, cel characters off
{const _lt=lookTick;lookTick=function(){if(!FN.on)return _lt();LOOK.on=false;LOOK.pass.enabled=false;
  if(MATS&&!FN.world){try{lookWorld(true);FN.world=true;LOOK.world=false}catch(e){dbgNote('bright ground',e)}}
  if(her)lookChars(false)}}
// the anniversary's bright look steps aside when this one is on (it is already bright)
{const _ap=a2Pop;a2Pop=function(on){if(FN.on){A2.pop=on;return}_ap(on)}}
function lookMenu(wrap){// names: the new soft look is called "Cartoon", the older outlined cel look is called "Bright" (his choice)
 const cur=FN.on?'Cartoon':LOOK.on?'Bright':'Realistic',next=FN.on?'Realistic':LOOK.on?'Cartoon':'Bright';
 btn(wrap,'Look: '+cur,'Tap for the '+next+' look'+(next==='Cartoon'?' (new, beta)':''),true,()=>{if(FN.on){fnSet(false);lookSet(false)}else if(LOOK.on)fnSet(true);else{fnSet(false);lookSet(true)}openMenu()})}
{let p='0';try{p=localStorage.getItem('olw3d_fn')||'0'}catch(e){}if(p==='1')setTimeout(()=>fnSet(true),0)}
