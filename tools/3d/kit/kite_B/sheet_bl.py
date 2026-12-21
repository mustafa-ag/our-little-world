import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:];out=a[0];fs=a[1:];ims=[]
for f in fs:
    i=bpy.data.images.load(f);w,h=i.size;p=np.empty(w*h*4,np.float32);i.pixels.foreach_get(p);ims.append(p.reshape(h,w,4))
H=max(i.shape[0] for i in ims);W=sum(i.shape[1] for i in ims)+4*(len(ims)-1);o=np.ones((H,W,4),np.float32);x=0
for i in ims: o[H-i.shape[0]:,x:x+i.shape[1]]=i;x+=i.shape[1]+4
n=bpy.data.images.new('o',W,H);n.pixels.foreach_set(o.ravel());n.filepath_raw=out;n.file_format='JPEG';n.save()
