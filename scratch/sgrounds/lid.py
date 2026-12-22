import sys,os,numpy as np
R=os.environ.get('REPO','/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae980815f71cc2e63')
sys.path.insert(0,R+'/tools'); import campus_layout as L
from shapely import contains_xy
G=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy'); print(G.shape)
def model(X):
    z=np.full(len(X),np.nan); m=np.full(len(X),'',object)
    for s,zn,g in L.S:
        k=contains_xy(g,X[:,0],X[:,1])
        if k.any(): f=L.ZF[zn]; z[k]=[f(a,b) for a,b in X[k,:2]]; m[k]=s+'/'+zn
    for s in L.STAIRS:
        r=s['r']; k=(X[:,0]>r[0])&(X[:,0]<r[2])&(X[:,1]>r[1])&(X[:,1]<r[3]); z[k]=np.nan
    return z,m
if __name__=='__main__':
    x0,y0,x1,y1,st=map(float,sys.argv[1:6]); k=(G[:,0]>x0)&(G[:,0]<x1)&(G[:,1]>y0)&(G[:,1]<y1); X=G[k]; z,m=model(X); d=X[:,2]-z
    xs=np.arange(x0,x1,st); ys=np.arange(y1,y0,-(float(sys.argv[6]) if len(sys.argv)>6 else st)); sy=(float(sys.argv[6]) if len(sys.argv)>6 else st)
    mode=sys.argv[7] if len(sys.argv)>7 else 'd'
    print('      '+''.join(f'{x:6.0f}' for x in xs))
    for y in ys:
        row=''
        for x in xs:
            q=(X[:,0]>=x)&(X[:,0]<x+st)&(X[:,1]<=y)&(X[:,1]>y-sy)&np.isfinite(d); v=d if mode=='d' else X[:,2] if mode=='l' else z
            row+=f'{np.median(v[q])*(100 if mode=="d" else 1):6.{0 if mode=="d" else 2}f}' if q.sum()>=1 else '     .'
        print(f'{y:6.1f}'+row)
