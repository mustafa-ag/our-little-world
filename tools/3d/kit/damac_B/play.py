import sys,subprocess,json,base64,os
R=os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/');root,out=sys.argv[1:3];o=R+'kit/preview/damac_B/'+out;os.makedirs(o,exist_ok=True)
p=subprocess.run(['tools/agent_test/q.sh','game','node','tools/agent_test/gametest.mjs','--root',root,'--place','dubai_damac','--fast','--timeout','280','--out',o,'--evalfile','kit/damac_B/v3.js'],cwd=R,capture_output=True,text=True)
s=p.stdout
try:
    d=json.loads(s[s.index('{'):]);e=d.get('evalfile') or {}
    for k,v in (e.pop('pics',{}) or {}).items(): open(o+'/'+k+'.jpg','wb').write(base64.b64decode(v.split(',')[1]))
    json.dump(d,open(o+'/result.json','w'),indent=1);print(json.dumps(d)[:200])
except Exception as x: open(o+'/result.json','w').write(json.dumps({'fail':str(x),'err':p.stderr[-800:],'out':s[-500:]}))
