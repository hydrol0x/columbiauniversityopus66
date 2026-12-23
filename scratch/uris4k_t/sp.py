# Curl as a free smooth bar: control points of the centre line and a twist at each; ends held near the measured end faces
import sys,os; os.environ['DG']='0'
src=open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/sf.py').read()
i=src.index("    S0=T[-1]; d=nz("); j=src.index("azE=np.arctan2")
src=src[:i]+"""    pen=extra(x,Q)
    if full: return R,round(float(pen),3),round(float(Q[...,2].min()),2)
    return float(np.mean(r))+pen
"""+src[j:]
src=src.replace("r.append(e+.5*un)","r.append(e+(.1 if V['q'][0]=='k' else .5)*un)")
exec(src.split("def start(")[0])
from scipy.interpolate import CubicSpline
NC=int(os.environ.get('NC','9'))   # free control points between the ends
def unpack(x):
    P=np.vstack([E0+np.array(x[0:3])*.1,np.reshape(x[3:3+3*NC],(NC,3)),W0+np.array(x[3+3*NC:6+3*NC])*.1]); k=6+3*NC; tw=np.r_[x[k]*.1,np.array(x[k+1:k+3+NC])]; return P,tw,.612
def frames(x,n=46):
    P,tw,h=unpack(x); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.8)]; cs=CubicSpline(t,P,bc_type=((1,dE*1.0*(np.linalg.norm(P[1]-P[0])/(t[1]-t[0]))),(1,dW*(np.linalg.norm(P[-1]-P[-2])/(t[-1]-t[-2]))))); T=np.linspace(0,t[-1],n); c=cs(T); d=cs(T,1); d/=np.linalg.norm(d,axis=1)[:,None]; tt=CubicSpline(t,tw,bc_type='natural')(T)
    u,w=basis(d[0]); R=rot(d[0],rollE); u=R@u; U=[u]
    for a,b in zip(d,d[1:]):
        ax=np.cross(a,b); s=np.linalg.norm(ax); u=rot(ax/s,np.arctan2(s,a@b))@u if s>1e-7 else u; u=nz(u-b*(u@b)); U.append(u)
    U=np.array(U); V_=np.cross(U,d); U2=U*np.cos(tt)[:,None]+V_*np.sin(tt)[:,None]; W2=np.cross(U2,d); return c,U2,W2,d,tt,cs,h
def chain(x): c,U,W,d,tt,cs,h=frames(x); return list(zip(c,U,W)),h
def extra(x,Q):
    P,tw,h=unpack(x); c,U,W,d,tt,cs,_=frames(x); er=np.degrees(roll_err((U[-1],W[-1]),Wc)); pen=.02*(er/12)**2+.02*(np.sum(np.square(x[0:3]))+np.sum(np.square(x[3+3*NC:6+3*NC])))+.02*np.square(x[6+3*NC])
    s=np.linalg.norm(np.diff(c,axis=0),axis=1); k=np.linalg.norm(np.diff(d,axis=0),axis=1)/s; pen+=.15*np.mean(np.maximum(0,k*h*1.42-1.)**2)+.012*np.mean((np.diff(k)/s[1:])**2)+.05*np.mean((np.diff(tt)/s)**2)+.02*np.mean((np.diff(np.log(np.linalg.norm(np.diff(P,axis=0),axis=1))))**2)
    return pen+.5*max(0,46.25-Q[...,2].min())
