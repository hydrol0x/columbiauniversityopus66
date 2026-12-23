import sys; sys.path.insert(0,sys.path[0]); from gsr import *; from many import ground
mat=tuple(sys.argv[1].split(',')); L=[]
for s in map(int,sys.argv[3].split(',')):
    p=O+f'st_{s:04d}.png'; k=3
    if os.path.exists(p): im=cv2.imread(p)
    else: im=cv2.resize(und(cv2.imread(S+f'all/f_{s//2+1:04d}.jpg')),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    h,n=ground(s,mat); K=P[str(s)]; ppm=100; t=sharpen(top(im,s,3,-2.2,2.2,2.2,7.2,ppm,z=h),3,2.); md=np.median(t[150:400].reshape(-1,3).max(1)); t=np.clip(t*(140/max(md,20)),0,255).astype(np.uint8).copy()
    for q in range(-2,3): cv2.line(t,(int((q+2.2)*ppm),0),(int((q+2.2)*ppm),8),(0,255,255),2)
    for q in range(3,8): cv2.line(t,(0,int((7.2-q)*ppm)),(8,int((7.2-q)*ppm)),(0,255,255),2)
    cv2.putText(t,f's{s} h{h:.2f} at {K[0]:.0f},{K[1]:.0f} yaw {K[3]%360:.0f}'+(' *' if os.path.exists(p) else ''),(12,24),0,.5,(0,255,255),1); L.append(t)
while len(L)%4: L.append(L[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[i:i+4]) for i in range(0,len(L),4)]))
