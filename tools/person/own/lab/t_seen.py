# how much of the head's skin (above the neck) one picture sees squarely enough to give its colour, and how much two or three do
from skin import *
g=G(); V=g.V0; T=g.T[g.on('skin_exterior')]; c=V[T].mean(1); n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); ar=np.linalg.norm(n,axis=1)/2; n/=2*np.maximum(ar,1e-12)[:,None]; up=c[:,1]>.20; face=up&(c[:,2]>.0)&(c[:,1]<.36); ears=(g.G['ears'][T]>.5).all(1); All=g.T[g.on('skin')]
def seen(yaw,N=900,d=.6):
    a=np.radians(yaw); e=np.array([0,.28,.03])+d*np.array([np.sin(a),0,np.cos(a)]); z=e-np.array([0,.28,.03]); z/=np.linalg.norm(z); x=np.cross([0,1.,0],z); x/=np.linalg.norm(x); R=np.stack([x,np.cross(z,x),z]); cam=Cam(R,-R@e,N*.6/.34,(N/2,N/2)); D=depth(V,All,cam,N); u=cam(c); zz=samp(D,u[:,0][None],u[:,1][None])[0]; v=e-c; cs=(v*n).sum(1)/np.linalg.norm(v,axis=1); return (cs>.45)&(u[:,2]<zz+.004)
f=lambda m,z:100*ar[m&z].sum()/ar[z].sum()
for name,ys in (('one picture in front',(0,)),('front + one half side (45)',(0,45)),('front + both half sides (45)',(0,-45,45)),('a turn from -70 to 70',(-70,-45,-20,0,20,45,70))):
    m=np.any([seen(y) for y in ys],0); print('%-32s face and temples up to the ears %.0f %%, ears %.0f %%, whole head above the neck %.0f %%'%(name,f(m,face&~ears),f(m,ears),f(m,up)))
