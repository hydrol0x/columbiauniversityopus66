# let.py pick PATTERN N [MAXPX]  -> picks.json ; let.py list -> shot list ; let.py sheet OUT cols W RENDERDIR name... : film | ours
import sys,re,json,math,os; S='/tmp/claude-0/s/948675706019/scratchpad/'; O=S+'lettering/'
sys.argv,A=['x'],sys.argv[1:]; os.chdir('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a26177879233e5b15'); sys.path.insert(0,S); import film as F, numpy as np, cv2; v=F.v
def items(pat):
    R=re.compile(pat); out=[]
    for l in open(O+'inst.txt'):
        if not l.startswith('INST'): continue
        f=l.split()
        if not R.fullmatch(f[1]): continue
        x,y,z,yaw,sc,_,x0,y0,z0,x1,y1,z1=map(float,f[2:]); a=math.radians(yaw); cx,cz=(x0+x1)/2*sc,(z0+z1)/2*sc; w=max((x1-x0),(z1-z0)*1.2)*sc; yy=y0*sc
        out.append((f[1],np.array([x+cx*math.cos(a)-yy*math.sin(a),y+cx*math.sin(a)+yy*math.cos(a),z+cz]),np.array([math.sin(a),-math.cos(a),0]),w))
    return out
def pick(pat,N,both=False,near=1.):
    z=np.load(F.REF+'index.npz'); P=F.poses('tour'); F.lens('tour'); F.size(3840,2160); ss,X=z['tour_s'],z['tour_x']; res=[]
    seen={}
    for n,p,nn,w in items(pat):
        rows=[]
        for i,s in enumerate(ss):
            c=P[str(s)]; d=np.array(c[:3])-p; r=np.linalg.norm(d); cs=float(np.dot(d,nn)/r) if 'lying' not in pat else 1
            if both: cs=abs(cs)
            if cs<.12 or r>140 or r<.6: continue
            uv,dd=v.project(p[None],c); u,q=uv[0]
            if dd[0]<.4 or not(60<u<3780 and 40<q<2120): continue
            gx,gy=int(u/24),int(q/24); xx=X[i,max(0,gy-1):gy+2,max(0,gx-1):gx+2].reshape(-1,3); dq=np.linalg.norm(xx-np.array(c[:3]),axis=1)
            if np.nanmax(np.where(np.isfinite(dq),dq,9e9))<r*.93-.4: continue
            ppm=v.focal(c[5])/r; rows.append((ppm*cs**.6,int(s),u,q,ppm*w,ppm))
        rows.sort(reverse=True); got=[]
        for t in rows:
            if all(abs(t[1]-g[1])>4 for g in got): got.append(t)
            if len(got)>=N: break
        for t in got: res.append((n,t[1],float(t[2]),float(t[3]),float(t[4]),float(t[5]),p.round(2).tolist()))
    return res
def film(s):
    f=F.REF+'tour/f_%04d.jpg'%(s//2+1)
    if os.path.exists(f): return F.film('tour',str(s))
    i=cv2.resize(cv2.imread(S+'all/f_%04d.jpg'%(s//2+1)),(3840,2160),interpolation=cv2.INTER_CUBIC); F.size(3840,2160); return v.undistort(i,v.FOV,v.K1)
F.lens('tour'); k=A[0]
if k=='pick':
    r=pick(A[1],int(A[2]),len(A)>3 and A[3]=='both'); json.dump(r,open(O+'picks_%s.json'%(A[4] if len(A)>4 else 'x'),'w'))
    for t in r: print('%-24s %5d  at %5.0f %5.0f  %5.0f px wide  %4.0f px/m  %s'%(*t[:6],t[6]))
if k=='list':
    P=F.poses('tour'); secs=sorted({t[1] for g in A[1:] for t in json.load(open(O+'picks_%s.json'%g))})
    for s in secs: print('t%04d'%s,v.light(s),' '.join('%.4f'%q for q in P[str(s)]))
if k=='sheet':      # sheet OUT cols W DIR set [minpx] [from to]
    o,cols,W,D,g=A[1],int(A[2]),int(A[3]),A[4],A[5]; T=json.load(open(O+'picks_%s.json'%g)); a,b=(int(A[6]),int(A[7])) if len(A)>7 else (0,999); C={}; tiles=[]
    for n,s,u,q,w,ppm,p in T[a:b]:
        if s not in C: C[s]=(film(s),cv2.imread(f'{D}/t{s:04d}.jpg'))
        f,r=C[s]; cw=int(min(1600,max(140,w*1.5))); ch=int(cw*.62); x=int(min(max(0,u-cw/2),3840-cw)); y=int(min(max(0,q-ch/2),2160-ch)); H=int(W*.62); it=[cv2.resize(i[y:y+ch,x:x+cw],(W,H),interpolation=cv2.INTER_CUBIC if cw<W else cv2.INTER_AREA) if i is not None else np.zeros((H,W,3),np.uint8) for i in (f,r)]
        cv2.putText(it[0],f'{n} {s}s {cw}px',(6,16),0,.5,(0,0,0),3); cv2.putText(it[0],f'{n} {s}s {cw}px',(6,16),0,.5,(0,255,255),1); tiles.append(np.hstack(it+[np.zeros((H,6,3),np.uint8)]))
        if len(C)>40: C.pop(next(iter(C)))
    while len(tiles)%cols: tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(o,np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0,len(tiles),cols)]),[1,90]); print(len(tiles))
