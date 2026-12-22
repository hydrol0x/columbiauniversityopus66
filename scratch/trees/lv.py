import cv2,numpy as np
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a96b0cb63142c1c03/assets/textures/'
out=[]
for f in ('leaf0_plane','leaf1_elm','leaf2_locust','leaf4_autumn','leaf5_magnolia','leaf10_bough'):
    a=cv2.imread(W+f+'.png',-1); al=a[...,3:]/255.; im=(a[...,:3]*al+np.array([230,200,170])*(1-al)).astype(np.uint8); im=cv2.resize(im,(560,560),interpolation=cv2.INTER_AREA); cv2.putText(im,f,(5,20),0,.6,(0,0,255),2); out.append(im)
cv2.imwrite('g1.jpg',np.vstack([np.hstack(out[:3]),np.hstack(out[3:])]))
