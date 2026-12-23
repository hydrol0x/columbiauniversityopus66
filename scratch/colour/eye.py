# eye.py OUTDIR: sheets of film | ours at equal exposure and white balance (log mean of the lined-up picture), from pairs written by film.py
import sys,glob,cv2,numpy as np,os
d=sys.argv[1]; W=800
lin=lambda i:(i.astype(np.float32)/255)**2.2
rows=[]
for f in sorted(glob.glob(d+'/*_????.jpg')):
    i=cv2.imread(f); a,b=[cv2.resize(q,(W,W*9//16),interpolation=cv2.INTER_AREA) for q in (i[:1080],i[1080:])]; A,B=lin(a),lin(b); k=(a.max(-1)<225)&(b.max(-1)<225)&(a.max(-1)>8); g=np.exp(np.mean(np.log(A[k]+.004)-np.log(B[k]+.004),0)); g=g.mean()*np.clip(g/g.mean(),.9,1.1)
    c=(np.clip(B*g,0,1)**(1/2.2)*255).astype(np.uint8); cv2.putText(a,os.path.basename(f)[:-4]+' x%.2f'%g.mean(),(8,24),0,.7,(0,255,255),2); rows.append(np.hstack([a,c]))
for k in range(0,len(rows),3): cv2.imwrite(f'{d}/eye_{k//3:02d}.jpg',np.vstack(rows[k:k+3]),[1,90])
print(len(rows))
