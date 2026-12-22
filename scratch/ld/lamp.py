# video_match: 1080p crops round lamp globes, film and render
import sys,os,json,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=os.getcwd(); sys.path.insert(0,R+'/tools'); import video_match as v
out,gi=sys.argv[1],int(sys.argv[2]); os.makedirs(out,exist_ok=True); P=json.load(open(S+'refvid/tour.poses.json')); v.FOV,v.K1,v.K2=json.load(open(S+'refvid/lens.json')).get('tour',[55.5,-.08,.01]); v.W,v.H=1920,1080
e=v.Engine('/tmp/lp%d'%os.getpid(),tex=512,frames=12)
for s in sys.argv[3].split(','):
    w=e.shot('s',P[s],v.light(s)); m=((w.id[...,0].astype(int)-1)==gi).astype(np.uint8); n,_,st,c=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((5,5),np.uint8)))
    i=cv2.imread(S+'refvid/tour/f_%04d.jpg'%(int(s)//2+1)); hi=i.shape[1]; u=v.undistort(cv2.resize(i,(1920,1080),interpolation=cv2.INTER_AREA),v.FOV,v.K1); k=0
    for a,p in sorted(zip(st[1:],c[1:]),key=lambda q:-q[0][4])[:3]:
        r=np.sqrt(a[4]/np.pi)
        if r<7 or not(150<p[0]<1770 and 150<p[1]<930): continue
        x,y=map(int,p); np.savez_compressed(f'{out}/{int(s):04d}_{k}.npz',film=u[y-150:y+150,x-150:x+150],ours=w.rgb[y-150:y+150,x-150:x+150],r=r,src=hi); k+=1
    if os.environ.get('FULL'): cv2.imwrite(f'{out}/{int(s):04d}.jpg',np.vstack([u,w.rgb]),[1,93])
e.close()
