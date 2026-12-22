import sys; fn=sys.argv[1]; sys.argv=['x']
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/cf.py').read())
x=np.load(D+fn); C=quads(x); rows=[]
for V in Vw:
    b=sil(V,C); a=V['m']; ya,xa=np.nonzero(a); yb,xb=np.nonzero(b*(1-V['ig'])); sh=(xa.mean()-xb.mean(),ya.mean()-yb.mean()); dx,dy=np.clip(sh,-5,5); b=sil(V,C,dx,dy); o=np.zeros((*a.shape,3),np.uint8); o[...,2]=a*255; o[...,1]=b*255; o[...,0]=V['ig']*90; o=cv2.resize(o,None,fx=2,fy=2); cv2.putText(o,V['q']+' %.1f %.1f'%sh,(6,20),0,.55,(255,255,255),1); rows.append(o)
while len(rows)%4: rows.append(np.zeros_like(rows[0]))
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/uris4k/v1.jpg',np.vstack([np.hstack(rows[k:k+4]) for k in range(0,len(rows),4)]))
