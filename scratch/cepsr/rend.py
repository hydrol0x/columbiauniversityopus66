# rend.py OUTDIR PRESET KEY[,x,y,w,h] ...: renders my solved cameras through the slot, then film | ours. KEY film:FILENUMBER, or @film:SECOND for the pose of refvid, or name=x/y/z/yaw/pitch/fov (ours only)
import sys,os,json,subprocess,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; W=os.environ.get('TREE','/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4fee554b9c4a0d1a'); sys.path.insert(0,S+'cepsr/ba'); av=sys.argv[1:]; sys.argv=['x']; import cam as C
out,pre=av[0].rstrip('/'),av[1]; os.makedirs(out,exist_ok=True); cs=C.cams(); K={}; full=os.environ.get('HD') is None; w0,h0=(3840,2160) if full else (1920,1080)
def pose(k):
    if '=' in k: return [float(q) for q in k.split('=')[1].split('/')]
    if k[0]=='@': f,s=k[1:].split(':'); c=json.load(open(f'{S}refvid/{f}.poses.json'))[s]; return c
    return cs[k] if k in cs else C.cam(k)
def nm(k): return k.split('=')[0].replace(':','_').replace('@','p_')
for q in av[2:]: K.setdefault(q.split(',')[0],[]).append([int(v) for v in q.split(',')[1:]])
R=out+'/raw'; os.makedirs(R,exist_ok=True); open(R+'/shots.txt','w').write(''.join(f"{nm(k)} {pre} "+' '.join('%.4f'%v for v in (list(pose(k))+[0]*7)[:7])+'\n' for k in K))
if not os.environ.get('SKIP'):
    r=subprocess.run([S+'slot','./build/morningside','--tex',os.environ.get('TX','2048'),'--shots',R+'/shots.txt',R,'--size',str(w0),str(h0),'--frames',os.environ.get('FR','12')],cwd=W,capture_output=True,text=True); t=r.stdout+r.stderr
    for l in t.split('\n'):
        if 'error' in l.lower() or l.startswith('static') or 'no proto' in l: print(l[:300])
def film(k):
    if '=' in k: return None
    if k[0]=='@':
        f,s=k[1:].split(':'); kk=f'{f}:{int(s)//2+1}'
        sv=C.LENS; L=json.load(open(S+'refvid/lens.json')); i=cv2.imread(f'{S}refvid/{f}/f_{int(s)//2+1:04d}.jpg'); i=i if i.shape[1]==3840 else cv2.resize(i,(3840,2160)); import video_match as v; v.W,v.H=3840,2160; fo,k1=L.get(f,[55.5,-.08])[:2]; return v.undistort(i,fo,k1)
    return C.img(k)
sys.path.insert(0,W+'/tools')
for k,cr in K.items():
    o=cv2.imread(f'{R}/{nm(k)}.jpg'); i=film(k)
    if o is None: print('no picture',k); continue
    if o.shape[1]!=3840 and i is not None: o=cv2.resize(o,(3840,2160),interpolation=cv2.INTER_CUBIC)
    for r in cr:
        x,y,w,h=r or [0,0,o.shape[1],o.shape[0]]; B=o[y:y+h,x:x+w]; g=B
        if i is not None: A=i[y:y+h,x:x+w]; g=np.vstack([A,np.zeros((8,w,3),np.uint8),B]) if w>h*1.25 else np.hstack([A,np.zeros((h,8,3),np.uint8),B])
        s=min(1,1900/max(g.shape)); g=cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else g; n=f'{out}/{nm(k)}'+('_%d_%d'%(x,y) if r else '')+'.jpg'; cv2.imwrite(n,g,[1,90]); print(n)
