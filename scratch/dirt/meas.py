# meas.py NAME VIEW ... : ground seen square on, film | ours, and the spread of its tones at 2, 10, 50 cm and 2 m by material  (video_match)
import sys,os,re,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.path.insert(0,os.getcwd()+'/tools'); import film as F, video_match as v
v.R=os.getcwd(); D=S+'dirt/'; name=sys.argv[1]; V=sys.argv[2:]; os.makedirs(D+name,exist_ok=True); mm=4.
if name.startswith('off'): os.environ['NOSILT']='1'
W3,H3=4.8,3.6
t=re.sub(r'//.*','',open('src/world.h').read()); t=t[t.index('enum Mat'):]; t=t[t.index('{')+1:t.index('}')]; names=[q.strip() for q in t.split(',') if q.strip()]; MAT={}; k=-1
for q in names:
    if '=' in q:
        a,b=[x.strip() for x in q.split('=')]; k=MAT[b] if b in MAT else int(b)
    else: a=q; k+=1
    MAT[a]=k
INV={b:a[2:] for a,b in MAT.items()}
lin=lambda i:np.where(i<=.04045,i/12.92,((i+.055)/1.055)**2.4)
def box(a,m,n):
    if n<=1: return a,m
    b=cv2.blur(m.astype(np.float32),(n,n)); return cv2.blur(np.where(m,a,0).astype(np.float32),(n,n))/np.maximum(b,1e-3),(b>.8)&m
def stats(i,m):      # i: linear bgr
    L=np.log(np.maximum(i@np.array([.0722,.7152,.2126]),1e-4)).astype(np.float32); r=np.log(np.maximum(i[...,2],1e-4)/np.maximum(i[...,1],1e-4)).astype(np.float32); b=np.log(np.maximum(i[...,0],1e-4)/np.maximum(i[...,1],1e-4)).astype(np.float32); o=[]
    n=[int(round(q/mm)) for q in (20,100,500,2000)]
    for ch in (L,r,b):
        s=[box(ch,m,k) for k in n]; o+=[float(np.std((s[k][0]-s[k+1][0])[s[k][1]&s[k+1][1]])) if (s[k][1]&s[k+1][1]).sum()>400 else np.nan for k in range(2)]
        lo=cv2.GaussianBlur(np.where(m,ch,0),(0,0),500/mm)/np.maximum(cv2.GaussianBlur(m.astype(np.float32),(0,0),500/mm),1e-3); q=(s[2][0]-lo)[s[2][1]]; o.append(float(np.std(q)) if len(q)>400 else np.nan)
    return o,[float(np.median(i[...,c][m])) for c in (2,1,0)]
e=None; T=[]; last=None
for q in V:
    f,s=F.view(q)
    if s not in F.poses(f): print(q,'no camera'); continue
    u=F.film(f,s); F.size(3840,2160); c=F.cam(f,s); tour=f=='tour'
    if e is None or last!=tour:
        if e: e.close()
        F.filmcam(f); e=v.Engine('/tmp/dirt%d'%os.getpid(),tex=int(os.environ.get('TEX','2048')),frames=14); last=tour
    r=e.shot('s',c,F.preset(f,s)); n=r.id[...,1:].astype(np.float32)/127.5-1; up=(n[...,2]>.9)&(r.z>0)&(r.z<11); y,x=np.nonzero(up[::6,::6]); y*=6; x*=6; P=v.unproject(np.stack([x+.5,y+.5],1).astype(float),r.z[y,x].astype(float),c)
    k=(P[:,2]<c[2]-1.1)&(P[:,2]>c[2]-2.4); P=P[k]; 
    if len(P)<500: print(q,'no ground'); continue
    fw=np.array([np.cos(np.radians(c[3])),np.sin(np.radians(c[3]))]); sd=np.array([fw[1],-fw[0]]); a=(P[:,:2]-c[:2])@fw; near=np.percentile(a,.5); K=(a<near+H3)&(abs((P[:,:2]-c[:2])@sd)<W3/2); Q=P[K]
    for it in range(4): A=np.c_[Q[:,:2]-c[:2],np.ones(len(Q))]; w,*_=np.linalg.lstsq(A,Q[:,2],rcond=None); Q=Q[abs(A@w-Q[:,2])<max(.02,.12/(it+1))]
    gw,gh=int(W3*1000/mm),int(H3*1000/mm); gx,gy=np.meshgrid((np.arange(gw)-gw/2)*mm/1000,near+(gh-np.arange(gh))*mm/1000); X=np.array(c[:2])+gx[...,None]*sd+gy[...,None]*fw; z=(X-c[:2])@w[:2]+w[2]; uv,d=v.project(np.dstack([X,z]).reshape(-1,3),c); m=(uv.reshape(gh,gw,2)-.5).astype(np.float32)
    A=cv2.remap(u,m[...,0],m[...,1],cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderValue=0); B=cv2.remap(r.rgb,m[...,0],m[...,1],cv2.INTER_LINEAR,borderValue=0); I=cv2.remap(r.id,m[...,0],m[...,1],cv2.INTER_NEAREST,borderValue=0); Z=cv2.remap(r.z,m[...,0],m[...,1],cv2.INTER_NEAREST,borderValue=0); ok=(abs(Z-d.reshape(gh,gw))<.06)&(I[...,3]>240)&(m[...,1]<2158)&(m[...,1]>0)&(m[...,0]>0)&(m[...,0]<3838)
    a1,b1=lin(A/255.),lin(B/255.)
    for i in np.unique(I[...,0][ok]):
        M=ok&(I[...,0]==i)
        if M.sum()<30000 or i==0: continue
        M=cv2.erode(M.astype(np.uint8),np.ones((9,9)))>0; fa,ma=stats(a1,M); fb,mb=stats(b1,M); T.append([q,INV.get(int(i)-1,'?'),int(M.sum()),fa,ma,fb,mb])
    cv2.putText(A,q,(8,40),0,1.2,(0,255,255),3); cv2.imwrite(f'{D}{name}/{f}_{s}.jpg',np.hstack([A,np.zeros((gh,8,3),np.uint8),B]),[1,92])
e.close(); json.dump(T,open(D+name+'/stats.json','w'))
M={}
for t in T: M.setdefault(t[1],[]).append(t)
print('spread of log tone (x100): film / ours at 2-10 cm, 10-50 cm, .5-2 m; then red/green and blue/green the same; last: mean colour ours/film')
for k,l in sorted(M.items(),key=lambda t:-sum(x[2] for x in t[1])):
    w=np.array([x[2] for x in l],float); f=np.array([x[3] for x in l])*100; o=np.array([x[5] for x in l])*100; g=np.array(l[0][6]); mr=np.array([np.array(x[6])/np.array(x[4]) for x in l]); 
    av=lambda a:np.nansum(a*w[:,None],0)/np.maximum((~np.isnan(a)*w[:,None]).sum(0),1); fa,oa=av(f),av(o); print(f'{k:12} {len(l):2} views  L '+'  '.join('%4.1f/%4.1f'%(fa[i],oa[i]) for i in range(3))+'   R/G '+'  '.join('%4.1f/%4.1f'%(fa[i],oa[i]) for i in range(3,6))+'   B/G '+'  '.join('%4.1f/%4.1f'%(fa[i],oa[i]) for i in range(6,9))+'   mean '+' '.join('%.2f'%q for q in av(mr)))
