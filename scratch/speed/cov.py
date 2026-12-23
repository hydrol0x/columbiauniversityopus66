import sys,struct,numpy as np
for f in sys.argv[1:]:
    b=open(f,'rb').read(); w,h=struct.unpack('ii',b[:8]); o=40; m=np.frombuffer(b,np.uint8,w*h*4,o).reshape(h,w,4); d=np.frombuffer(b,np.float32,w*h,o+w*h*4).reshape(h,w)
    print(f.split('/')[-1],'covered %.3f'%(d>0).mean(), 'materials', [(int(i)-1,round(c/(w*h),3)) for i,c in sorted(zip(*np.unique(m[...,0][d>0],return_counts=True)),key=lambda t:-t[1])[:10]])
