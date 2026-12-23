from px import *; from table import B as TB; import cv2
Z={i:gz(t[1],t[2]) for i,t in enumerate(TB)}; out=[]
for (f,s),(c,L,g) in FR.items():
    if f[0]=='d' or abs(c[0])>200 or not -245<c[1]<200: continue
    bb=[]
    for i,t in enumerate(TB):
        d=math.hypot(c[0]-t[1],c[1]-t[2])
        if d>45: continue
        if t[0]=='EX': 
            P=np.array([[t[1]+(-1 if t[1]>0 else 1)*r*math.cos(a),t[2]+r*math.sin(a),Z[i]+h] for a in np.linspace(-1.5,1.5,9) for r in(3.4,4.2) for h in(0,1.1)]); uv,dd=proj(P,c,L)
            if dd.min()<.5: 
                k=dd>.5
                if k.sum()<4: continue
                uv=uv[k]
            bb.append((uv[:,0].min(),uv[:,1].min(),uv[:,0].max(),uv[:,1].max())); continue
        q=boxof((t[1],t[2],Z[i],t[3]),c,L,KIND[t[0]])
        if q: bb.append(tuple(q[0]))
    for k in g:
        if k[0]<.6 or k[3]-k[1]<70: continue
        a=k[1:]; m=.4*(a[2]-a[0])+25; ok=any(b[0]-m<(a[0]+a[2])/2<b[2]+m and b[1]-m*.8<(a[1]+a[3])/2<b[3]+m*.8 and .3<(a[2]-a[0])/max(1,min(b[2],3840)-max(b[0],0))<4 for b in bb)
        if not ok:
            p=ground(f,s,(a[0]+a[2])/2,min(2150,a[3]-.1*(a[3]-a[1]))); out.append((k[0]*min(1,(a[2]-a[0])/300),f,s,a,p))
print(len(out)); out=[o for o in out if np.hypot(o[4][0]-FR[o[1],o[2]][0][0],o[4][1]-FR[o[1],o[2]][0][1])<45]
C=[]
for o in sorted(out,key=lambda o:-o[0]):
    for c in C:
        if np.hypot(*(c[0][4][:2]-o[4][:2]))<3: c.append(o); break
    else: C.append([o])
C=[c for c in C if sum(o[0] for o in c)>.5]; C.sort(key=lambda c:-sum(o[0] for o in c)); print(len(C)); W,H=300,210; T=[]
for i,c in enumerate(C[:72]):
    _,f,s,a,p=c[0]; im=cv2.imread(f'{S}refvid/{f}/f_{s//2+1:04d}.jpg'); k0=im.shape[1]/3840; w=max(1.35*(a[2]-a[0]),1.35*(a[3]-a[1])*W/H); q=W/w; t=cv2.warpAffine(im,np.float32([[q/k0,0,W/2-(a[0]+a[2])/2*q],[0,q/k0,H/2-(a[1]+a[3])/2*q]]),(W,H),flags=cv2.INTER_AREA if q<1 else cv2.INTER_CUBIC); lab=f'{i} {f[0]}{s} {p[0]:.0f},{p[1]:.0f} n{len(c)}'; cv2.putText(t,lab,(3,14),0,.48,(0,0,0),3); cv2.putText(t,lab,(3,14),0,.48,(0,255,255),1); T.append(t)
    print(i,f,s,p.round(1)[:2].tolist(),[int(z) for z in a],'n',len(c),sorted({o[1]+str(o[2]) for o in c})[:6])
while len(T)%6: T.append(np.zeros((H,W,3),np.uint8))
for n in range(0,len(T),36): cv2.imwrite(f'left{n//36}.jpg',np.vstack([np.hstack(T[j:j+6]) for j in range(n,min(len(T),n+36),6)]),[1,88])
