from view import *; import sys
px,light=sky2(sys.argv[1]); out=sys.argv[2]; print('light',light)
rows=[]
for s in map(int,sys.argv[3:]):
    cam=K[str(s)]; e=expo(OLD:=globals().setdefault('OLD',oldsky('overcast')),s,cam)[1]; pr=cv2.imread(S+f'full/{s:04d}.png')[:,:,::-1].astype(float); z=np.load(S+f'full/{s:04d}.npz')['z']; d,uv=dirs(cam); c=lookup(px,d); im=post(c,2.**e,'overcast',uv); r=pr[:,640:].copy(); r[z==0]=im[z==0]; mm=cv2.erode(((z==0)&(pr[:,:640].mean(2)>115)).astype(np.uint8),np.ones((9,9)))>0; mm[:34,560:]=False; A,B=pr[:,:640][mm],im[mm]; la,lb=A.mean(1),B.mean(1); print(s,'film',A.mean(0).round().astype(int),'sd %.0f p5 %.0f p95 %.0f'%(la.std(),*np.percentile(la,(5,95))),'| new',B.mean(0).round().astype(int),'sd %.0f p5 %.0f p95 %.0f'%(lb.std(),*np.percentile(lb,(5,95))),'corr %.2f'%np.corrcoef(la,lb)[0,1]); rows.append(np.hstack([pr[:,:640],r]))
    rows[-1]=rows[-1].astype(np.uint8).copy(); cv2.putText(rows[-1],str(s),(5,20),0,.6,(255,0,0),2)
if len(rows)%2: rows.append(rows[-1]*0)
cv2.imwrite(out,np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)])[:,:,::-1])
