"""pairs.py OUTDIR [-f frames] [-t tex] [-n] SEC... : renders solved frames, keeps footage (u_SEC.png) and render (OUTDIR/r_SEC.png), prints the scores"""
import sys,os,json,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a96b0cb63142c1c03/tools'); import video_match as v
v.R=os.environ.get('R','/home/user/columbiauniversityopus66/.claude/worktrees/agent-a96b0cb63142c1c03')
B='/tmp/claude-0/s/948675706019/scratchpad/trees'
def main(a):
    out=B+'/'+a[0]; a=a[1:]; fr=2; tex=256; preset='overcast'; env=None
    while a and a[0][0]=='-':
        if a[0]=='-f': fr=int(a[1]); a=a[2:]
        elif a[0]=='-t': tex=int(a[1]); a=a[2:]
        elif a[0]=='-p': preset=a[1]; a=a[2:]
    os.makedirs(out,exist_ok=True); os.makedirs(B+'/u',exist_ok=True); K=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a96b0cb63142c1c03/poses_mine.json')); K.update(json.load(open(B+'/hposes.json'))); eng=v.Engine('/tmp/claude-0/s/948675706019/scratchpad/trees/vm%d'%os.getpid(),tex=tex,frames=fr); T=[]
    sf=out+'/scores.json'; S0=json.load(open(sf)) if os.path.exists(sf) else {}
    for s in a:
        if s not in K: print(s,'no pose'); continue
        u=v.undistort(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s.rstrip('h'))//2+1)),v.FOV,v.K1); cv2.imwrite(f'{B}/u/{s}.png',u); w=eng.shot('s',K[s],preset); cv2.imwrite(f'{out}/{s}.png',w.rgb); np.save(f'{out}/{s}_z.npy',w.z.astype(np.float16)); c,e,_,_=v.score(u,w.rgb); S0[s]=[c,e]; T.append((c,e)); print('%s  colour %.1f  structure %.3f'%(s,c,e),flush=True)
    json.dump(S0,open(sf,'w')); eng.close(); print('mean of %d: colour %.2f structure %.4f'%(len(T),*np.mean(T,0)))
main(sys.argv[1:])
