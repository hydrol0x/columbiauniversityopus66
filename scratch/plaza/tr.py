"""tr.py meet VIEW U V VIEW U V ... | plane x|y|z VALUE VIEW U V [VIEW U V ...]  ; pixels of undistorted 4K"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, numpy as np, video_match as v
def ray(q,U,V):
    f,s=F.view(q); F.size(3840,2160); c=F.cam(f,s); d=np.array([(U-v.W/2)/v.focal(c[5]),(V-v.H/2)/v.focal(c[5]),1])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),d/np.linalg.norm(d)
def meet(R):
    A=np.zeros((3,3)); b=np.zeros(3)
    for o,d in R: P=np.eye(3)-np.outer(d,d); A+=P; b+=P@o
    p=np.linalg.solve(A,b); return p,[float(np.linalg.norm((np.eye(3)-np.outer(d,d))@(p-o))) for o,d in R]
def plane(ax,val,q,U,V): o,d=ray(q,U,V); i='xyz'.index(ax); t=(val-o[i])/d[i]; return o+d*t
if __name__=='__main__':
    a=sys.argv[1:]; k=a.pop(0)
    if k=='meet': R=[ray(a[i],float(a[i+1]),float(a[i+2])) for i in range(0,len(a),3)]; p,g=meet(R); print(np.round(p,3),'gap',np.round(g,3))
    elif k=='cam':
        for q in a: f,s=F.view(q); print(q,np.round(F.cam(f,s),2))
    else:
        ax,val=a[0],float(a[1]); a=a[2:]
        for i in range(0,len(a),3): print(a[i],a[i+1],a[i+2],np.round(plane(ax,val,a[i],float(a[i+1]),float(a[i+2])),3))
