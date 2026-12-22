import cv2,numpy as np,glob
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-acb992b5f348f473c/assets/textures/'
r=[]
for n in ['08_hexpaver','09_asphalt','10_sidewalk','05_granite','16_lawn','17_ivy','18_litter','19_gravel','21_schist','22_ashlar','23_concrete','14_bark_rough']:
    a=cv2.resize(cv2.imread(R+n+'_c.jpg'),(400,400),interpolation=cv2.INTER_AREA); print(n,a.reshape(-1,3).mean(0)[::-1]); cv2.putText(a,n,(5,20),0,.6,(0,0,255),2); r.append(a)
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/riverbuild/tex.jpg',np.vstack([np.hstack(r[i:i+4]) for i in (0,4,8)]))
