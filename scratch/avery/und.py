import sys,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
# und.py OUT scale "SEC u0 v0 u1 v1" ... crops of the lens-corrected picture, magnified, with a pixel ruler
def crop(s,u0,v0,u1,v1,sc,ruler=True):
    im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)); f=v.focal(v.FOV); W,H=v.W,v.H
    y,x=np.mgrid[0:int((v1-v0)*sc),0:int((u1-u0)*sc)].astype(np.float32); x=x/sc+u0; y=y/sc+v0
    p=np.stack([(x-W/2)/f,(y-H/2)/f],-1); q=v.distort(p,v.K1)*f
    o=cv2.remap(im,(q[...,0]+W/2-.5).astype(np.float32),(q[...,1]+H/2-.5).astype(np.float32),cv2.INTER_LANCZOS4)
    b=cv2.GaussianBlur(o,(0,0),sc*.8); o=cv2.addWeighted(o,1.5,b,-.5,0)
    if ruler:
        for u in range(int(np.ceil(u0/20))*20,int(u1),20): X=int((u-u0)*sc); cv2.line(o,(X,0),(X,6 if u%100 else 14),(0,255,255),1); cv2.putText(o,str(u),(X+2,12),0,.35,(0,255,255),1)
        for w in range(int(np.ceil(v0/20))*20,int(v1),20): Y=int((w-v0)*sc); cv2.line(o,(0,Y),(6,Y),(0,255,255),1); cv2.putText(o,str(w),(8,Y+4),0,.35,(0,255,255),1)
    cv2.putText(o,str(s),(o.shape[1]-40,14),0,.45,(0,0,255),1); return o
if __name__=='__main__':
    sc=float(sys.argv[2]); R=[]
    for a in sys.argv[3:]: q=a.split(); R.append(crop(q[0],*map(float,q[1:5]),sc))
    w=max(r.shape[1] for r in R); R=[cv2.copyMakeBorder(r,0,4,0,w-r.shape[1],cv2.BORDER_CONSTANT) for r in R]; cv2.imwrite(sys.argv[1],np.vstack(R),[1,93])
