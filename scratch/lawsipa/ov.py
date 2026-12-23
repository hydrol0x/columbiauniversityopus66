# ov.py OUT FILM:SEC [U V W]: surveyed edges over the film frame (video_match: runs far)
import sys,os,json,numpy as np,cv2
W='/tmp/claude-0/s/948675706019/scratchpad/lawsipa/'; sys.path.insert(0,W); import lod2
import importlib.util; sp=importlib.util.spec_from_file_location('film',W+'film.py'); A=sys.argv; sys.argv=['x']; film=importlib.util.module_from_spec(sp)
try: sp.loader.exec_module(film)
except SystemExit: pass
v=film.v
def draw(i,c,segs,col,th=2):
    for a,b in segs:
        a,b=np.array(a,float),np.array(b,float); t=np.linspace(0,1,40)[:,None]; p,z=v.project(a+(b-a)*t,c)
        for k in range(39):
            if z[k]>.3 and z[k+1]>.3: cv2.line(i,tuple(int(np.clip(x,-9999,9999)) for x in p[k]),tuple(int(np.clip(x,-9999,9999)) for x in p[k+1]),col,th,cv2.LINE_AA)
if __name__=='__main__':
    f,s=film.view(A[2]); i=film.film(f,s); c=film.cam(f,s); film.size(3840,2160)
    for (b,nm,sf),col in [(q,{1059496:(0,255,255),1059497:(0,255,0),1076680:(255,120,0),1059498:(0,0,255),1083610:(255,0,255)}.get(q[0],(200,200,0))) for q in lod2.load((60,-140,340,120))]:
        for t,q in sf: draw(i,c,[(q[k],q[(k+1)%len(q)]) for k in range(len(q))],col)
    if len(A)>3: u,w_,W_=map(int,A[3:6]); H_=W_*9//16; i=i[max(0,w_-H_//2):w_+H_//2,max(0,u-W_//2):u+W_//2]
    else: i=cv2.resize(i,(1920,1080),interpolation=cv2.INTER_AREA)
    cv2.imwrite(A[1],i,[1,90])
