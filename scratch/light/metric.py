# metric.py DIR ...: finished pictures against the film, over the parts where film and model line up
from post import *
from align import align
import sys,re
names=[n[2:] for n in re.findall(r'M_[A-Z0-9_]+',re.search(r'enum Mat[^{]*\{(.*?)\}',open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa7c9c574e96baef3/src/world.h').read(),re.S).group(1)) if n!='M_LAYERS']
os.makedirs(S+'al3',exist_ok=True); lab=lambda i:cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
def aligned(n):
    p=S+'al3/'+n
    if not os.path.exists(p): d=load(S+'dold2/'+n); u,F=align(d['film'],d['rgb']); np.savez_compressed(p,u=u,F=F.astype(np.float16))
    q=np.load(p); return q['u'],q['F'].astype(np.float32)
def FILES(p): q=sorted(glob.glob(p)); return q
B=4; blk=lambda a:a.reshape(360//B,B,640//B,B,-1).mean((1,3))
def gather(D):
    R={}
    for f in FILES(S+D+'/*.npz'):
        n=os.path.basename(f); d=load(f); u,F=aligned(n); r=d['rgb'].astype(float); ok=cv2.erode((d['film'].max(-1)>4).astype(np.uint8),np.ones((5,5)))>0; geo=d['z']>0; c=F[...,2]
        same=np.zeros((360,640),bool); i=d['id'].astype(int); m=cv2.erode(np.ones((360,640),np.uint8),np.ones((3,3)))>0
        for dy,dx in((0,1),(1,0),(0,-1),(-1,0)): m&=np.roll(i,(dy,dx),(0,1))==i
        g=(blk((geo&ok&m&(c>.45)&(d['emit'].max(-1)<.02)).astype(float))[...,0]>.99); sky=(blk((~geo&ok).astype(float))[...,0]>.99); sky=cv2.erode(sky.astype(np.uint8),np.ones((3,3)))>0
        ids=blk(i.astype(float))[...,0].round().astype(int); q=dict(u=blk(u)[g],r=blk(r)[g],m=ids[g],z=blk(d['z'])[...,0][g],s=np.full(g.sum(),d['s']),su=np.median(blk(d['film'])[sky],0) if sky.sum()>60 else np.full(3,np.nan),sr=np.median(blk(r)[sky],0) if sky.sum()>60 else np.full(3,np.nan))
        # skyline: solid things close to the sky against the same class away from it
        dist=cv2.distanceTransform(geo.astype(np.uint8),cv2.DIST_L2,3); q['ds']=blk(np.minimum(dist,200))[...,0][g]
        # local contrast: spread inside 24 px windows of the aligned parts, of luma
        lu,lr=cv2.cvtColor(u,cv2.COLOR_BGR2GRAY).astype(np.float32),cv2.cvtColor(d['rgb'],cv2.COLOR_BGR2GRAY).astype(np.float32); sd=lambda x,k:np.sqrt(np.maximum(cv2.blur(x*x,(k,k))-cv2.blur(x,(k,k))**2,0)); full=cv2.erode((geo&ok&(c>.45)).astype(np.uint8),np.ones((25,25)))>0; q['lc']=np.stack([sd(lu,24)[full][::53],sd(lr,24)[full][::53],sd(lu-cv2.GaussianBlur(lu,(0,0),1.5),24)[full][::53],sd(lr-cv2.GaussianBlur(lr,(0,0),1.5),24)[full][::53]],1)
        R[d['s']]=q
    return R
L3=np.array([.0722,.7152,.2126])
def report(D,verbose=0):
    R=gather(D); cat=lambda k:np.concatenate([R[s][k] for s in R]); u,r,m,z,s,ds=(cat(k) for k in('u','r','m','z','s','ds')); lu,lr=u@L3,r@L3; out={}
    print(f'== {D}: {len(u)} blocks in {len(R)} frames')
    dl=[];w=[]
    for grp in((0,1020),(1020,2020)):
        for c in np.unique(m):
            k=(m==c)&(s>=grp[0])&(s<grp[1])
            if k.sum()<250 or names[c] in('GLASS','GLOBE','LAMPGLOW','CURTAINWALL','LITROOM'): continue
            a,b=np.median(u[k],0),np.median(r[k],0); e=np.linalg.norm(lab(a[None,None])-lab(b[None,None])); dl.append(e); w.append(np.sqrt(k.sum()))
            if verbose: print('   %-12s %5d %s film %s ours %s  dE %.1f'%(names[c],k.sum(),'day' if grp[0]==0 else 'eve',a[::-1].round(),b[::-1].round(),e))
    print('class colour, mean dE of medians: %.2f'%((np.array(dl)*w).sum()/np.sum(w)))
    fr=[]; 
    for t in R: q=R[t]; fr.append((np.median(q['r']@L3-q['u']@L3),np.median(np.linalg.norm(lab(q['u'][None])-lab(q['r'][None]),axis=-1)))) if len(q['u'])>150 else None
    fr=np.array(fr); print('frame brightness, ours-film: mean %.1f sd %.1f codes; block dE median %.2f'%(fr[:,0].mean(),fr[:,0].std(),fr[:,1].mean()))
    p=[1,5,10,25,50,75,90,97]; print('luma percentiles film',np.percentile(lu,p).round(),' ours',np.percentile(lr,p).round())
    o=[]
    for a,b in((0,10),(10,25),(25,60),(60,120),(120,400)): k=(z>=a)&(z<b); o.append('%d-%d m: p5 %.0f/%.0f sd %.0f/%.0f'%(a,b,np.percentile(lu[k],5),np.percentile(lr[k],5),lu[k].std(),lr[k].std()))
    print('by distance, film/ours  ',' | '.join(o))
    o=[]
    for a,b in((2,12),(12,30),(30,80),(80,201)): k=(ds>=a)&(ds<b)&(z>25); o.append('%d-%d px: %.1f'%(a,b,np.median(lr[k]-lu[k])))
    print('far things by nearness to the sky, ours-film ',' | '.join(o))
    dk=lu<25; print('where the film is under 25: film %.0f ours %.0f;  over 150: film %.0f ours %.0f'%(np.median(lu[dk]),np.median(lr[dk]),np.median(lu[lu>150]),np.median(lr[lu>150])))
    sat=lambda c:(c.max(1)-c.min(1)); k=lu>30; print('chroma (max-min) median film %.1f ours %.1f;  p90 %.0f / %.0f'%(np.median(sat(u)[k]),np.median(sat(r)[k]),np.percentile(sat(u)[k],90),np.percentile(sat(r)[k],90)))
    lc=np.concatenate([R[t]['lc'] for t in R]); print('local contrast 24 px: film %.1f ours %.1f; fine detail film %.2f ours %.2f'%tuple(np.median(lc,0)))
    su=np.array([R[t]['su'] for t in R]); sr=np.array([R[t]['sr'] for t in R]); ks=np.isfinite(su[:,0]); t=np.array(list(R)); 
    for a,b in((0,1020),(1020,1420),(1420,2020)): k=ks&(t>=a)&(t<b); print('sky %d-%d film %s ours %s'%(a,b,np.median(su[k],0)[::-1].round(),np.median(sr[k],0)[::-1].round()),end='  ')
    print(); return R
if __name__=='__main__':
    v_='-v' in sys.argv
    for D in [a for a in sys.argv[1:] if a!='-v']: report(D,v_)
