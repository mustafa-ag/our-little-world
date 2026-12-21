// Headless game test: own file server + own Chrome (temporary profile). No packages needed.
// node gametest.mjs --root <worktree>/public --place dubai_oasis --out <dir> [--fast] [--night] [--look bright|cartoon]
//      [--shots shots.json]  [{"name":"x","p":[x,y,z],"t":[x,y,z],"fov":55}]   (game coords, y up, z south)
//      [--eval "<expression run through __ev>"]  [--evalfile f.js] (page JS, may await; last value of an async fn body via return)
// Prints JSON: loaded, dbg line, page errors, triangles + calls at the spawn view, eval results. Saves spawn.jpg + every shot.
import http from 'http'; import fs from 'fs'; import path from 'path'; import os from 'os'; import { spawn } from 'child_process';
const A = {}; const av = process.argv.slice(2);
for (let i = 0; i < av.length; i++) if (av[i].startsWith('--')) { const k = av[i].slice(2); A[k] = av[i + 1] && !av[i + 1].startsWith('--') ? av[++i] : true; }
const root = path.resolve(A.root), out = path.resolve(A.out || '.'); fs.mkdirSync(out, { recursive: true });
const MT = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.jpg': 'image/jpeg', '.png': 'image/png', '.mp3': 'audio/mpeg', '.wasm': 'application/wasm', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.css': 'text/css' };
const srv = http.createServer((q, r) => { let u = decodeURIComponent(q.url.split('?')[0]); if (u.endsWith('/')) u += 'index.html'; const f = path.join(root, path.normalize(u));
  if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': MT[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-cache' }); fs.createReadStream(f).pipe(r); });
