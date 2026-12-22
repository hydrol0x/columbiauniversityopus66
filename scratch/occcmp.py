import cv2,glob,os,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'; R=[]
for a in sorted(glob.glob(S+'/occ1/*.jpg')):
    x,y=cv2.imread(a),cv2.imread(a.replace('occ1','occ0')); d=np.abs(cv2.GaussianBlur(x,(0,0),1.5).astype(int)-cv2.GaussianBlur(y,(0,0),1.5)).max(-1); R.append(((d>14).sum(),os.path.basename(a),x,y,d))
R.sort(key=lambda r:-r[0]); print([(r[0],r[1]) for r in R[:14]])
cv2.imwrite(S+'/occcmp.jpg',np.vstack([np.hstack([r[2],r[3],np.dstack([np.clip(r[4]*4,0,255).astype('u1')]*3)]) for r in R[:5]]))
