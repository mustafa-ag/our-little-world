// ---------- v20 core: each place's own Cartoon model (Menu → Look = Cartoon) ----------
// A place registers itself once:  fnPlace('dubai_downtown',{url:'models/downtown_fn.glb', hide(obj){return true}, put(model){…}, undo(){…}})
//  - url: a Blender-built GLB in GAME coordinates (added to cityGroup at the origin, unrotated, unless put() moves it).
//  - hide(obj): which cityGroup children to hide (checked when the model arrives and again 2.5 s later) to hide
//    while the cartoon model is in. Default: none. Objects are hidden (visible=false), never removed, so switching back
//    to Bright / Realistic just shows them again. Collision (blds), groundAt, lands and missions are untouched.
//  - put(model): optional extra work once the model is in (lights, sky tweaks, animating parts). undo(): reverse it.
// Mission things (MS.objs), people and anything added after the build are never hidden.
const FNP={reg:{},cache:{},loading:{},root:null,hidden:[],loc:null};
function fnPlace(loc,o){FNP.reg[loc]=o}
function fnPlaceUndo(){const o=FNP.reg[FNP.loc];if(FNP.root){FNP.root.parent&&FNP.root.parent.remove(FNP.root);try{o&&o.undo&&o.undo(FNP.root)}catch(e){dbgNote('cartoon undo',e)}}
 for(const c of FNP.hidden)c.visible=true;FNP.root=null;FNP.hidden=[];FNP.loc=null}
function fnPlaceApply(){fnPlaceUndo();const o=FNP.reg[LOC];if(!o||typeof FN==='undefined'||!FN.on)return;const loc=LOC;
 const go=g=>{if(LOC!==loc||!FN.on||FNP.root)return;const m=g.clone(true);
   m.traverse(c=>{c.userData.keepGeo=true;if(c.isMesh){c.castShadow=c.userData.noShadow?false:true;c.receiveShadow=true}});
   FNP.hidden=[];cityGroup.add(m);FNP.root=m;FNP.loc=loc;fnPlaceHide(o);setTimeout(()=>{if(FNP.root===m)fnPlaceHide(o)},2500);// again, for sets that load late
   try{o.put&&o.put(m)}catch(e){dbgNote('cartoon '+loc,e)}};
 if(FNP.cache[o.url])return go(FNP.cache[o.url]);
 if(FNP.loading[o.url])return;FNP.loading[o.url]=1;
 gl.load(o.url,g=>{FNP.loading[o.url]=0;FNP.cache[o.url]=g.scene;go(g.scene)},undefined,e=>{FNP.loading[o.url]=0;console.warn('cartoon',loc,e);dbgNote('cartoon '+loc,e)})}
// hide the place's own objects that o.hide() picks (never mission things, people, or the cartoon model itself)
function fnPlaceHide(o){if(!o.hide)return;const keep=new Set(MS&&MS.objs?MS.objs:[]);if(typeof people!=='undefined')for(const p of people)keep.add(p);
 for(const c of cityGroup.children){if(c===FNP.root||keep.has(c)||!c.visible)continue;let h=false;try{h=o.hide(c)}catch(e){}if(h){c.visible=false;FNP.hidden.push(c)}}}
// a new place clears cityGroup: forget the old model without trying to restore its (already gone) objects
{const _cc=clearCity;clearCity=function(){if(FNP.root){const o=FNP.reg[FNP.loc];try{o&&o.undo&&o.undo(FNP.root)}catch(e){}}FNP.root=null;FNP.hidden=[];FNP.loc=null;_cc.apply(this,arguments)}}
{const _b=buildCity;buildCity=function(){const r=_b.apply(this,arguments);try{fnPlaceApply()}catch(e){dbgNote('cartoon place',e)}return r}}
{const _b=buildHome;buildHome=function(){const r=_b.apply(this,arguments);try{fnPlaceApply()}catch(e){dbgNote('cartoon place',e)}return r}}
{const _fs=fnSet;fnSet=function(on,keep){const was=FN.on;_fs(on,keep);if(was===FN.on)return;try{if(FN.on)fnPlaceApply();else fnPlaceUndo()}catch(e){dbgNote('cartoon place',e)}}}
