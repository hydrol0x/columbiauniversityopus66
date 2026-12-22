import sys; sys.argv=['x','m']; exec(open('/tmp/claude-0/s/948675706019/scratchpad/lensfit.py').read().split("if __name__")[0]); import cv2,re
q0=np.array([v.focal(55.5),-.08,.01,0,0,0,0]); rows=[]; allr=[]
for s in ss: 
    c=D[f'c{s}']; P,u=D[f'P{s}'].astype(float),D[f'u{s}'].astype(float); t,r=fit(P,u,np.array([*c[:5],c[6]]),q0,[]); e=proj(P,t[:6],t[6:])-u; allr.append((np.median(r),s,e,u,P,t,D[f'i{s}'][:,0]))
names=[]
for x in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open('src/world.h').read()),re.S).group(1).split(','):
    x=x.strip().split('=')[0].strip()
    if x and x not in('M_LAYERS','M_COUNT'): names.append(x)
ids=np.concatenate([a[6] for a in allr]).astype(int)-1; rr=np.concatenate([np.linalg.norm(a[2],axis=1) for a in allr]); dist=np.concatenate([np.linalg.norm(a[4]-a[5][:3],axis=1) for a in allr])
print('by material:'); [print(f'  {names[m]:14} {k.sum():6d} median {np.median(rr[k]):5.1f}  <3px {np.mean(rr[k]<3):.2f}') for m in np.unique(ids) if 0<=m<len(names) for k in [ids==m] if k.sum()>900]
print('by distance:',[(d0,round(float(np.median(rr[(dist>=d0)&(dist<d1)])),1)) for d0,d1 in ((0,4),(4,8),(8,15),(15,30),(30,60),(60,120),(120,400))])
allr.sort(key=lambda a:a[0])
for a in [allr[k] for k in (5,25,45,60,75,90)]:
    i=cv2.resize(cv2.imread(f'{S}refvid/tour/f_{a[1]//2+1:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_4),(960,540)); 
    for e,u in list(zip(a[2],a[3]))[::3]: n=np.hypot(*e); p=tuple(int(x*1.5) for x in u); cv2.line(i,p,tuple(int(x*1.5) for x in u+e),(0,255,0) if n<3 else (0,200,255) if n<10 else (0,0,255),1); 
    cv2.putText(i,f'{a[1]} median {a[0]:.1f}',(8,24),0,.7,(255,255,0),2); rows.append(i)
cv2.imwrite(S+'lens/viz.jpg',np.vstack([np.hstack(rows[k:k+2]) for k in (0,2,4)]))
