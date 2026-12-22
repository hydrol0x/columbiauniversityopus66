import sys; from pnp import *; import cv2, und, shell
COL={1082166:(0,0,255),1082163:(0,255,255),1082164:(255,0,255),1082165:(0,255,0),1082692:(255,128,0)}
def wire(sec,c,out,extra=(),crop=None,bins=COL):
    im=und.und(sec); R=basis(*c[3:6])
    def seg(a,b,col,w=1):
        q=(np.array([a,b],float)-c[:3])@R.T
        if q[0,2]<.2 and q[1,2]<.2: return
        for i in (0,1):
            if q[i,2]<.2: t=(.2-q[i,2])/(q[1-i,2]-q[i,2]); q[i]=q[i]+(q[1-i]-q[i])*t
        p=q[:,:2]/q[:,2:]*F+[640,360]; 
        if np.abs(p).max()<2e4: cv2.line(im,tuple(int(v) for v in p[0]),tuple(int(v) for v in p[1]),col,w,cv2.LINE_AA)
    for b in bins:
        for t,q in shell.B[b]['s']:
            if t=='W':
                n=np.cross(q[1]-q[0],q[2]-q[1]); 
                if np.dot(n,c[:3]-q[0])<=0: continue
                for i in range(len(q)): seg(q[i],q[(i+1)%len(q)],COL.get(b,(255,255,0)))
    for a,b,col in extra: seg(a,b,col)
    if crop: x0,y0,x1,y1,k=crop; im=cv2.resize(im[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(out,im,[1,92])
if __name__=='__main__':
    c=np.array([float(v) for v in sys.argv[3:9]]) if len(sys.argv)>4 else load(sys.argv[2]); wire(int(sys.argv[2]),c,sys.argv[1])
