import sys,os,io,contextlib; os.chdir('/tmp/claude-0/s/948675706019/scratchpad/philosophy')
src=open('ba_w.py').read().split("print('globes'")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
def gr(o,zz): p,d=ray(s,*o); return np.round(p+d*(zz-p[2])/d[2],2)
def atr(o,rng): p,d=ray(s,*o); h=np.hypot(d[0],d[1]); return np.round(p+d*rng/h,2)
for s,bl,bt,ft,l,r in (('924',(222,249),(222,231.5),(221,202.5),(211,240),(232,240)),('928',(448,303),(448,285),(450,253),(437,295),(460,295))):
    g=gr(bl,45.55); R=np.hypot(*(g[:2]-np.array(C[s][:2]))); print(s,'base',g,'R',round(R,1),'ped top',atr(bt,R)[2],'fig top',atr(ft,R)[2],'width',round(float(np.linalg.norm(atr(l,R)-atr(r,R))),2))
    # assumed position
    R2=np.hypot(86.1-C[s][0],-39.9-C[s][1]); print(' at given pos: ped base z',atr(bl,R2),'top',atr(bt,R2)[2],'fig',atr(ft,R2)[2],'w',round(float(np.linalg.norm(atr(l,R2)-atr(r,R2))),2))
A=np.load('pts.npy'); x,y,z=A[:,0],A[:,1],A[:,2]
q=(abs(x-86.1)<2.5)&(abs(y+39.9)<2.5)&(z<50); 
g,ex,ey=np.histogram2d(x[q],y[q],bins=[np.arange(83.6,88.7,.5),np.arange(-42.4,-37.3,.5)]); 
H=np.zeros_like(g)
for i in range(g.shape[0]):
    for j in range(g.shape[1]):
        k=q&(x>=ex[i])&(x<ex[i+1])&(y>=ey[j])&(y<ey[j+1]); H[i,j]=z[k].max() if k.any() else 0
print(np.round(ex,1)); print(np.round(ey,1)); print(np.round(H,1))
q=(x>95.4)&(x<100)&(abs(y+39.75)<5)&(z<48)
for i,a in enumerate(np.arange(95.4,100,.6)):
    print('%.1f'%a,[round(float(np.median(z[q&(x>=a)&(x<a+.6)&(y>=b)&(y<b+.4)])),2) if (q&(x>=a)&(x<a+.6)&(y>=b)&(y<b+.4)).any() else None for b in np.arange(-44.2,-35.4,.4)])
