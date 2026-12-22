import sys,json,math,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; D=S+'benches/det/'
z=np.load(S+'refvid/index.npz'); F.size(3840,2160)
def ray(px,c,k1):  # px in the raw frame -> direction
    f=v.focal(c[5]); q=(np.array(px)-[1920,1080])/f; u=q.copy()
    for _ in range(12): r2=(u**2).sum(); u=q/(1+k1*r2+v.K2*r2*r2)
    b=v.basis(c[3],c[4],c[6]); d=u[0]*b[0]+u[1]*b[1]+b[2]; return d
rows=[]
for f in ['tour','feb21','kid','drone1','drone2']:
    F.lens(f); k1=v.K1; P=F.poses(f); ss=list(z[f+'_s']) if f+'_s' in z else []; X=z[f+'_x'] if ss else None
    for s,g in json.load(open(D+f+'.json')):
        c=P.get(str(s))
        if c is None or s not in ss: continue
        i=ss.index(s)
        for k in g:
            if k[0]<.5 or k[3]-k[1]<60 or k[3]-k[1]>1395: continue
            e=(k[1]<12)|(k[3]>3828)<<1|(k[4]>2150)<<2
            u,w=(k[1]+k[3])/2,k[4]-.12*(k[4]-k[2]); 
            if w>2150: continue
            d=ray((u,w),c,k1); q=X[i,min(89,int(w/24)),min(159,int(max(0,u)/24))]
            if not np.isfinite(q).all(): continue
            r=np.linalg.norm(q-np.array(c[:3])); 
            if r>45: continue
            rows.append(dict(f=f,s=int(s),box=k[1:],p=k[0],e=int(e),xyz=[float(t) for t in q],r=float(r)))
print(len(rows),'sightings')
# clusters
pts=np.array([r['xyz'][:2] for r in rows]); used=np.zeros(len(rows),bool); C=[]
wt=np.array([r['p']/max(3,r['r']) for r in rows])
while not used.all():
    i=np.argmax(np.where(used,-1,wt)); c=pts[i]
    for _ in range(4): m=(~used)&(np.linalg.norm(pts-c,axis=1)<1.5); c=(pts[m]*wt[m][:,None]).sum(0)/wt[m].sum() if m.any() else c
    m=(~used)&(np.linalg.norm(pts-c,axis=1)<1.7); m[i]=True; used|=m; C.append((c,[rows[j] for j in np.nonzero(m)[0]]))
C=[c for c in C if sum(r['p'] for r in c[1])>.6]; C.sort(key=lambda c:(round(c[0][1]/12),c[0][0]))
json.dump([[list(map(float,c)),r] for c,r in C],open(S+'benches/clus.json','w')); print(len(C),'clusters')
W=[l.split() for l in open(S+'benches/where0.txt') if l.count(' yaw ')]; W=[(w[0],float(w[1]),float(w[2]),float(w[3]),float(w[5])) for w in W]
T=[]; TW,TH=236,176
for n,(c,r) in enumerate(C):
    b=max(r,key=lambda q:q['p']*min(1,(q['box'][2]-q['box'][0])/350)*(.6 if q['e'] else 1)*(1 if q['f'] in('tour','kid') else .8)); near=min(W,key=lambda w:math.hypot(w[1]-c[0],w[2]-c[1])); dn=math.hypot(near[1]-c[0],near[2]-c[1])
    im=cv2.imread(f"{S}refvid/{b['f']}/f_{b['s']//2+1:04d}.jpg"); k0=im.shape[1]/3840; x0,y0,x1,y1=b['box']; cx,cy,w,h=(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0; H=TH-26; Wd=max(w*1.3,h*1.3*TW/H,200); Hd=Wd*H/TW; M=np.float32([[TW/Wd/k0,0,-(cx-Wd/2)*TW/Wd],[0,TW/Wd/k0,-(cy-Hd/2)*TW/Wd]]); t=np.zeros((TH,TW,3),np.uint8); a=max(0,int((cx-Wd/2)*k0)); 
    t[26:]=cv2.warpAffine(im,M,(TW,H),flags=cv2.INTER_AREA if Wd>TW else cv2.INTER_CUBIC)
    cv2.putText(t,f"#{n} {c[0]:.1f},{c[1]:.1f} n{len(r)}",(2,11),0,.4,(0,255,255),1,cv2.LINE_AA); cv2.putText(t,f"{b['f']}:{b['s']} {near[0][:9]} {dn:.1f}m",(2,23),0,.36,(0,255,0) if dn<1.5 else (80,120,255),1,cv2.LINE_AA); T.append(t)
NX,NY=8,6; import glob,os; [os.remove(q) for q in glob.glob(S+'benches/cl_*.jpg')]
for a in range(0,len(T),NX*NY): q=T[a:a+NX*NY]; q+=[np.zeros_like(T[0])]*(NX*NY-len(q)); cv2.imwrite(f'{S}benches/cl_{a//(NX*NY):02d}.jpg',np.vstack([np.hstack(q[r*NX:r*NX+NX]) for r in range(NY)]),[1,90])
