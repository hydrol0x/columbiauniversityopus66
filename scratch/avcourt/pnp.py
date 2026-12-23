import sys,os,math,numpy as np,cv2; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S)
os.chdir('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0bfdba890d5ebb32'); sys.path.insert(0,'tools'); import video_match as v
v.W,v.H=3840,2160
def pose(P,u,fov=39.3,fit=False):
    P=np.array(P,float); u=np.array(u,float); best=None
    for fv in (np.arange(36,43,.25) if fit else [fov]):
        f=v.focal(fv); K=np.array([[f,0,1920],[0,f,1080],[0,0,1]]); ok,rv,tv=cv2.solvePnP(P,u,K,None,flags=cv2.SOLVEPNP_SQPNP); rv,tv=cv2.solvePnPRefineLM(P,u,K,None,rv,tv)
        Rm=cv2.Rodrigues(rv)[0]; pos=(-Rm.T@tv).ravel(); fw=Rm[2]; yaw=math.degrees(math.atan2(fw[1],fw[0])); pit=math.degrees(math.asin(fw[2])); b0=v.basis(yaw,pit,0); roll=math.degrees(math.atan2(np.dot(Rm[0],b0[1]),np.dot(Rm[0],b0[0])))
        for s in (roll,-roll):
            c=[*pos,yaw,pit,fv,s]; e=np.linalg.norm(v.project(P,c)[0]-u,axis=1); 
            if best is None or np.median(e)<best[0]: best=(np.median(e),c,e)
    return best
