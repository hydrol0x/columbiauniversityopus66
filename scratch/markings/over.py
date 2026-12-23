"""over.py OUT.jpg ppm "x0 y0 x1 y1" ... : the table of marks (tm/dump.txt) drawn over the aerial, aerial alone beside it"""
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S+'markings'); sys.path.insert(0,S)
import strips as T
O=sys.argv[1]; ppm=float(sys.argv[2]); M=[]
for l in open(S+'markings/tm/dump.txt'):
    if l[0]=='S': M[-1][1].append([float(v) for v in l.split()[1:]])
    else: M.append(([float(v) for v in l.split()],[]))
col={0:(255,0,255),1:(0,255,0),3:(255,160,0),4:(255,160,0),5:(0,140,255)}
P=[]
for b in sys.argv[3:]:
    x0,y0,x1,y1=map(float,b.split()); I=T.crop(x0,y0,x1,y1,ppm); A=T.tick(I.copy(),x0,y0,x1,y1,ppm,5,5); K=I.copy(); px=lambda p:(int(round((p[0]-x0)*ppm*16)),int(round((y1-p[1])*ppm*16)))
    for m,s in M:
        k=int(m[0]); o=np.array(m[1:3]); d=np.array(m[3:5]); r=np.array([d[1],-d[0]]); hu,hv=m[5:7]; a=m[7:11]; c=(0,220,255) if k==0 and 1<=m[13]<2 else col.get(k,(255,0,255))
        if abs(o[0]-(x0+x1)/2)>(x1-x0)/2+abs(r[0])*hu+abs(d[0])*hv or abs(o[1]-(y0+y1)/2)>(y1-y0)/2+abs(r[1])*hu+abs(d[1])*hv: continue
        q=lambda u,v:px(o+r*u+d*v)
        def poly(L): cv2.polylines(K,[np.array(L,np.int32)],True,c,1,cv2.LINE_AA,4)
        if k==0:
            if a[0]>0:
                n0=int((-hv-a[2])/a[0])-1
                for n in range(n0,n0+int(2*hv/a[0])+4):
                    v0,v1=max(-hv,a[2]+n*a[0]-a[1]),min(hv,a[2]+n*a[0]+a[1])
                    if v1>v0: poly([q(-hu,v0),q(hu,v0),q(hu,v1),q(-hu,v1)])
            else: poly([q(-hu,-hv-a[3]*hu),q(hu,-hv+a[3]*hu),q(hu,hv+a[3]*hu),q(-hu,hv-a[3]*hu)])
        elif k==1:
            for n in range(int(round(2*hu/a[0]))): u=-hu+(n+.5)*a[0]; poly([q(u-a[1],-hv),q(u+a[1],-hv),q(u+a[1],hv),q(u-a[1],hv)])
        elif k==2:
            for e,f in zip(s[::2],s[1::2]):
                if f[1]<2: cv2.line(K,q(e[0],e[1]),q(e[2],e[3]),c,1,cv2.LINE_AA,4)
                elif f[1]==2: poly([q(e[0]+e[2]*np.cos(t),e[1]+e[3]*np.sin(t)) for t in np.linspace(0,6.28,16)])
                else: poly([q(e[0],e[1]),q(e[2],e[3]),q(f[0],f[2])])
        elif k==3: poly([q(a[0]*np.cos(t),a[0]*np.sin(t)) for t in np.linspace(0,6.28,16)])
        else: poly([q(-hu,-hv),q(hu,-hv),q(hu,hv),q(-hu,hv)])
    P+=[A,K]
if P[0].shape[1]>P[0].shape[0]*1.6: w=max(p.shape[1] for p in P); R=np.vstack([cv2.copyMakeBorder(p,0,4,0,w-p.shape[1],0) for p in P])
else: h=max(p.shape[0] for p in P); R=np.hstack([cv2.copyMakeBorder(p,0,h-p.shape[0],0,4,0) for p in P])
cv2.imwrite(O,R,[1,92]); print(R.shape)
