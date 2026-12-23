import sys,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/texbrick'); import rect
# out.jpg cols M mm  s,U,V ...
o,k,M,mm=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); rs=[]
for a in sys.argv[5:]:
    s,U,V=map(int,a.split(',')); im,px,p,n=rect.rect(s,U,V,M,mm); cv2.putText(im,f'{a} {px:.0f}px/m',(6,20),0,.55,(0,0,0),4); cv2.putText(im,f'{a} {px:.0f}px/m',(6,20),0,.55,(0,255,255),1); rs.append(im)
while len(rs)%k: rs.append(np.zeros_like(rs[0]))
im=np.vstack([np.hstack(rs[i:i+k]) for i in range(0,len(rs),k)]); cv2.imwrite(o,im,[1,93]); print(im.shape)