await new Promise(r => srv.listen(0, '127.0.0.1', r)); const port = srv.address().port;
// kept between runs so shaders and CDN files are cached (always start this through q.sh: one run at a time)
const prof = path.join(os.tmpdir(), 'olw-gametest-profile'); fs.mkdirSync(prof, { recursive: true });
const ch = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--remote-debugging-port=0', '--user-data-dir=' + prof, '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--mute-audio', '--window-size=430,860', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const done = c => { try { ch.kill('SIGTERM') } catch { } srv.close(); setTimeout(() => process.exit(c), 400) };
process.on('uncaughtException', e => { console.error('gametest:', e.message); done(3) });
setTimeout(() => { console.error('gametest: timeout'); done(2) }, (+A.timeout || 90) * 1000);
const dport = await new Promise((ok, no) => { let b = ''; ch.stderr.on('data', d => { b += d; const m = /DevTools listening on ws:\/\/[^:]+:(\d+)\//.exec(b); if (m) ok(m[1]) }); ch.on('exit', () => no(new Error('chrome exited ' + b.slice(-300)))) });
const tab = (await (await fetch(`http://127.0.0.1:${dport}/json`)).json()).find(t => t.type === 'page');
const ws = new WebSocket(tab.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let id = 0; const wait = new Map(), errs = [];
ws.onmessage = m => { const d = JSON.parse(m.data); if (A.trace) console.error('<', d.id || d.method, m.data.slice(0, 160)); if (d.id) { wait.get(d.id)?.(d); wait.delete(d.id) } else if (d.method === 'Runtime.exceptionThrown') errs.push((d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text).slice(0, 300)) };
const send = (method, params = {}) => new Promise(r => { const i = ++id; if (A.trace) console.error('>', i, method, JSON.stringify(params).slice(0, 80)); wait.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) });
const js = async e => { const r = (await send('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value };
const ev = e => js(`__ev(${JSON.stringify(e)})`), sleep = s => new Promise(r => setTimeout(r, s * 1000));
await send('Runtime.enable'); await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 430, height: 860, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: `http://127.0.0.1:${port}/3d/index.html?dbg` });
const R = { loaded: false }; let c = 0; const t00 = Date.now(), log = m => process.stderr.write(`[${((Date.now() - t00) / 1000).toFixed(0)}s] ${m}\n`);
try {
  for (let i = 0; i < 90; i++) { await sleep(1); if (await js(`typeof __ev==='function'&&!/Loading her world/.test(document.body.innerText)`)) { R.loaded = true; break }
    if (i % 5 === 4) log('loading: ' + await js(`typeof __ev+' '+document.visibilityState+' '+document.body.innerText.slice(0,90).replace(/\\n/g,' | ')`)) }
  log('loaded ' + R.loaded);
  await sleep(1); await ev(`fnSet(${A.look === 'bright' ? 'false' : 'true'})`);
  if (A.place) await ev(`travel(${JSON.stringify(A.place)})`); 
  // ready = right place, no loading text, and the scene's mesh count unchanged for 3 s (models arrive late); at most 30 s
  { let last = -1, same = 0; const t0 = Date.now(); while (Date.now() - t0 < 30000 && same < 3) { await sleep(1);
      const k = await ev(`(()=>{let n=0;scene.traverse(o=>{if(o.isMesh)n++});return LOC+'|'+n+'|'+renderer.info.memory.geometries})()`);
      const ok = (!A.place || k.startsWith(A.place + '|')) && !(await js(`/Loading/.test(document.body.innerText)`)); same = ok && k === last ? same + 1 : 0; last = k; log(k + ' ' + ok) }
    R.settled = same >= 3; await sleep(+A.settle || 1) }
  if (A.fast) { await js(`(()=>{const g=document.getElementById('gfx');if(g&&g.textContent!=='Fast')g.click()})()`); await sleep(2) }
  if (A.night) { await ev('setNight(true)'); await sleep(3) }
  log('settled ' + R.settled); R.loc = await ev('LOC'); R.gfx = await js(`(document.getElementById('gfx')||{}).textContent`);
  const save = async (n, u) => fs.writeFileSync(path.join(out, n + '.jpg'), Buffer.from(u.split(',')[1], 'base64'));
  R.spawn = await ev(`new Promise(res=>{const I=renderer.info;I.autoReset=false;const sm=renderer.shadowMap.autoUpdate;renderer.shadowMap.autoUpdate=false;requestAnimationFrame(()=>{I.reset();requestAnimationFrame(()=>{const r={triangles:I.render.triangles,calls:I.render.calls,cam:camera.position.toArray().map(v=>+v.toFixed(1))};I.autoReset=true;renderer.shadowMap.autoUpdate=sm;res(r)})})})`);
  log('measured'); await save('spawn', await ev(`(composer.render(),renderer.domElement.toDataURL('image/jpeg',.88))`));
  for (const s of A.shots ? JSON.parse(fs.readFileSync(A.shots)) : [])
    await save(s.name, await ev(`(()=>{const f0=camera.fov,p0=camera.position.clone(),q0=camera.quaternion.clone();camera.position.set(${s.p});camera.lookAt(new THREE.Vector3(${s.t}));camera.fov=${s.fov || 55};camera.updateProjectionMatrix();camera.updateMatrixWorld();if(typeof dtbLod==='function'&&DTB.root)dtbLod(true);if(typeof otbLod==="function"&&OTB.root)otbLod(true);composer.render();const d=renderer.domElement.toDataURL('image/jpeg',.88);camera.fov=f0;camera.position.copy(p0);camera.quaternion.copy(q0);camera.updateProjectionMatrix();return d})()`));
  if (A.eval) R.eval = await ev(A.eval);
  if (A.evalfile) R.evalfile = await js(`(async()=>{${fs.readFileSync(A.evalfile, 'utf8')}})()`);
  R.dbg = await js(`(document.getElementById('dbg')||{}).textContent||''`);
} catch (e) { R.error = String(e.message || e).slice(0, 600); c = 1 }
R.pageErrors = errs; console.log(JSON.stringify(R, null, 1)); done(c);
