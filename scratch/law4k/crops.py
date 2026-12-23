# crops.py OUTDIR film:sec=U,V,W[,H];U,V,W... ... : film | ours cut-outs of the 4K picture, one 4K render per view  (uses video_match)
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/law4k'); import film as F; v=F.v; import numpy as np,cv2
out=sys.argv[1]; os.makedirs(out,exist_ok=True); e=None
for a in sys.argv[2:]:
    q,l=a.split('='); f,s=F.view(q); u=F.film(f,s); F.size(3840,2160); e=e or v.Engine('/tmp/law%d'%os.getpid(),tex=2048,frames=14); r=e.shot('s',F.cam(f,s),F.preset(f,s)).rgb.copy(); cv2.imwrite(f'{out}/full_{f}_{s}.jpg',r,[1,93])
    for k,c in enumerate(l.split(';')):
        t=list(map(int,c.split(','))); U,V,W=t[:3]; H=t[3] if len(t)>3 else W*2//3; x=max(0,min(3840-W,U-W//2)); y=max(0,min(2160-H,V-H//2)); p=np.hstack([u[y:y+H,x:x+W],np.zeros((H,8,3),np.uint8),r[y:y+H,x:x+W]])
        if p.shape[1]>2400: p=cv2.resize(p,(2400,int(p.shape[0]*2400/p.shape[1])),interpolation=cv2.INTER_AREA)
        cv2.putText(p,f'{q} {U},{V},{W}',(10,34),0,1,(0,255,255),2); cv2.imwrite(f'{out}/{f}_{s}_{k}.jpg',p,[1,92])
e.close()
