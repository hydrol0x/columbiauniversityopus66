# unroll.py OUT.jpg VIEW FLIGHT U0 U1 [PXM] [dx dy dz]: each step of a flight seen square on, riser above tread, top step first. U0..U1 metres along world x (or y).
import sys,json,os; sys.argv0=sys.argv; S='/tmp/claude-0/s/948675706019/scratchpad/'
import importlib.util as iu; a=sys.argv[1:]; sys.argv=['film']; sp=iu.spec_from_file_location('film',S+'film.py'); F=iu.module_from_spec(sp); sp.loader.exec_module(F)
import numpy as np, cv2; v=F.v
FL={i:s for i,s in enumerate(json.load(open(v.R+'/assets/world/features.json'))['stairs'])}
if os.path.exists(S+'steps4k/try.json') and not os.environ.get('NOTRY'):
    for k,q in json.load(open(S+'steps4k/try.json')).items(): FL[int(k)]={**FL[int(k)],**q}
def steps(i):
    s=FL[i]; r=s['r']; d=s['d']; top=max(s['b']); bot=min(s['a']); L=(r[3]-r[1]) if d in 'NS' else r[2]-r[0]; n=s.get('n') or max(1,int((top-bot)/.152+.5)); return s,r,d,top,bot,L,n
def unroll(img,c,i,u0,u1,pxm,off=(0,0,0),src=(3840,2160)):
    s,r,d,top,bot,L,n=steps(i); rz=(top-bot)/n; run=L/n; w=int((u1-u0)*pxm); us=u0+(np.arange(w)+.5)/pxm; rows=[]
    for k in range(n-1,-1,-1):
        z=top-(n-1-k)*rz; y=k*run
        def pos(across,zz):
            X=np.zeros((len(across),w,3)); 
            if d=='N': X[...,0]=us; X[...,1]=(r[1]+np.array(across))[:,None]
            elif d=='S': X[...,0]=us; X[...,1]=(r[3]-np.array(across))[:,None]
            elif d=='E': X[...,1]=us; X[...,0]=(r[0]+np.array(across))[:,None]
            else: X[...,1]=us; X[...,0]=(r[2]-np.array(across))[:,None]
            X[...,2]=np.array(zz)[:,None]; return X+np.array(off)
        ht=int(run*pxm); hr=int(rz*pxm); ac=[y+run-(j+.5)/pxm for j in range(ht)]; T=pos(ac,[z]*ht); R=pos([y]*hr,[z-(j+.5)/pxm for j in range(hr)])
        for X in (T,R):
            uv,dd=v.project(X.reshape(-1,3),c); m=(uv.reshape(X.shape[0],w,2)-.5).astype(np.float32); im=cv2.remap(img,m[...,0],m[...,1],cv2.INTER_LANCZOS4,borderValue=(255,0,255)); im[(dd.reshape(X.shape[0],w)<.1)]=(255,0,255); rows.append(im)
        rows.append(np.full((2,w,3),(0,255,255),np.uint8))
    return np.vstack(rows)
if __name__=="__main__":
    o,q,i,u0,u1=a[:5]; pxm=float(a[5]) if len(a)>5 else 200; off=[float(t) for t in a[6:9]] or (0,0,0); f,s=F.view(q); c=json.load(open(S+"steps4k/cams.json")).get(q+"/"+i,F.cam(f,s)) if os.path.exists(S+"steps4k/cams.json") else F.cam(f,s); img=F.film(f,s); F.size(3840,2160); cv2.imwrite(o,unroll(img,c,int(i),float(u0),float(u1),pxm,off),[1,94])
