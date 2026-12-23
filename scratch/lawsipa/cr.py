# video_match: runs far.  cr.py OUT W VIEW:U:V:WIDTH ... : 4K crops (centre in 2576-pixels), each W wide, side by side in rows of 2; VIEW film:sec
import sys,cv2,numpy as np
W='/tmp/claude-0/s/948675706019/scratchpad/lawsipa/'
A=sys.argv; import importlib.util; sp=importlib.util.spec_from_file_location('film',W+'film.py'); sys.argv=['x']; film=importlib.util.module_from_spec(sp)
try: sp.loader.exec_module(film)
except SystemExit: pass
out,w=A[1],int(A[2]); asp=.62; I=[]
for q in A[3:]:
    f,s,u,v,wd=q.split(':'); k=3840/2576; u,v,wd=float(u)*k,float(v)*k,float(wd)*k; i=film.film(f,int(s)); h=wd*asp
    M=np.float32([[w/wd,0,-(u-wd/2)*w/wd],[0,w/wd,-(v-h/2)*w/wd]]); c=cv2.warpAffine(i,M,(w,int(w*asp)),flags=cv2.INTER_AREA if w<wd else cv2.INTER_CUBIC); cv2.putText(c,q,(8,26),0,.7,(0,0,0),4); cv2.putText(c,q,(8,26),0,.7,(80,255,255),1); I.append(c)
if len(I)>1 and len(I)%2: I.append(I[0]*0)
n=2 if len(I)>1 else 1; cv2.imwrite(out,np.vstack([np.hstack(I[j:j+n]) for j in range(0,len(I),n)]),[1,90])
