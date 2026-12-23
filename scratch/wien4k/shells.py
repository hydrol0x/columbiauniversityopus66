import sys,numpy as np,cv2
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lawsipa'); import lod2
B={b:s for b,n,s in lod2.load() if b in(1083609,1083610)}
for b,S in B.items():
    print(b,len(S))
    for t,q in S:
        n=np.zeros(3)
        for i in range(len(q)): n+=np.cross(q[i],q[(i+1)%len(q)])
        A=np.linalg.norm(n)/2; n/=max(1e-9,np.linalg.norm(n))
        if A>4: print(t,f'A {A:6.1f} n {n.round(2)}','x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f'%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max()),len(q))
W,H=1500,1300; im=np.full((H,W,3),255,np.uint8); sc=19
P=lambda x,y:(int((x-215)*sc),int((-25-y)*sc))
for b,S in B.items():
    fl=[(q[:,2].mean(),q) for t,q in S if t!='W' and abs(q[:,2].max()-q[:,2].min())<99 and len(q)>=3]
    fl.sort(key=lambda t:t[0])
    for z,q in fl:
        n=np.zeros(3)
        for i in range(len(q)): n+=np.cross(q[i],q[(i+1)%len(q)])
        if n[2]<=0: continue
        c=int((z-40)*5); cv2.fillPoly(im,[np.array([P(*p[:2]) for p in q])],(255-c,230,120+c//2 if c<250 else 255)); cv2.polylines(im,[np.array([P(*p[:2]) for p in q])],True,(0,0,0),1)
        if n[2]/2>6: c=q.mean(0); cv2.putText(im,f'{z:.1f}',P(c[0]-1.2,c[1]),0,.5,(0,0,200),1)
for x in range(215,290,5): cv2.putText(im,str(x),P(x,-25.5),0,.4,(0,0,0),1); cv2.line(im,P(x,-25),P(x,-95),(200,200,200),1)
for y in range(-90,-25,5): cv2.putText(im,str(y),P(215.2,y),0,.4,(0,0,0),1); cv2.line(im,P(215,y),P(290,y),(200,200,200),1)
cv2.imwrite('plan.png',im)
