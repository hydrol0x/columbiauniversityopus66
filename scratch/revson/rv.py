# rv.py OUT.jpg "SEC X Y Z YAW [PITCH]" : like video_match solve, but the eye height is free and ground pixels are ignored.  bare SEC reuses; "SEC!" = reuse + no overlay
import sys,os,json; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/tools')
import video_match as vm; from video_match import *
S='/tmp/claude-0/s/948675706019/scratchpad/'; PF=os.environ['POSES']
fit0=vm.fit
FREE=os.environ.get('FREE','1')=='1'; XC=None
def fit2(P,uv,cam,k,free_fov,w=None,iters=40,ground=None):
    if FREE: ground=None
    return fit0(P,uv,cam,k,free_fov,w=w0sel(P,cam),iters=iters,ground=ground)
def w0sel(P,cam):
    d=np.linalg.norm(P-np.array(cam[:3]),axis=1); w=np.ones(len(P))
    if FREE: w[P[:,2]<49.3]=.02
    w[d<5]=.05
    if XBOX: 
        for x0,y0,x1,y1 in XBOX: w[(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)]=.02
    return w
XBOX=[tuple(map(float,b.split(','))) for b in os.environ.get('IGN','').split(';') if b]
vm.fit=fit2
load=lambda: json.load(open(PF)) if os.path.exists(PF) else {}
if __name__=='__main__':
    eng=Engine(S+'revson/eng%d'%os.getpid(),tex=int(os.environ.get('TEX','256')),frames=int(os.environ.get('FR','1'))); rows=[]
    for q in sys.argv[2:]:
        v=q.split(); s=int(v[0]); img=cv2.imread(S+'all/f_%04d.jpg'%(s//2+1))
        if len(v)>1:
            r=vm.solve(eng,img,[float(v[1]),float(v[2]),float(v[3]),float(v[4]),float(v[5]) if len(v)>5 else 6,FOV],k=K1,name='s'); cam=r['cam']; ok=r['ok']
            print(s,'OK' if ok else 'no',r['inl'],r['n'],'med %.1f'%r['res'],np.round(cam,2),flush=True)
            if ok: K=load(); K[str(s)]=[round(float(x),3) for x in cam]; json.dump(K,open(PF,'w'),indent=0)
        else: cam=np.array(load()[str(s)])
        w=eng.shot('s',cam); u=undistort(img,FOV,K1); rows.append(np.hstack([u,overlay(u,w),w.rgb]))
    cv2.imwrite(sys.argv[1],np.vstack(rows)); eng.close()
