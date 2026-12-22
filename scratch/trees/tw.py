import cv2,numpy as np
I=[]
for n in ('leaf8_twig','leaf9_branch'):
    a=cv2.imread('assets/textures/%s.png'%n,-1).astype(float); m=a[...,3:]/255; I.append((a[...,:3]*m+225*(1-m)).astype(np.uint8))
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/trees/g1.jpg',np.hstack(I),[1,93])
