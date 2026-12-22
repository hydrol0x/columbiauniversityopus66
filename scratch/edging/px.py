# px.py VIEW U V [U V ...]: where a pixel of the film meets the model's ground
import sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; src=open(S+'film.py').read(); exec(src.split("\ndef main(")[0])
G=np.load(S+'edging/gz.npy'); f,s=view(sys.argv[1]); c=cam(f,s); size(3840,2160); a=[*map(float,sys.argv[2:])]
for U,V in zip(a[::2],a[1::2]):
    r=np.array([(U-v.W/2)/v.focal(c[5]),(v.H/2-V)/v.focal(c[5]),1])@np.stack([v.basis(c[3],c[4],c[6])[0],v.basis(c[3],c[4],c[6])[1],v.basis(c[3],c[4],c[6])[2]]) if False else None
    B=v.basis(c[3],c[4],c[6]); p0=np.array(c[:3]); 
    P=v.unproject(np.array([[U,V]]),np.array([10.]),c)[0]; d=(P-p0)/10; t=0.
    for k in range(4000):
        q=p0+d*t; i=int((q[0]+320)/.25); j=int((q[1]+330)/.25)
        if not(0<=i<G.shape[1] and 0<=j<G.shape[0]) or q[2]<G[j,i]: break
        t+=.02
    q=p0+d*t; print(f'{U:.0f} {V:.0f} -> x {q[0]:.2f} y {q[1]:.2f} z {q[2]:.2f}  ({np.linalg.norm(q-p0):.1f} m)')
