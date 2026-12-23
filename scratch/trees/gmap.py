import sys,os,math,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
B='/tmp/claude-0/s/948675706019/scratchpad/trees'; v.R=B+'/frozen'; os.chdir(v.R); os.environ['NOTREES']='1'
eng=v.Engine(B+'/vmG%d'%os.getpid(),tex=256,frames=1); F=v.focal(v.FOV); x0,y0,x1,y1,st=-135.,-260.,135.,180.,.25
G=np.full((int((y1-y0)/st),int((x1-x0)/st)),np.nan,np.float32); D=np.full(G.shape,1e9,np.float32); H=95.
hx=320*(H-45)/F*.93; hy=180*(H-45)/F*.93
for cx in np.arange(x0+hx,x1+hx,2*hx):
    for cy in np.arange(y0+hy,y1+hy,2*hy):
        vw=eng.shot('m',[cx,cy,H,90.,-89.9,v.FOV,0.]); c=vw.cam; R=v.basis(math.degrees(c[3]),math.degrees(c[4]),math.degrees(c[6])); yy,xx=np.mgrid[0:360,0:640]; d=np.stack([(xx+.5-320)/F,(yy+.5-180)/F,np.ones(xx.shape)],-1); P=np.array(c[:3])+(d*vw.z[...,None])@R; ok=vw.z>1; q=P[ok]; i=((q[:,1]-y0)/st).astype(int); j=((q[:,0]-x0)/st).astype(int); r=np.hypot(q[:,0]-cx,q[:,1]-cy); m=(i>=0)&(j>=0)&(i<G.shape[0])&(j<G.shape[1]); i,j,q,r=i[m],j[m],q[m],r[m]; b=r<D[i,j]; G[i[b],j[b]]=q[b,2]; D[i[b],j[b]]=r[b]
eng.close(); np.save(B+'/gmap.npy',G); print(np.isfinite(G).mean(),G[int((-104.75-y0)/st),int((-80-x0)/st)])
