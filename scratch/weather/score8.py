"""video_match user. score.py OUT [names]: film against ours on patches of stone, brick, concrete. OUT/NAME.jpg = film | ours; OUT/table.txt = spread (std) of L a b in three bands: broad 5-25 cm, medium 1-5 cm, fine under 1 cm (Gaussian sigmas)"""
import sys,os,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
out=sys.argv[1]; want=sys.argv[2:]; os.makedirs(out,exist_ok=True); P=[l.split() for l in open(os.environ.get('PLACES') or S+'weather/places.txt') if l.strip() and l[0]!='#']; P=[p for p in P if not want or p[0] in want]
STONE=None
names=[l for l in open(v.R+'/src/world.h').read().split('enum Mat : uint8_t {')[1].split('};')[0].replace('\n',' ').split(',')]; E=[]; k=0
import re
for n in names:
    n=re.sub(r'//.*?(?=M_|$)','',n).strip(); m=re.match(r'(M_\w+)',n)
    if not m: continue
    if m[1]=='M_LAYERS': L=k; continue
    if '= M_LAYERS' in n: k=L
    E.append((m[1],k)); k+=1
ID=dict(E); want_m='BRICK_HALL BRICK_RED BRICK_BUFF BRICK_MIXED LIMESTONE GRANITE PINKGRANITE SCHIST ASHLAR CONCRETE TERRACOTTA BLUESTONE MARBLE STONEWALL JURA STEP STEPPINK BRICK_CHAPEL STACKBRICK BRICK_PALE FOUNT GRANITE_PALE PALESTONE KERB QUARRY PRECAST HERRINGBONE PAVER HEX HEXPALE SIDEWALK DECKBRICK TANPAVER PLAZABRICK SLAB ASPHBLOCK AGGREGATE BRICK_WING CATHSTONE'.split(); STONE={ID['M_'+n] for n in want_m}
def lab(i,m,g=None):
    x=(i[...,::-1]/255.)**2.2; Y=x@[.2126,.7152,.0722]; g=.22/np.median(Y[m]) if g is None else g; x=np.clip(x*g,0,4); X=x@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]]); X/=[.9505,1,1.089]; f=np.where(X>.008856,np.cbrt(X),7.787*X+16/116.); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def gb(a,m,s):
    if s<.35: return a
    w=cv2.GaussianBlur(m.astype(np.float32),(0,0),s); return cv2.GaussianBlur((a*m[...,None]).astype(np.float32),(0,0),s)/np.maximum(w,1e-3)[...,None]
def bands(l,m,ppm): a=gb(l,m,.01*ppm); b=gb(l,m,.05*ppm); c=gb(l,m,.25*ppm); e=m; return [(q[e]).std(0) for q in (b-c,a-b,l-a)]
rows=[]; T=[]
for tour in (True,False):
    Q=[p for p in P if p[1].startswith('tour')==tour]
    if not Q: continue
    F.size(3840,2160); F.filmcam('tour' if tour else 'x'); e=v.Engine(os.environ.get('TMPDIR','/tmp')+'/w%d'%os.getpid(),tex=2048,frames=12)
    for p in Q:
        f,s=F.view(p[1]); F.size(3840,2160)
        if s not in F.poses(f): print(p[0],'no camera'); continue
        U,V,w,h=map(int,p[2:6]); x,y=max(0,U-w//2),max(0,V-h//2); u=F.film(f,s); r=e.shot(p[0],F.cam(f,s),F.preset(f,s)); os.remove(f'{e.out}/{p[0]}.msr'); sl=np.s_[y:y+h,x:x+w]; a,b=u[sl],r.rgb[sl]; idm=r.id[sl][...,0].astype(int)-1; m=np.isin(idm,list(STONE)); m=cv2.erode(m.astype(np.uint8),np.ones((9,9)))>0
        m[:3]=m[-3:]=False; z=np.median(r.z[sl][m]) if m.any() else 10; ppm=v.focal(F.cam(f,s)[5])/z
        cv2.imwrite(f'{out}/{p[0]}.jpg',np.vstack([a,b*0+255,b][::2]) if w>h*1.3 else np.hstack([a,b]),[1,92])
        if m.sum()<4000: print(p[0],'no stone in our picture here'); continue
        la,lb=lab(a,m),lab(b,m); A,B=bands(la,m,ppm),bands(lb,m,ppm); ids,c=np.unique(idm[m],return_counts=True); inv={k:n for n,k in E}
        rows.append((p[0],p[1],ppm,m.mean(),A,B,inv[ids[c.argmax()]][2:]))
    e.close()
o=open(out+'/table.txt','w'); hd='%-11s %-10s %5s %-12s | %-35s | %-35s | %-35s'%('place','view','px/m','material','broad  film L a b   ours L a b','medium','fine'); print(hd,file=o)
for r in rows: print('%-11s %-10s %5.0f %-12s |'%(r[0],r[1],r[2],r[6][:12])+' |'.join(' %4.1f %4.2f %4.2f   %4.1f %4.2f %4.2f '%(*a,*b) for a,b in zip(r[4],r[5])),file=o)
if rows:
    G=lambda i,j,k:np.exp(np.mean([np.log(max(1e-3,r[5][j][k]/r[4][j][k])) for r in rows]))
    print('ours / film, geometric mean:        '+'  |  '.join('L %.2f a %.2f b %.2f'%tuple(G(0,j,k) for k in range(3)) for j in range(3)),file=o)
    print('mean |log2(ours/film)|, all bands and channels: %.2f'%np.mean([abs(np.log2(max(1e-3,r[5][j][k])/max(1e-3,r[4][j][k]))) for r in rows for j in range(3) for k in range(3)]),file=o)
o.close(); print(open(out+'/table.txt').read())

import glob
W=1100; R=[]
for r in rows:
    i=cv2.imread(f'{out}/{r[0]}.jpg'); f=min(W/i.shape[1],560/i.shape[0]); i=cv2.resize(i,None,fx=f,fy=f,interpolation=cv2.INTER_AREA); g=np.zeros((570,W+10,3),'u1'); g[:i.shape[0],:i.shape[1]]=i; cv2.putText(g,r[0],(6,24),0,.8,(0,255,255),2); R.append(g)
while len(R)%2: R.append(R[-1]*0)
if R: cv2.imwrite(out+'/sheet.jpg',np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R),2)]),[1,90])
