# px.py IMG x,y,w,h[:x,y,w,h] ... : mean linear colour film | ours and the factor our albedo needs (in halves of a crops picture; second box for ours if shifted)
import sys,cv2,numpy as np
i=cv2.imread(sys.argv[1]).astype(float)/255; W=i.shape[1]//2; lin=lambda c: np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
k=i.shape[1]/1920 if i.shape[1]>1920 else 1
for a in sys.argv[2:]:
    p=a.split(':'); b=[[int(float(t)*k) for t in q.split(',')] for q in p]; o=b[-1]
    x,y,w,h=b[0]; F=i[y:y+h,x:x+w].reshape(-1,3)[:,::-1]; x,y,w,h=o; O=i[y:y+h,W+x:W+x+w].reshape(-1,3)[:,::-1]
    f,q=lin(F).mean(0),lin(O).mean(0); print(a,'film',(F.mean(0)*255).round(),'ours',(O.mean(0)*255).round(),'x',(f/q).round(2))
