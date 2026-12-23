import sys; sys.argv=['x']
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/sp.py').read())
import re
s=open(D+'main_curl.txt').read(); i=s.index('K[][2]'); j=s.index('}}};',i)
v=np.array([float(a) for a in re.findall(r'(-?\d+\.\d+)f',s[i:j])]).reshape(-1,2,3)
def cr(k,t,c):
    n=len(v); g=lambda i:v[min(max(i,0),n-1)][c]; a,b,d,e=g(k-1),g(k),g(k+1),g(k+2)
    if k==0:a=2*b-d
    if k==n-2:e=2*d-b
    return .5*(2*b+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t**3)
def mainframes(x=None):
    st=[]; n=len(v)
    for i in range((n-1)*4+1):
        k=min(i//4,n-2); t=i/4-k; c=cr(k,t,0); d=nz(cr(k,min(1,t+.05),0)-cr(k,max(0,t-.05),0)); w=cr(k,t,1); w=nz(w-d*(w@d)); st.append((c,nz(np.cross(d,w)),w))
    return st,.575
x71=np.load(D+'s_71.npy'); o=[]; a=cost2(x71,True,o); print('71',a)
_chain,_extra=chain,extra
chain=lambda x: mainframes(); extra=lambda x,Q:0.
p=[]; b=cost2(x71,True,p); print('main',b)
R=[]
for (q,l,im,bb,aa),(q2,l2,im2,b2,a2) in zip(o,p):
    lo,hi=np.percentile(l[aa],[2,98]); f=np.where(aa,np.clip((l-lo)/(hi-lo),0,1),.35); F=lambda im,b:np.where(b,np.clip((im-lo)/(hi-lo),0,1),.35)
    t=np.hstack([f,F(im,bb),F(im2,b2)])[20:150]; t=(t*255).astype(np.uint8); t=cv2.resize(t,None,fx=1.5,fy=1.5); cv2.putText(t,q,(4,14),0,.5,255,1); R.append(t)
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/uris4k/v1.jpg',np.vstack([np.hstack(R[k:k+2]) for k in range(0,10,2)]))
