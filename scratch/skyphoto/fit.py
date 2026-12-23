# fit.py DIR IDS...: one camera for all photographs: exposure per picture free, everything else common
import sys,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/skyphoto'); D=sys.argv[1]; ids=sys.argv[2:]; sys.argv=['cm',D]; import cm
from scipy.optimize import minimize
S=cm.S; log=[l.split() for l in open(S+'skytime/'+D+'.log') if l.startswith('LIGHT')]; lst=[l.split() for l in open(S+'skytime/'+D+'.txt') if l.strip()]; G={l[0][1:]:g for l,g in zip(lst,log)}
LUM=cm.LUM; nam=dict((n,k+1) for k,n in enumerate(cm.names))
M=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]]); I=np.linalg.inv(M)
def box(a,r): return cv2.blur(a,(2*r+1,2*r+1),borderType=cv2.BORDER_REPLICATE)
def base(lum):      # edge-aware broad brightness (guided filter, small)
    l=np.log2(np.maximum(lum,1e-5)).astype(np.float32); s=cv2.resize(l,(96,54),interpolation=cv2.INTER_AREA); r=7; m=box(s,r); v=np.maximum(box(s*s,r)-m*m,0); a=v/(v+.35); b=(1-a)*m; a=box(a,r); b=box(b,r); H,W=l.shape; return l,cv2.resize(a,(W,H))*l+cv2.resize(b,(W,H))
P=[]
for i in ids:
    z,o,p,m,q,dep=cm.load(i,D); g=G[i]; on=z['on'].astype(np.float32); off=z['off'].astype(np.float32); sh=1-(off@LUM)/np.maximum(on@LUM,1e-6); l,b=base(on@LUM); sky=m&(dep==0); ys=np.where(sky.any(1))[0]; R=[]; lp=cm.lab(p)
    white=np.array([float(v) for v in g[g.index('white')+1:][:3]]); H,W=l.shape
    # what the meter sees
    yy,xx=np.mgrid[0:H,0:W]; e=((xx+.5)/W-.5)**2+(.5-(yy+.5)/H+.08)**2; w=np.exp(-3*e); lm=(np.log2(np.clip(on@LUM,1e-4,60))*w).sum()/w.sum()
    def add(k,name,wl,wc,rob=1):
        if k.sum()<300: return
        j=np.where(k.ravel())[0]; j=j[np.random.default_rng(1).permutation(len(j))[:400]]; R.append(dict(n=name,o=off.reshape(-1,3)[j],c=on.reshape(-1,3)[j],l=l.ravel()[j],b=b.ravel()[j],t=np.median(lp.reshape(-1,3)[j],0),wl=wl,wc=wc,sky=name.startswith('sky')))
    if len(ys) and i not in ('14','8'):
        for nm,a0,a1 in (('sky high',0,.25),('sky mid',.25,.6),('sky low',.6,1)):
            y0,y1=int(ys[0]+(ys[-1]-ys[0])*a0),int(ys[0]+(ys[-1]-ys[0])*a1)+1; k=np.zeros_like(sky); k[y0:y1]=cv2.erode(sky.astype(np.uint8),np.ones((3,3)))[y0:y1]>0; add(k,nm,1,1)
    for mt,wl,wc in (('LIMESTONE',1,1),('BRICK_HALL',.5,.1),('COPPER',.6,.4),('LAWN',.6,.3),('HEX',.5,.3),('ASPHBLOCK',.6,.5),('STEP',.6,.5),('PALESTONE',.3,.1),('KERB',.4,.3)):
        for nm,c in (('sun',sh>.6),('shade',sh<.06)):
            k=m&(dep>0)&(dep<300)&(q[...,0]==nam[mt])&c; k=cv2.erode(k.astype(np.uint8),np.ones((3,3)))>0; add(k,mt+' '+nm,wl,wc)
    sk=np.array([float(v) for v in g[8:11]]); P.append(dict(nt=(sk@LUM)/sk,i=i,R=R,lm=lm,white=white,sun=np.array([float(v) for v in g[4:7]]),el=float(g[g.index('el')+1])))
def show(c,ev,x):      # linear light -> sRGB 0..1
    s,h,z,sat=x; c=np.maximum(c@M.T,1e-7)*ev; y=np.minimum((c/.18)**s,60); v=np.minimum(y*(1+z*y**3)/(y+h),1); L=(v@LUM)[:,None]; return np.clip((L+(v-L)*sat)@I.T,0,1)
def model(th,full=False):
    s,h,z,sat,cb,kw,ks,sr,sg,sb,k2=th[:11]; E=th[11:]; tot=0; out=[]
    for pi,p in enumerate(P):
        wb=p['white']**(kw if p['el']<15 else k2)
        for r in p['R']:
            c=(r['c'] if r['sky'] else r['c']-r['o']+r['o']*p['nt']**ks)*wb; 
            if r['sky']: L=(c@LUM)[:,None]; c=c*np.array([sr,sg,sb])
            ev=np.exp2(E[pi]-p['lm']-(1-cb)*(r['b']-p['lm']))[:,None]*.18; d=show(c,ev,(s,h,z,sat)); lab=np.median(cv2.cvtColor(d.astype(np.float32).reshape(1,-1,3),cv2.COLOR_RGB2LAB)[0],0); e=lab-r['t']; 
            tot+=r['wl']*min(abs(e[0]),25)+r['wc']*min(np.hypot(e[1],e[2]),30)*.8; out.append((p['i'],r['n'],r['t'],lab))
    pen=200*max(0,cb-1)+200*max(0,.45-cb)+50*max(0,-z)+200*max(0,.3-s)+100*max(0,sat-1.6)+60*max(0,ks-.95)+200*max(0,-ks)+100*max(0,-kw)
    return (tot+pen,out) if full else tot+pen
if __name__=='__main__':
    best=None; n=len(P)
    for x0 in ([1.12,1.86,.0,1.25,.72,1.2,.5,.62,.83,1.24,1.6],):
        th=np.array(x0+[0.]*n)
        for it in range(4): r=minimize(model,th,method='Powell',options=dict(maxiter=6,xtol=1e-3,ftol=1e-4)); th=r.x
        print(round(r.fun,1),np.round(th[:11],4).tolist(),'E',np.round(th[11:],2).tolist(),flush=True)
        if best is None or r.fun<best[0]: best=(r.fun,th)
    t,out=model(best[1],True)
    for i,n_,a,b in out: print('%3s %-16s photo L %5.1f C %5.1f h %3.0f | ours L %5.1f C %5.1f h %3.0f'%(i,n_,a[0],np.hypot(a[1],a[2]),np.degrees(np.arctan2(a[2],a[1]))%360,b[0],np.hypot(b[1],b[2]),np.degrees(np.arctan2(b[2],b[1]))%360))
    for p,e in zip(P,best[1][11:]): print(p['i'],'el %.1f lm %.2f E %.2f'%(p['el'],p['lm'],e))
