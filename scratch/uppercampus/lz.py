# lz.py OUT x0 y0 x1 y1 ppm zlo zhi [mode h|i|n] : lidar plan. h height colour with contour text, i intensity
import sys,cv2,numpy as np
o=sys.argv[1]; x0,y0,x1,y1,ppm,zl,zh=map(float,sys.argv[2:9]); mode=sys.argv[9] if len(sys.argv)>9 else 'h'; st=int(sys.argv[10]) if len(sys.argv)>10 else 5
A=np.load('/tmp/claude-0/s/948675706019/scratchpad/uppercampus/pts.npy',mmap_mode='r'); m=(A[:,0]>x0)&(A[:,0]<x1)&(A[:,1]>y0)&(A[:,1]<y1)&(A[:,3]!=7); P=np.array(A[m])
c=.25; w,h=int((x1-x0)/c),int((y1-y0)/c); i=((y1-P[:,1])/c).astype(int).clip(0,h-1); j=((P[:,0]-x0)/c).astype(int).clip(0,w-1)
if mode=='i': s=(P[:,2]>zl)&(P[:,2]<zh); v=P[:,5]
else: s=P[:,2]>zl; v=P[:,2]
i,j,v,z=i[s],j[s],v[s],P[:,2][s]
o_=np.argsort(z if mode!='l' else -z); G=np.full((h,w),np.nan,np.float32); G[i[o_],j[o_]]=v[o_]
n=np.isnan(G)
for _ in range(3):
    B=np.nan_to_num(G); W=(~n).astype(np.float32); b=cv2.blur(B,(3,3)); k=cv2.blur(W,(3,3)); f=n&(k>0); G[f]=(b/np.maximum(k,1e-6))[f]; n=np.isnan(G)
if mode=='i': lo,hi=np.nanpercentile(G,[3,97]); im=np.nan_to_num(((G-lo)/(hi-lo)).clip(0,1)*255).astype(np.uint8); im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
else: im=cv2.applyColorMap(np.nan_to_num(((G-zl)/(zh-zl)).clip(0,1)*255).astype(np.uint8),cv2.COLORMAP_TURBO); im[G>zh]=(im[G>zh]*0+90); im[n]=0; 
im=cv2.resize(im,None,fx=ppm*c,fy=ppm*c,interpolation=cv2.INTER_NEAREST)
PX=lambda x,y:(int((x-x0)*ppm),int((y1-y)*ppm))
for g in range(int(np.ceil(x0/st))*st,int(x1)+1,st): cv2.line(im,PX(g,y0),PX(g,y1),(255,255,255) if mode!='i' else (0,160,0),1); cv2.putText(im,str(g),(PX(g,y1)[0]+2,11),0,.4,(255,255,255),1)
for g in range(int(np.ceil(y0/st))*st,int(y1)+1,st): cv2.line(im,PX(x0,g),PX(x1,g),(255,255,255) if mode!='i' else (0,160,0),1); cv2.putText(im,str(g),(2,PX(x0,g)[1]-2),0,.4,(255,255,255),1)
if mode=='h':
    for y in np.arange(np.ceil(y0/st)*st+st/2,y1,st):
        for x in np.arange(np.ceil(x0/st)*st+st/2,x1,st):
            a,b=int((y1-y)/c),int((x-x0)/c); q=G[max(0,a-1):a+2,max(0,b-1):b+2]; 
            if np.isfinite(q).any(): cv2.putText(im,'%.1f'%np.nanmedian(q),(PX(x,y)[0]-14,PX(x,y)[1]+4),0,.38,(0,0,0),1)
cv2.imwrite(o,im)
