import sys,os,time,numpy as np,cv2
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0587d1262d757e37'; sys.path.insert(0,R+'/tools'); S='/tmp/claude-0/s/948675706019/scratchpad/'
import cook_walls as W
W.SCAN=S+'walls/src'; W.OUT=S+'texstone/pv'; os.makedirs(W.OUT,exist_ok=True); W.N=int(os.environ.get('N',1024))
_s=W.scanf; _j=W.joints
def scanf(n,z,even):
    f=f'{S}texstone/cache_{n}_{z}_{even}.npy'
    if not os.path.exists(f): np.save(f,_s(n,z,even))
    return np.load(f)
W.scanf=scanf
if __name__=='__main__':
    t=time.time()
    if sys.argv[1]=='cache': scanf('th_sandstone_blocks_008',2816,40); print('t',time.time()-t)
    else:
        cv2.setNumThreads(1)
        for n in sys.argv[1:]:
            T=1600*W.N/2048; k=W.N/2048
            fl=W.flecks; W.flecks=lambda c,*a,**q: fl(int(c*k*k),*a,**q); nz=W.noise; W.noise=lambda c,seed,o=4,g=.5,size=None,ax=1: nz(max(1,int(round(c*k))),seed,o,g,W.N,ax)
            getattr(W,n)({'limestone':4,'terracotta':25}[n],n,T,{'limestone':11,'terracotta':61}[n]); W.flecks=fl; W.noise=nz; print(n,time.time()-t)
