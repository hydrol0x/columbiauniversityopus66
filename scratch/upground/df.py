# df.py film:sec U V [film:sec U V ...] (4K px) : foot on the model's level z0
import json,sys,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools') if 0 else sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad8c2b06a2be114b3/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'; L=json.load(open(S+'lens.json')); PP={}
def cam(f,s):
    if f not in PP: PP[f]=json.load(open(S+f+'.poses.json'))
    return PP[f][str(s)]
def dray(f,s,U,V):
    v.W,v.H=3840,2160; v.FOV,v.K1,v.K2=L.get(f,[55.5,-.08,.01]); c=cam(f,s); p=np.array([[(U-1920)/v.focal(c[5]),(V-1080)/v.focal(c[5])]]); q=p.copy()
    K1,K2=v.K1,v.K2
    try:
        for _ in range(20): r2=(q**2).sum(); q=p/(1+K1*r2+K2*r2*r2)
    except Exception: pass
    return c,np.array([q[0,0],q[0,1],1])@v.basis(c[3],c[4],c[6])
def ft(f,s,U,V,z=46.45): c,r=dray(f,s,U,V); t=(z-c[2])/r[2]; return round(float(c[0]+r[0]*t),2),round(float(c[1]+r[1]*t),2)
if __name__=='__main__':
    a=sys.argv[1:]
    for i in range(0,len(a),3): f,s=a[i].split(':'); print(a[i],a[i+1],a[i+2],ft(f,int(s),float(a[i+1]),float(a[i+2])),[round(float(x),1) for x in cam(f,int(s))[:4]])
