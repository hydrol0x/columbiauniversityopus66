import sys,json,numpy as np,math
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a148f8dad9e26a8b2/tools'); import video_match as vm
PO=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a148f8dad9e26a8b2/poses_mine.json'))
def und(uv):
    f=vm.focal(vm.FOV); q=(np.array(uv,float)-[320,180])/f; p=q.copy()
    for _ in range(12): r2=(p**2).sum(-1,keepdims=True); p=q/(1+vm.K1*r2+vm.K2*r2*r2)
    return p
def raydir(cam,uv): p=und(uv); return np.r_[p,1]@vm.basis(cam[3],cam[4],cam[6])
def hit(cam,uv,ax,val): d=raydir(cam,uv); c=np.array(cam[:3]); t=(val-c[ax])/d[ax]; return c+d*t
if __name__=='__main__':
    cam=PO['476']; print(cam)
    for n,uv in dict(corner_top=(470/4,800/4),capR=(585/4,838/4),capL=(0,840/4),pierblock=(570/4,790/4),lastjointR=(562/4,722/4),lastjointL=(476/4,712/4),wl=(220/4,832/4),wr=(340/4,832/4),wtl=(272/4,215/4),plinthfoot=(585/4,1020/4),step=(690/4,1030/4)).items(): print(n,np.round(hit(cam,uv,0,-54.74),2))
