"""pr.py OUT H film:second:x:y:z:half ... : film | ours, square cut around a point (x y z, half = metres shown each way)"""
import sys,json,math,subprocess,cv2,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/'; W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0'; sys.path[:0]=[W+'/tools']
import video_match as v
P={}
def und(im,fov):
    w,h=im.shape[1],im.shape[0]; f=v.focal(fov); y,x=np.mgrid[0:h,0:w].astype(np.float32); k=w/640.; p=np.stack([(x/k-320)/f,(y/k-180)/f],-1); q=v.distort(p,v.K1)*f; return cv2.remap(im,((q[...,0]+320)*k).astype(np.float32),((q[...,1]+180)*k).astype(np.float32),cv2.INTER_LINEAR)
def pose(n,k):
    if n not in P: P[n]=json.load(open(S+'refvid/%s.poses.json'%n))
    return list(P[n][k])
AP=json.load(open(S+'st/apose.json')); AP.update({'tour'+k:v_ for k,v_ in json.load(open(W+'/poses_mine.json')).items()})
WHO=dict(jeff=(-86.32,-145.44,43.1,1.6),ham=(85.95,-145.52,43.1,1.6),mart=(45.21,152.99,48.6,2.),thinker=(86.2,-39.8,48.,2.),pan=(-55,-30.35,47.4,1.9),moore=(140.82,-18.93,49.7,1.9),lion=(-48.64,60.98,48.9,2.2),lhead=(-47.5,60.95,48.6,.7),bel=(158.15,-64.5,60.6,5.4),gate=(158.15,-64.5,57,9),alma=(-.15,-52.9,47.6,2.6),aface=(-.15,-53.1,48.75,.75),aped=(-.15,-54.1,46.75,1.35),lampa=(-116.95,-108.24,44.75,.75),lampb=(-116.95,-102.22,44.75,.75),abel=(-.15,-53.4,48.2,1.5))
out,h=sys.argv[1],int(sys.argv[2]); L=[]; J=[]
for i,q in enumerate(sys.argv[3:]):
    a=q.split(':'); n,k,who=a[:3]; x,y,z,m=WHO[who]
    if len(a)>3: m=float(a[3])
    c=AP[n+k] if n+k in AP and n!='alu' else pose(n,k) if n!='alu' else [-60.5,-30.4,47.2,0,2,45,0]; nm='%s_%d'%(out,i); L.append('%s %s '%(nm,v.light(int(k)) if n=='tour' else os.environ.get('SUN','overcast'))+' '.join('%.4f'%t for t in c)); J.append((nm,n,k,who,c,(x,y,z,m)))
open(S+'st/%s.arg'%out,'w').write(' '.join(sys.argv[3:])); open(S+'st/%s.txt'%out,'w').write('\n'.join(L)+'\n'); os.makedirs(S+'st/r',exist_ok=True)
r=subprocess.run([S+'r','xvfb-run','-a','-s','-screen 0 1280x800x24','./build/morningside','--tex','2048','--shots',S+'st/%s.txt'%out,S+'st/r','--size','2560','1440','--frames','16'],cwd=W,capture_output=True,text=True); print((r.stdout+r.stderr)[-200:]); rows=[]
for nm,n,k,who,c,(x,y,z,m) in J:
    f=[S+'st/r/'+nm+e for e in ('.png','.jpg','.ppm') if os.path.exists(S+'st/r/'+nm+e)]
    if not f: print('missing',nm); continue
    o=cv2.imread(f[0]); im=cv2.imread(S+('refvid/%s/f_%04d.jpg'%(n,int(k)//2+1) if n!='alu' else 'refvid/alumni/f_0155.jpg')); T=[]
    if n=='tour': im=und(im,c[5])
    for t,kk in ((im,0.),(o,0.)):
        px,zz=v.project(np.array([[x,y,z]]),c,kk); s=t.shape[1]/640; e=m*v.focal(c[5])/zz[0]*s; cx,cy=px[0]*s; M=np.array([[h/2/e,0,h/2-cx*h/2/e],[0,h/2/e,h/2-cy*h/2/e]]); T.append(cv2.warpAffine(t,M,(h,h),flags=cv2.INTER_AREA if e*2>h else cv2.INTER_CUBIC))
    cv2.putText(T[0],'%s %s %s'%(who,n,k),(6,22),0,.6,(0,0,255),2); rows.append(np.hstack(T))
nc=2 if len(rows)>3 else 1
while len(rows)%nc: rows.append(rows[-1]*0)
cv2.imwrite(S+'st/%s.jpg'%out,np.vstack([np.hstack(rows[i:i+nc]) for i in range(0,len(rows),nc)]),[1,88])
