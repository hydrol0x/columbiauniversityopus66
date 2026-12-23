# cmp.py OUTDIR KEY[,x,y,w,h] ...: film | ours with my own solved cameras (KEY = film:filenumber); one engine for all. AS=preset, EX=scale of our brightness
import sys,os,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4fee554b9c4a0d1a'
os.chdir(W); sys.path.insert(0,S+'cepsr/ba'); a=sys.argv[1:]; sys.argv=['film.py']; sys.path.insert(0,S)
import cam as C
exec(open(S+'film.py').read().split("if __name__")[0])
out=a[0]; os.makedirs(out,exist_ok=True); size(3840,2160); D={}
e=v.Engine('/tmp/claude-0/s/948675706019/scratchpad/cepsr/eng',tex=1024 if os.environ.get('T') else 2048,frames=int(os.environ.get('FR','12')))
for q in a[1:]:
    p=q.split(','); k=p[0]; f,n=k.split(':'); c=list(C.cams().get(k) or C.cam(k)); sec=str(2*(int(n)-1))
    if k not in D: D[k]=(C.img(k),e.shot('s'+k.replace(':','_'),c,os.environ.get('AS') or preset(f,sec)))
    i,o=D[k]; r=[int(x) for x in p[1:]] or [0,0,3840,2160]; x,y,w,h=r; A,B=i[y:y+h,x:x+w],o[y:y+h,x:x+w]
    if w>h*1.2: g=np.vstack([A,np.zeros((8,w,3),np.uint8),B])
    else: g=np.hstack([A,np.zeros((h,8,3),np.uint8),B])
    s=min(1,1900/max(g.shape)); g=cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else g
    name=f"{out}/{f}_{n}"+('_%d_%d'%(x,y) if p[1:] else '')+'.jpg'; cv2.imwrite(name,g); print(name,g.shape)
e.close()
