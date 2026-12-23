import numpy as np,cv2,glob,sys
D=sys.argv[1]; R=[]; rows=[]
for f in sorted(glob.glob(D+'/*.npz')):
    d=np.load(f); u,o,r=d['film'],d['ours'],float(d['r']); s=int(f.split('/')[-1][:4])
    g=cv2.cvtColor(u,cv2.COLOR_BGR2GRAY).astype(float); b=cv2.GaussianBlur(g,(0,0),r*.6)-cv2.GaussianBlur(g,(0,0),r*2.2); yy,xx=np.mgrid[-150:150,-150:150]; b[np.hypot(xx,yy)>60+r]=-99; y,x=np.unravel_index(b.argmax(),b.shape)
    R.append((s,r,b.max(),u[max(0,y-60):y+60,max(0,x-60):x+60],o[90:210,90:210],y,x,u,o))
G=[]
for s,r,p,a,b,*_ in R:
    q=lambda i:cv2.resize(i,(180,180)); a=q(a); cv2.putText(a,f'{s} r{r:.0f}',(4,14),0,.45,(0,255,255),1); G.append(np.vstack([a,q(b)]))
while len(G)%10: G.append(np.zeros_like(G[0]))
cv2.imwrite('lamps.jpg',np.vstack([np.hstack(G[i:i+10]) for i in range(0,len(G),10)]),[1,93])
