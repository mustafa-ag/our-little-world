import pickle
B=pickle.load(open('cache/p2.pkl','rb'))
for k,g in B.items():
    if k[0]!='b': continue
    for f in g[3]:
        c=[sum(g[0][i][a] for i in f)/len(f) for a in range(3)]
        if 60<c[0]<64 and 252<c[2]<266 and c[1]<19: print(k,[tuple(round(v,1) for v in g[0][i]) for i in f])
import json
from geo import *
print(json.load(open('cache/p2.box.json'))[0])
print(BLD[281]['rings'][0]); print(BLD[166]['rings'][0])
