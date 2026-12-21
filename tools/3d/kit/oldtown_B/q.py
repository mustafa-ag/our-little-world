from geo import *
import p2_tenements as T
d=(MILE[0]-GATE[0],MILE[1]-GATE[1])
for k in range(0,34,2):
    t=k/100; x,z=GATE[0]+d[0]*t,GATE[1]+d[1]*t; print(t,round(x,1),round(z,1),in_ring(x,z,PLAT),round(ground(x,z),1),round(38*(1-t),1),T.bld_at(x,z), [T.bld_at(x-d[1]/134*s,z+d[0]/134*s) for s in(-12,-6,6,12)])
