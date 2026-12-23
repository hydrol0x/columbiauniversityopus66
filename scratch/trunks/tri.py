# film | before | after crops: tri.py OUT GAIN SEC U V W H [SEC...]   (coordinates in the 1920x1080 half of the pair pictures); AFTER dir from env A
import cv2,sys,numpy as np,os
T='/tmp/claude-0/s/948675706019/scratchpad/trunks/'; A=os.environ.get('A','a1'); g=float(sys.argv[2]); q=sys.argv[3:]; rows=[]
z=float(os.environ.get('Z','1'))
for k in range(0,len(q),5):
    s,u,v,w,h=[int(x) for x in q[k:k+5]]; b=cv2.imread(T+f'before/tour_{s:04d}.jpg'); a=cv2.imread(T+f'{A}/tour_{s:04d}.jpg'); H=b.shape[0]//2 if b is not None else a.shape[0]//2
    c=[i[o:o+h,u:u+w] for i,o in ((a,v),(b,H+v),(a,H+v)) if i is not None]; c=[cv2.convertScaleAbs(cv2.resize(x,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC) if z!=1 else x,alpha=g) for x in c]; rows.append(np.hstack([cv2.copyMakeBorder(x,0,4,0,6,cv2.BORDER_CONSTANT,value=(255,255,255)) for x in c]))
W=max(r.shape[1] for r in rows); cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(r,0,0,0,W-r.shape[1],cv2.BORDER_CONSTANT) for r in rows]),[1,90])
