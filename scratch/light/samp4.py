# block samples: film against linear light
from post import *
import re
names=[n[2:] for n in re.findall(r'M_[A-Z0-9_]+',re.search(r'enum Mat[^{]*\{(.*?)\}',open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa7c9c574e96baef3/src/world.h').read(),re.S).group(1)) if n!='M_LAYERS']
B=4
def blk(a): h,w=a.shape[:2]; return a.reshape(h//B,B,w//B,B,*a.shape[2:]).swapaxes(1,2).reshape(h//B,w//B,B*B,*a.shape[2:])
def run(dirs=('d0','d_nofog','d_nolamp')):
    out=[]
    for f in sorted(glob.glob(S+dirs[0]+'/*.npz')):
        d=load(f); n=os.path.basename(f); nf=load(S+dirs[1]+'/'+n); nl=load(S+dirs[2]+'/'+n); A=np.load(S+'al/'+n); u=((A['u'][...,::-1]/255.)); d['film']=A['u']; lin=np.where(u<.04045,u/12.92,((u+.055)/1.055)**2.4)
        z=d['z']; idb=blk(d['id'].astype(int)); zb=blk(z); h,w=idb.shape[:2]; valid=blk((cv2.erode((d['film'].max(-1)>4).astype(np.uint8),np.ones((5,5)))>0))
        # majority class
        maj=np.zeros((h,w),int); fr=np.zeros((h,w))
        flat=idb.reshape(-1,B*B)
        srt=np.sort(flat,1); 
        c=np.array([np.bincount(r+2,minlength=1).argmax()-2 for r in np.clip(flat,-2,250)]); maj=c.reshape(h,w); fr=(idb==maj[...,None]).mean(-1)
        sky=zb<=0; kind=np.where(sky.mean(-1)==1,1,np.where(sky.any(-1),0,2)); lz=np.log(np.maximum(zb,.1)); depthok=(lz.max(-1)-lz.min(-1))<.35
        g=lambda a:blk(a).astype(float).mean(2)
        P=pyr(d['hdr'].astype(np.float32)); V=[cv2.resize(p,(w,h),interpolation=cv2.INTER_LINEAR if p.shape[1]<w else cv2.INTER_AREA) for p in P]
        yy,xx=np.mgrid[0:h,0:w]; r2=(((xx+.5)/w-.5)*640/360*.8)**2+((yy+.5)/h-.5)**2
        F=g(lin); rows=dict(s=np.full((h,w),d['s']),m=maj,fr=fr,kind=kind,dok=depthok,z=np.median(zb,-1),r2=r2,film=F,fsd=blk(u).astype(float).std(2).mean(-1),hdr=g(d['hdr']),nf=g(nf['hdr']),nl=g(nl['hdr']),alb=g(d['alb'][...,:3]/255.),ga=g(d['alb'][...,3]/255.),ao=g(d['ao']/255.),em=g(d['emit'].astype(np.float32)),nz=np.median(blk(d['nrm'][...,2].astype(float)/127.5-1),-1),V=np.stack(V,-2),ok=valid.all(-1),cf=blk(A['F'][...,2].astype(float)).min(2),nsky=blk(cv2.dilate((d['z']<=0).astype(np.uint8),np.ones((13,13)))).max(-1),lum=np.full((h,w),float(d['lum'])),yy=yy)
        keep=(rows['kind']==2)&rows['dok']&rows['ok']&(rows['fr']>.7); out.append({k:v[keep].astype(np.float32 if v.dtype==float else v.dtype) for k,v in rows.items()})
    return {k:np.concatenate([o[k] for o in out]) for k in out[0]}
if __name__=='__main__': np.savez(S+'samp4.npz',names=np.array(names),**run())
