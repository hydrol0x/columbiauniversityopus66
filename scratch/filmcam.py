"""filmcam.py track FILM [PROCS] [air]   solve every frame of refvid/FILM (runs on the rented machine), outwards from the solved cameras in refvid/FILM.poses.json.
Each frame is matched with its solved neighbours in the film (photo to photo, depth from the model) and with a render of the model; paving, turf, hedges and bark do not count in the latter because they look alike everywhere.
Writes refvid/FILM.poses.json {second: [x y z yaw pitch fov roll]} and refvid/FILM.fit.json {second: [facade points within 4 px, facade points, median px, photo points within 4 px, eye height]}"""
import sys,os,json,time,math,re,multiprocessing as mp,numpy as np,cv2
R=os.getcwd() if os.path.exists('build/morningside') and os.path.exists('tools/video_match.py') else '/home/user/columbiauniversityopus66'; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,R+'/tools'); os.environ.setdefault('ELOFTR',S+'match/eloftr_outdoor_opt.onnx')
import video_match as v
LENS=json.load(open(S+'refvid/lens.json')) if os.path.exists(S+'refvid/lens.json') else {}
NAMES=[x.strip().split('=')[0].strip() for x in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open(R+'/src/world.h').read()),re.S).group(1).split(',') if x.strip()]; NAMES=[n for n in NAMES if n not in('M_LAYERS','M_COUNT')]
LOOSE={i+1 for i,n in enumerate(NAMES) if re.search('HERRING|HEX|LAWN|HEDGE|BARK|DECKBRICK|JURA|CONCRETE|ASPHALT|SIDEWALK|SOIL|MULCH|LEAF|LEAVES|IVY|GRAVEL|PAVER|FROST|FABRIC|TREE|NEEDLE|WATER|SKY',n)}
def lens(film): return LENS.get(film,[55.5,-.08,.01])
def pic(film,s): i=cv2.imread(f'{S}refvid/{film}/f_{s//2+1:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_4); return None if i is None else cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA)
def flat(film,s): fov,k1,k2=lens(film); v.K2=k2; i=pic(film,s); return None if i is None else v.undistort(i,fov,k1)
def lit(i,p): x,y=np.clip(p.astype(int),2,[v.W-3,v.H-3]).T; return i.max(-1)[y,x]>3
def degs(c): c=np.array(c,float).copy(); c[[3,4,6]]=np.degrees(c[[3,4,6]]); return c
def fine(p,sc=1.): return p
def pnp(P,u,fov):
    K=np.array([[v.focal(fov),0,v.W/2],[0,v.focal(fov),v.H/2],[0,0,1]]); ok,rv,tv,inl=cv2.solvePnPRansac(P.astype(np.float64),u.astype(np.float64),K,None,reprojectionError=5.,iterationsCount=2500,confidence=.999,flags=cv2.SOLVEPNP_SQPNP)
    if not ok or inl is None or len(inl)<20: return None
    Rm=cv2.Rodrigues(rv)[0]; pos=(-Rm.T@tv).ravel(); fw=Rm[2]; yaw=math.degrees(math.atan2(fw[1],fw[0])); pit=math.degrees(math.asin(np.clip(fw[2],-1,1))); b0=v.basis(yaw,pit,0); roll=math.degrees(math.atan2(np.dot(Rm[0],b0[1]),np.dot(Rm[0],b0[0]))); best=None
    for s in(roll,-roll): c=np.array([*pos,yaw,pit,fov,s]); e=np.median(np.linalg.norm(v.project(P,c)[0]-u,axis=1)[inl[:,0]]); best=(e,c) if best is None or e<best[0] else best
    return best[1],len(inl)
def solve(eng,img,links,start,fov,aerial=False,rounds=3,pre='overcast'):
    """img: lens removed. links: [(photo, camera)] of solved frames, any film; start: camera guess or None"""
    A=[];cam=None if start is None else np.array(start,float)
    for im,c in links:
        w=eng.shot('n',c,pre); p,q,_=v.match(im,img); 
        if len(p)<40: continue
        xi,yi=np.clip(p.astype(int),0,[v.W-1,v.H-1]).T; z=w.z[yi,xi]; g=(z>.6)&(z<(900 if aerial else 250))&lit(im,p)&lit(img,q)
        if g.sum()>=40: A.append((v.unproject(p[g],z[g].astype(float),degs(w.cam)),q[g]))
    if A:
        P=np.concatenate([a for a,_ in A]); u=np.concatenate([b for _,b in A]); r=pnp(P,u,fov)
        if r is not None and (cam is None or np.linalg.norm(r[0][:3]-cam[:3])<25 or r[1]>200): cam=r[0]
    if cam is None: return None
    for it in range(rounds):
        w=eng.shot('p',cam,pre); at=degs(w.cam); gz=None if aerial else w.ground; p,q,_=v.match(w.rgb,img); xi,yi=np.clip(p.astype(int),0,[v.W-1,v.H-1]).T; z=w.z[yi,xi]; m=w.id[yi,xi,0]; g=(z>.6)&(z<900)&lit(img,q)&~np.isin(m,list(LOOSE)); Pm=v.unproject(p[g],z[g].astype(float),at); um=q[g]; PP=[Pm];uu=[um];ww=[np.ones(len(Pm))]
        for a,b in A: PP.append(a); uu.append(b); ww.append(np.full(len(a),min(1.,.6*max(len(Pm),60)/len(a))))
        P=np.concatenate(PP); u=np.concatenate(uu); W=np.concatenate(ww)
        if len(P)<40: return None
        ini=[at]; r=pnp(Pm,um,fov) if g.sum()>60 else None
        if r is not None and np.linalg.norm(r[0][:3]-at[:3])<(60 if aerial else 15): ini.append(r[0])
        c2=[v.fit(P,u,c,0.,0,w=W,ground=gz) for c in ini]; cam2=max(c2,key=lambda c:(W*(c[2]<4)).sum())[0]; e=lambda P,u:np.linalg.norm(v.project(P,cam2)[0]-u,axis=1) if len(P) else np.zeros(0); em=e(Pm,um); ea=[e(a,b) for a,b in A]; d=np.linalg.norm(cam2[:3]-at[:3]); cam=cam2
        if d<.06 and it: break
    n4=int((em<4).sum()); pa=max([int((x<4).sum()) for x in ea] or [0]); eye=1.6 if aerial else float(cam[2]-w.ground); med=float(np.median(em[em<12])) if (em<12).any() else 99.
    ok=(n4>=60 and n4>.3*len(em) or n4>=25 and pa>=200 and n4>.2*len(em)) and (aerial or .75<eye<3.)
    return dict(cam=[round(float(x),3) for x in cam],fit=[n4,len(em),round(med,2),pa,round(eye,2)],ok=bool(ok))
def lerp(a,b,t): a,b=np.array(a),np.array(b); d=b-a; d[3]=(d[3]+180)%360-180; return a+d*t
def work(film,q,out,aerial,wid):
    fov=lens(film)[0]; eng=v.Engine(f'/tmp/fc_{film}_{wid}')
    while (j:=q.get()) is not None:
        s,near,start=j; img=flat(film,s); r=None
        if img is not None:
            try: r=solve(eng,img,[(flat(film,n),c) for n,c in near],start,fov,aerial)
            except Exception as e: print('Error',film,s,repr(e)[:200],flush=True); eng.close(); eng=v.Engine(f'/tmp/fc_{film}_{wid}')
        out.put((s,r))
    eng.close()
def track(film,procs=5,aerial=False):
    PF=f'{S}refvid/{film}.poses.json'; FF=f'{S}refvid/{film}.fit.json'; P={int(k):w for k,w in json.load(open(PF)).items()}; fit={int(k):w for k,w in json.load(open(FF)).items()} if os.path.exists(FF) else {}
    N=len([f for f in os.listdir(S+'refvid/'+film) if f.endswith('.jpg')]); allS=[2*i for i in range(N)]; tried={}; busy=set(); q=mp.Queue(); out=mp.Queue(); ps=[mp.Process(target=work,args=(film,q,out,aerial,i)) for i in range(procs)]; [p.start() for p in ps]; t0=last=time.time(); new=0
    def save(): json.dump({str(k):P[k] for k in sorted(P)},open(PF,'w')); json.dump({str(k):fit[k] for k in sorted(fit)},open(FF,'w'))
    while True:
        todo=[]
        for s in allS:
            if s in P or s in busy or len(tried.get(s,[]))>=4: continue
            b=[next((s+d*2*k for k in (1,2,3) if s+d*2*k in P),None) for d in(-1,1)]; b=[x for x in b if x is not None]
            if not b or b in tried.get(s,[]): continue
            todo.append((min(abs(x-s) for x in b)-.5*len(b),s,b))
        todo.sort(key=lambda t:t[0])
        for _,s,b in todo[:max(0,procs+2-len(busy))]:
            busy.add(s); tried.setdefault(s,[]).append(b); st=lerp(P[b[0]],P[b[1]],(s-b[0])/(b[1]-b[0])) if len(b)==2 else P[b[0]]; q.put((s,[(x,P[x]) for x in b],[float(x) for x in st]))
        if not busy: break
        s,r=out.get(); busy.discard(s)
        if r and r['ok']: P[s],fit[s]=r['cam'],r['fit']; new+=1
        if time.time()-last>15: last=time.time(); print(f'{film}: {len(P)} of {N} after {time.time()-t0:.0f} s',flush=True); save()
    [q.put(None) for _ in ps]; save(); miss=[s for s in allS if s not in P]; print(f'{film}: solved {len(P)} of {N}; {new} new in {time.time()-t0:.0f} s; missing',miss[:300])
if __name__=='__main__': track(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 5,aerial=len(sys.argv)>4 and sys.argv[4]=='air')
