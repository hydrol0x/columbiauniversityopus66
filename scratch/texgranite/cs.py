import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f7f89f7e59fa8ec/tools'); import cook_walls as C, cv2, numpy as np
C.SCAN='src'; out=[]
for n in ('th_castle_wall_slates',):
    f=C.faces(n); i=cv2.imread(f'src/{n}.basecolor.jpg'); 
    for k,(x,y,w,h) in enumerate(f):
        a=i[y*8:(y+h)*8,x*8:(x+w)*8]; s=min(230/a.shape[1],110/a.shape[0]); a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); t=np.zeros((120,240,3),np.uint8); t[:a.shape[0],:a.shape[1]]=a; cv2.putText(t,str(k),(5,114),0,.6,(0,255,255),2); out.append(t)
while len(out)%7: out.append(out[0]*0)
cv2.imwrite('cs.jpg',np.vstack([np.hstack(out[k:k+7]) for k in range(0,len(out),7)]))
