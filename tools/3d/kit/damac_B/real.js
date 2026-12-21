const ev=window.__ev,sl=s=>new Promise(r=>setTimeout(r,s*1000));await ev('fnSet(false);lookSet(true)');await sl(9);
return {look:await ev('[LOOK.on,FN.on,!!FNP.root,blds.length]'),pics:{realistic:await ev(`(composer.render(),renderer.domElement.toDataURL('image/jpeg',.85))`)},dbg:(document.getElementById('dbg')||{}).textContent||''}
