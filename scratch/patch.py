#!/usr/bin/env python3
"""patch.py MATERIAL[,MATERIAL] OUT.jpg [N] [SEC,SEC..]  - flat, true-scale cut-outs of a material: film | our render, side by side, with statistics.
Uses the frames already rendered in full/ (or the folder in $FULL), so it needs no queue. Every row is one surface seen from the front, N rows, best (closest, most frontal) first."""
import sys,os,re,glob,json,math,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=os.environ.get('REPO','/home/user/columbiauniversityopus66'); sys.path.insert(0,R+'/tools'); import video_match as v
FULL=os.environ.get('FULL',S+'full/'); names=re.findall(r'M_[A-Z0-9_]+',re.search(r'enum Mat[^{]*\{(.*?)\}',open(R+'/src/world.h').read(),re.S).group(1)); names=[n for i,n in enumerate(names) if n!='M_LAYERS']
names=[]; k=0
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open(R+'/src/world.h').read()),re.S).group(1).split(','):
    t=t.strip()
    if not t: continue
    n=t.split('=')[0].strip()
    if n=='M_LAYERS': continue
    if n!='M_COUNT': names.append(n)
want=[names.index(m if m.startswith('M_') else 'M_'+m) for m in sys.argv[1].split(',')]; out=sys.argv[2]; N=int(sys.argv[3]) if len(sys.argv)>3 else 8; only=set(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 else None
K={int(s):p for s,p in json.load(open(os.environ.get('POSES',S+'poses_pool.json'))).items()}; sc={int(l.split()[0]):float(l.split()[2]) for l in open(FULL+'scores.txt')}; C=[]
H,W=360,640; yy,xx=np.mgrid[0:H,0:W]
for f in sorted(glob.glob(FULL+'[0-9]*.npz')):
    s=int(os.path.basename(f)[:-4])
    if s not in K or (only and s not in only) or sc.get(s,1)>.80: continue
    n=np.load(f); ids=n['id'][...,0].astype(int)-1 if n['id'].ndim==3 else n['id'].astype(int)-1; z=n['z']/50.; m=np.isin(ids,want)&(z>0)
    if m.sum()<900: continue
    P=v.unproject(np.stack([xx.ravel()+.5,yy.ravel()+.5],1).astype(float),z.ravel().astype(float),K[s]).reshape(H,W,3)
    for w in (96,64,40):
        ok=cv2.boxFilter(m.astype(np.float32),-1,(w,w),normalize=True)
        for cy in range(w//2,H-w//2,w//3):
            for cx in range(w//2,W-w//2,w//3):
                if ok[cy,cx]<.93: continue
                q=P[cy-w//2:cy+w//2:4,cx-w//2:cx+w//2:4].reshape(-1,3); mm=m[cy-w//2:cy+w//2:4,cx-w//2:cx+w//2:4].ravel(); q=q[mm]; c=q.mean(0); u,sv,vt=np.linalg.svd(q-c,full_matrices=False); nr=vt[2]
                if sv[2]/math.sqrt(len(q))>.05: continue
                d=np.array(K[s][:3])-c; dist=np.linalg.norm(d); cs=abs(nr@d)/dist
                if cs<.22: continue
                C.append((dist/v.focal(K[s][5])/cs**.5/(w**.35),s,c,nr if nr@d>0 else -nr,dist/v.focal(K[s][5]),w,cs))
C.sort(key=lambda t:t[0]); pick=[]
for c in C:
    if sum(p[1]==c[1] for p in pick)>=2 or any(p[1]==c[1] and np.linalg.norm(p[2]-c[2])<c[4]*c[5] for p in pick): continue
    pick.append(c)
    if len(pick)>=N: break
rows=[]; T=[]
for q,s,c,nr,mpp,w,cs in pick:
    side=np.clip(mpp*w*1.0,.5,8); r=side/320; up=np.array([0,0,1.]) if abs(nr[2])<.7 else np.array([math.cos(K[s][3]),math.sin(K[s][3]),0]); up=up-nr*(up@nr); up/=np.linalg.norm(up); rt=np.cross(up,nr)
    g=(np.arange(320)+.5-160)*r; G=c+g[None,:,None]*rt-g[:,None,None]*up; uv,_=v.project(G.reshape(-1,3),K[s])[:2] if isinstance(v.project(G.reshape(-1,3),K[s]),tuple) else (v.project(G.reshape(-1,3),K[s]),0); mp=(uv.reshape(320,320,2)-.5).astype(np.float32)
    i=cv2.imread(FULL+(f'{s:04d}.png' if os.path.exists(FULL+f'{s:04d}.png') else f'{s}.png')); a,b=[cv2.remap(x,mp[...,0],mp[...,1],cv2.INTER_CUBIC,borderValue=(0,0,0)) for x in (i[:,:640],i[:,640:])]
    L=lambda x:np.log(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32)/255+.02); st=[]
    for k in (2,5,12,30,70): bd=lambda x:(cv2.GaussianBlur(L(x),(0,0),k)-cv2.GaussianBlur(L(x),(0,0),k*2.2))[40:-40,40:-40].std(); st.append((k*r*4,bd(a),bd(b)))
    ch=[np.std((lambda l:np.stack([l[...,1],l[...,2]]))(cv2.cvtColor(cv2.GaussianBlur(x,(0,0),3),cv2.COLOR_BGR2LAB).astype(float))[:,40:-40,40:-40],axis=(1,2)) for x in (a,b)]
    T.append(st); print(f's{s} at ({c[0]:.1f},{c[1]:.1f},{c[2]:.1f}) {side:.2f} m wide, {mpp*1000:.0f} mm/pixel, facing {cs:.2f} | film',np.median(a.reshape(-1,3),0)[::-1].round(),'ours',np.median(b.reshape(-1,3),0)[::-1].round(),'| contrast by size',' '.join(f'{x*100:.0f}cm {p:.3f}/{q_:.3f}' for x,p,q_ in st),'| colour spread a,b film',ch[0].round(1),'ours',ch[1].round(1))
    gain=lambda x:np.clip(x.astype(np.float32)*(118/max(20,np.median(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)))),0,255).astype(np.uint8); t=np.hstack([a,b,gain(a),gain(b)]); cv2.putText(t,f's{s} {side:.2f} m  film | ours | same, equal brightness',(6,16),0,.45,(0,255,255),1); rows.append(t)
if rows: cv2.imwrite(out,np.vstack(rows)); print('contrast ratio ours/film (median):',[round(float(np.median([t[k][2]/max(t[k][1],1e-3) for t in T])),2) for k in range(5)],'fine to coarse')
else: print('no usable patch')
