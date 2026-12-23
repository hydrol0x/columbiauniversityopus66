from geo import *
import numpy as np, cv2, json
C=json.load(open('poses_ref.json'))
def ortho(sec,a,b,z0,z1,S,src=None):
    "rectified picture of the vertical plane from a to b (xy), z0..z1"
    im=frame(sec,1) if src is None else src; a=np.array(a,float); b=np.array(b,float); n=int(np.linalg.norm(b-a)*S); m=int((z1-z0)*S); t=(np.arange(n)+.5)/n; z=z1-(np.arange(m)+.5)/S; T,Zz=np.meshgrid(t,z); X=np.stack([a[0]+(b[0]-a[0])*T,a[1]+(b[1]-a[1])*T,Zz],-1).reshape(-1,3); q,_=proj(X,C[str(sec)]); q=q.reshape(m,n,2).astype(np.float32); return cv2.remap(im,q[...,0],q[...,1],cv2.INTER_CUBIC)
def ac(o,S):
    g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(float); h=g-cv2.GaussianBlur(g,(0,0),S*.06); r=[]
    for ax in (0,1):
        F=np.fft.rfft(h*np.hanning(h.shape[ax]).reshape((-1,1) if ax==0 else (1,-1)),n=8192,axis=ax); p=(np.abs(F)**2).mean(1-ax); f=np.arange(len(p))/8192*S; m=(f>3.5)&(f<20); pk=[i for i in range(1,len(p)-1) if m[i] and p[i]>p[i-1] and p[i]>p[i+1]]; pk.sort(key=lambda i:-p[i]); r.append([(round(1/f[i],4),int(p[i]/p[m].mean()*100)) for i in pk[:5]])
    return r
if __name__=='__main__':
    for sec,a,b,z0,z1 in ((892,(65.65,8.3),(65.65,6.6),51,53),(892,(65.65,8.5),(65.65,6.3),50.8,53.5),(894,(65.65,8.3),(65.65,6.3),51,53),(896,(65.65,-6.4),(65.65,-8.3),51,53)):
        o=ortho(sec,a,b,z0,z1,200); print(sec,ac(o,200),o.reshape(-1,3).mean(0).round(1)); 
    o=ortho(892,(65.65,8.3),(65.65,6.6),51,53,400); cv2.imwrite('ortho.jpg',o)
