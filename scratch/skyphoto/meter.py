import sys,re,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/skyphoto'); D=sys.argv[1]; F=sys.argv[2]; sys.argv=['cm',D]; import cm
T=[l.split() for l in open(F) if re.match(r'^\d+ el',l)]; ids=[t[0] for t in T]; E=np.array([float(t[6]) for t in T]); lm=np.array([float(t[4]) for t in T]); tgt=lm-E
V={}
for i in ids:
    z,o,p,m,q,dep=cm.load(i,D); l=np.log2(np.clip(z['on'].astype(np.float32)@cm.LUM,1e-4,60)); H,W=l.shape; yy,xx=np.mgrid[0:H,0:W]; w=np.exp(-3*(((xx+.5)/W-.5)**2+(.58-(yy+.5)/H)**2)); V[i]=(l,w,dep==0)
print('target',dict(zip(ids,np.round(tgt,2))))
for s in (0,.15,.3,.5,.75,1):
    r=np.array([(l*w*np.where(k,s,1)).sum()/(w*np.where(k,s,1)).sum() for l,w,k in (V[i] for i in ids)]); d=tgt-r; print('sky weight',s,'offset %.2f sd %.2f'%(np.median(d),np.abs(d-np.median(d)).mean()),np.round(d,2))
for pc in (.5,.7,.8,.9,.95):
    r=np.array([np.quantile(l,pc) for l,w,k in (V[i] for i in ids)]); d=tgt-r; print('quantile',pc,'offset %.2f sd %.2f'%(np.median(d),np.abs(d-np.median(d)).mean()),np.round(d,2))
from itertools import product
best=[]
for s,k in product((0,.3,.6,1),(0,.2,.4,.6,.8,1.0)):
    r=[]
    for i in ids:
        l,w,sk=V[i]; w2=w*np.where(sk,s,1); m=(l*w2).sum()/w2.sum(); v=((l-m)**2*w2).sum()/w2.sum(); r.append(m+k*np.sqrt(v))
    d=tgt-np.array(r); best.append((np.abs(d-np.median(d)).mean(),s,k,np.median(d),np.round(d-np.median(d),2)))
for b in sorted(best,key=lambda b:b[0])[:6]: print('meter sd %.2f sky %.1f k %.1f offset %.2f'%b[:4],b[4])
for p in (.25,.5,1,1.5):
    for s in (.3,1):
        r=np.array([np.log2(((2**(l*p))*w*np.where(sk,s,1)).sum()/(w*np.where(sk,s,1)).sum())/p for l,w,sk in (V[i] for i in ids)]); d=tgt-r; print('power',p,'sky',s,'offset %.2f sd %.2f'%(np.median(d),np.abs(d-np.median(d)).mean()),np.round(d-np.median(d),2))
