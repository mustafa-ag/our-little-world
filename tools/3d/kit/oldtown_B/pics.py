import json,sys,base64,os
d=os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/preview/oldtown_B/')+sys.argv[1]+'/';r=json.load(open(d+'r.json'));e=r.get('evalfile') or {};print(r.get('error'),repr(r.get('dbg')),r.get('pageErrors'))
for k,v in e.items():
    if k.startswith('p_') and isinstance(v,str): open(d+k+'.jpg','wb').write(base64.b64decode(v.split(',')[1]))
    else: print(k,json.dumps(v)[:900])
