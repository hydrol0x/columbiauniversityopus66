# same windows of the same frames: band contrast of film, before, after
import cv2,numpy as np,glob,os,re,sys,json
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'tools'); import video_match as v
A=sys.argv[1] if len(sys.argv)>1 else S+'texbrick/shots/'; B=S+'full/'
def nm(p):
    r=[]
    for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open(p).read()),re.S).group(1).split(','):
        n=t.strip().split('=')[0].strip()
        if n and n not in('M_LAYERS','M_COUNT'): r.append(n)
    return r
NA=nm('src/world.h'); K=json.load(open('poses_mine.json')); lin=lambda a:(a/255.)**2.2
G={'halls':['M_BRICK_HALL'],'chapel':['M_BRICK_CHAPEL'],'red':['M_BRICK_RED'],'buff':['M_BRICK_BUFF']}; R={g:[] for g in G}
sc={int(l.split()[0]):float(l.split()[2]) for l in open(A+'scores.txt')}
bands=[(.03,'2-4 cm'),(.075,'5-10 cm'),(.16,'12-20 cm'),(.40,'30-50 cm'),(1.0,'1 m')]
for f in sorted(glob.glob(A+'[0-9]*.npz')):
    s=int(os.path.basename(f)[:-4])
    if s>=1080 or sc.get(s,1)>.78 or not os.path.exists(B+f'{s:04d}.npz') or str(s) not in K: continue
    ia=cv2.imread(A+f'{s:04d}.png'); ib=cv2.imread(B+f'{s:04d}.png'); na=np.load(f); nb=np.load(B+f'{s:04d}.npz'); q=lambda n:(n['id'][...,0] if n['id'].ndim==3 else n['id']).astype(int)-1
    da,db=q(na),q(nb); z=na['z']/50.; yy,xx=np.mgrid[0:360,0:640]; brickb=np.isin(db,[0,1,2,3])
    if not np.isin(da,[NA.index(x) for g in G.values() for x in g]).any(): continue
    P=v.unproject(np.stack([xx.ravel()+.5,yy.ravel()+.5],1).astype(float),z.ravel().astype(float),K[str(s)]).reshape(360,640,3)
    Y=[lin(cv2.GaussianBlur(a,(0,0),b) if b else a)@[.0722,.7152,.2126] for a,b in ((ia[:,:640],0),(ib[:,640:],0),(ia[:,640:],0))]
    for g,ms in G.items():
        m=(np.isin(da,[NA.index(x) for x in ms])&brickb&(z>0)).astype(np.float32)
        for w in (96,64,48):
            ok=cv2.boxFilter(m,-1,(w,w))
            for cy in range(w//2,360-w//2,w//2):
                for cx in range(w//2,640-w//2,w//2):
                    if ok[cy,cx]<.97: continue
                    sl=np.s_[cy-w//2:cy+w//2,cx-w//2:cx+w//2]; p=P[sl]; mpp=np.median([np.linalg.norm(p[:,1:]-p[:,:-1],axis=2).mean(),np.linalg.norm(p[1:]-p[:-1],axis=2).mean()])
                    row=[]
                    for y in Y:
                        t=y[sl]; t=t/t.mean(); c=[]
                        for b,_ in bands:
                            sg=b/mpp/2.8
                            if sg<.45 or sg*3>w: c.append(np.nan); continue
                            d=cv2.GaussianBlur(t,(0,0),sg)-cv2.GaussianBlur(t,(0,0),sg*1.7); c.append(d.std())
                        row.append(c)
                    R[g].append((s,cx,cy,mpp,row))
for g,r in R.items():
    if not r: continue
    a=np.array([x[4] for x in r]); print(g,len(r),'windows',len({x[0] for x in r}),'frames')
    for i,(b,n) in enumerate(bands):
        k=np.isfinite(a[:,0,i])&(a[:,0,i]>.004)
        if k.sum()<5: continue
        print(f'   {n:9} film {np.median(a[k,0,i]):.3f}  before x{np.exp(np.median(np.log(a[k,1,i]/a[k,0,i]))):.2f}  after x{np.exp(np.median(np.log(a[k,2,i]/a[k,0,i]))):.2f}  ({k.sum()})')
