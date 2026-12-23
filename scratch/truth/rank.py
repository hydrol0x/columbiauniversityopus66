# rank.py: where our light is furthest from the traced one. Compares equal surfaces only (same distance), leaves out leaves, panes, water, sky; sheen counted as ours
import glob,sys,numpy as np,cv2,re
S='/tmp/claude-0/s/948675706019/scratchpad/truth/o/'; names=sys.argv[1:] or sorted(f[len(S):-6] for f in glob.glob(S+'*.truth'))
src=''
import subprocess
lum=lambda e:e@np.array([.2126,.7152,.0722]); rows=[]; tot=[]
for n in names:
    b=open(S+n+'.truth','rb').read(); W,H=np.frombuffer(b[:8],np.int32); T=np.frombuffer(b[8:],np.float32).reshape(H,W,7); L=np.fromfile(S+n+'.lin',np.float32)[1:].reshape(H,W,12)[::-1]
    m=open(S+n+'.msr','rb').read(); cam=np.frombuffer(m[8:40],np.float32); M=np.frombuffer(m[40:40+W*H*4],np.uint8).reshape(H,W,4); Z=np.frombuffer(m[40+W*H*4:],np.float32).reshape(H,W)
    f=1/np.tan(np.radians(cam[5])/2); x=(np.arange(W)+.5)/W*2-1; y=1-(np.arange(H)+.5)/H*2; ray=np.sqrt(1+(x[None]*W/H/f)**2+(y[:,None]/f)**2); dt=T[...,6]; same=(dt>0)&(np.abs(Z*ray-dt)<.02*dt+.06)
    Et=T[...,:3]; al=np.maximum(L[...,3:6],.004); em=L[...,7:10]; em=em*(em.sum(-1,keepdims=True)<50); Eo=np.maximum(L[...,:3]-em,0)/al; ok=same&(L[...,3:6].max(-1)>.04)&~np.isin(M[...,0],(31,32,20,30))
    b3=lambda e:np.stack([cv2.boxFilter(np.where(ok,np.minimum(e[...,k],20),0).astype(np.float32),-1,(13,13),normalize=False) for k in range(3)],-1); w=cv2.boxFilter(ok.astype(np.float32),-1,(13,13),normalize=False); t=b3(Et)/np.maximum(w,1)[...,None]; o=b3(Eo)/np.maximum(w,1)[...,None]; g=ok&(w>80)
    r=np.log2(np.maximum(lum(o),1e-4)/np.maximum(lum(t),1e-4)); med=np.median(r[g]); nz=M[...,2].astype(int)   # stops
    N=T*0; col=lambda e:e/np.maximum(e.sum(-1,keepdims=True),1e-6); dc=(col(o)-col(t))[g].mean(0)
    tot.append((n,g.mean(),med,np.abs(r[g]).mean(),np.sqrt(((r[g]-med)**2).mean()),dc)); vis=np.clip(r/4+.5,0,1); vis=cv2.applyColorMap((vis*255).astype(np.uint8),cv2.COLORMAP_COOLWARM if hasattr(cv2,'COLORMAP_COOLWARM') else cv2.COLORMAP_JET); vis[~g]=30
    comp=al*Et; k=np.percentile(lum(comp)[ok],90)/.55; sh=lambda c:(np.clip(c/k,0,1)**(1/2.2)*255)[...,::-1].astype(np.uint8); ref=np.percentile(lum(Et)[ok],95); li=lambda c:(np.clip(c/ref/1.3,0,1)**(1/2.2)*255)[...,::-1].astype(np.uint8)
    tt=comp.copy(); tt[~same]=0; pic=np.vstack([np.hstack([sh(tt),sh(al*Eo)]),np.hstack([li(Et),li(Eo)]),np.hstack([vis,np.full_like(vis,30)])])
    B=48; best=[]
    for yy in range(0,H-B+1,B):
        for xx in range(0,W-B+1,B):
            q=np.s_[yy:yy+B,xx:xx+B]; k2=g[q]
            if k2.sum()>B*B*.45: best.append((np.median(r[q][k2]),xx,yy))
    best.sort(key=lambda a:-abs(a[0]))
    for v,xx,yy in best[:6]: rows.append((abs(v),v,n,xx+B//2,yy+B//2,M[yy+B//2,xx+B//2,0])); 
    for i,(v,xx,yy) in enumerate(best[:10]):
        for ox in (0,W): cv2.rectangle(pic,(xx+ox,yy),(xx+ox+B,yy+B),(0,255,255),1); cv2.putText(pic,'%+.1f'%v,(xx+ox+2,yy+14),0,.45,(0,255,255),1,cv2.LINE_AA)
    cv2.imwrite(S+n+'_cmp.jpg',pic,[1,88])
print('view            compared  median  |off|  spread (stops, + = ours too bright)  colour share off r g b')
for n,c,m,a,s,d in sorted(tot,key=lambda t:-t[3]): print('%-14s %5.0f%%   %+.2f   %.2f   %.2f   %s'%(n,c*100,m,a,s,np.round(d,3)))
a=np.array([t[3] for t in tot]); print('ALL mean |off| %.3f stops, median of medians %+.2f'%(a.mean(),np.median([t[2] for t in tot])))
rows.sort(key=lambda r:-r[0]); print('worst spots: '); [print('  %+.2f %s at %d,%d material %d'%r[1:]) for r in rows[:25]]
