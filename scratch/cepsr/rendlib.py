import sys,json,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S+'cepsr/ba'); sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4fee554b9c4a0d1a/tools'); import cam as C
def film(n):
    if n.startswith('p_'):
        import video_match as v; f,s=n[2:].rsplit('_',1); L=json.load(open(S+'refvid/lens.json')); i=cv2.imread(f'{S}refvid/{f}/f_{int(s)//2+1:04d}.jpg'); i=i if i.shape[1]==3840 else cv2.resize(i,(3840,2160)); v.W,v.H=3840,2160; fo,k1=L.get(f,[55.5,-.08])[:2]; return v.undistort(i,fo,k1)
    return C.img(n.replace('_',':'))
