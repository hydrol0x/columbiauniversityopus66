import sys,os
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae3cacda2dfa55618/tools'; sys.path.insert(0,R)
import cv2,numpy as np
G='/tmp/claude-0/s/948675706019/scratchpad/grass/'; F='/tmp/claude-0/s/948675706019/scratchpad/all/'
import video_match as vm
def film(s): i=cv2.resize(cv2.imread(F+f'f_{int(s)//2+1:04d}.jpg'),(vm.W,vm.H),interpolation=cv2.INTER_AREA); return vm.undistort(i,vm.FOV,vm.K1)
def lab(i,t,w=640): i=cv2.resize(i,(w,w*i.shape[0]//i.shape[1]),interpolation=cv2.INTER_AREA); cv2.putText(i,t,(8,22),0,.6,(0,0,0),4); cv2.putText(i,t,(8,22),0,.6,(255,255,255),1); return i
rows=[]
for s in ('420','684','1306','1456','2264','910'):
    a=cv2.imread(G+f'w/film/film{s}.jpg'); 
    if a is None: continue
    rows.append(np.hstack([lab(film(s),f'film {s} s'),lab(cv2.imread(G+f'before/film{s}.jpg'),'before'),lab(a,'after')]))
if rows: cv2.imwrite(G+'final_film.jpg',np.vstack(rows),[1,88])
b=G+'base/'; d=G+'w/v7/'; r=[]
for n in ('A_overcast','B_overcast','C_overcast'):
    r.append(np.hstack([lab(cv2.imread(b+n+'.jpg'),n[0]+' before',960),lab(cv2.imread(d+n+'.jpg'),n[0]+' after',960)]))
cv2.imwrite(G+'final_before_after.jpg',np.vstack(r),[1,88])
N=['E_overcast','F_overcast','G_overcast','H_overcast','A_clear','C_clear','B_golden','A_dusk','B_summer','R_overcast']; I=[lab(cv2.imread(d+n+'.jpg'),n,960) for n in N if os.path.exists(d+n+'.jpg')]
cv2.imwrite(G+'final_views.jpg',np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I)//2*2,2)]),[1,88])
