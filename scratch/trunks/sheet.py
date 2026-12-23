import sys
A=sys.argv[1:]; sys.argv=['film.py']; S='/tmp/claude-0/s/948675706019/scratchpad/'; exec(open(S+'film.py').read().split("if __name__")[0])
D=json.load(open(S+'trunks/survey.json')); T=D['T']; ok=lambda f,s:os.path.exists(f'{REF}{f}/f_{int(s)//2+1:04d}.jpg'); B={int(k):[b for b in v_ if ok(b[1],b[2])] for k,v_ in D['best'].items()}; B={k:b for k,b in B.items() if b}
ks=sorted(B,key=lambda k:B[k][0][0]); a,b=int(A[0]),int(A[1]); W,H=480,640; tiles=[]; cache={}
def film_(f,s):
    if (f,s) not in cache: cache.clear(); lens(f); cache[(f,s)]=film(f,str(s))
    return cache[(f,s)]
for k in ks[a:b]:
    # choose the closest view with the crop well inside
    c=None
    for r,f,s,u,q in B[k]:
        if 350<u<3490 and r>3: c=(r,f,s); break
    if not c: c=B[k][0][:3]
    r,f,s=c; i=film_(f,s); lens(f); size(3840,2160); t=T[k]; uv,d=v.project(np.array([[t[0],t[1],t[4]+1.7]],float),cam(f,str(s))); m=v.focal(cam(f,str(s))[5])/r; w=int(min(3.0*m,1600)); h=w*4//3; u,q=uv[0]; x=int(u-w/2); y=int(min(max(q-h/2,0),2160-h)); x0=max(0,x); cr=i[max(0,y):y+h,x0:min(3840,x+w)]
    ti=np.zeros((H,W,3),np.uint8); g=min(W/cr.shape[1],H/cr.shape[0]); cr=cv2.resize(cr,None,fx=g,fy=g,interpolation=cv2.INTER_AREA); ti[:cr.shape[0],:cr.shape[1]]=cr
    if A[3:] : ti=cv2.convertScaleAbs(ti,alpha=float(A[3]))
    for j,l in enumerate([f'{t[3][:22]} {t[2]}in',f'{t[0]} {t[1]}',f'{f}:{s} {r:.1f}m {w/3:.0f}px/m']): cv2.putText(ti,l,(6,20+22*j),0,.55,(0,0,0),4); cv2.putText(ti,l,(6,20+22*j),0,.55,(0,255,255),1)
    tiles.append(ti)
while len(tiles)%4: tiles.append(np.zeros((H,W,3),np.uint8))
cv2.imwrite(A[2],np.vstack([np.hstack(tiles[k:k+4]) for k in range(0,len(tiles),4)]),[1,88])
