import sys; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film,numpy as np,cv2
from film import *
def seen(f,pts):
    P=poses(f); lens(f); size(3840,2160); out=[]
    for s,c in P.items():
        uv,d=v.project(np.array(pts,float),c); ok=(d>1)&(uv[:,0]>0)&(uv[:,0]<3840)&(uv[:,1]>0)&(uv[:,1]<2160)
        if ok.sum()<2: continue
        r=np.linalg.norm(np.array(pts)-np.array(c[:3]),axis=1)[ok].min(); out.append((v.focal(c[5])/r,int(s),int(ok.sum()),round(float(r),1),[round(float(t),1) for t in c]))
    return sorted(out,reverse=True)
if __name__=='__main__':
    pts=[(x,y,z) for x in (48,62,77) for y in (118,126,146,167,173) for z in (50,68,84)]
    for f in sys.argv[1:]:
        o=seen(f,pts); print('==',f,len(poses(f)),'solved;',len(o),'see it')
        for q in o[:60]: print(q[1],q[2],q[3],q[4])
