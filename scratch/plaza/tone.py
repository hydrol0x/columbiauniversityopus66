"""tone.py DIR VIEW name fx fy ox oy r ... : mean colour of film at fx fy and of ours at ox oy (half size r), linear ratio film/ours"""
import sys,cv2,numpy as np
O='/tmp/claude-0/s/948675706019/scratchpad/plaza/'; d,q=sys.argv[1],sys.argv[2].replace(':','_'); A=cv2.imread(f'{O}film/{q}.jpg')[...,::-1]; B=cv2.imread(f'{O}{d}/{q}.jpg')[...,::-1]; a=sys.argv[3:]
L=lambda c:np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
for i in range(0,len(a)-5,6):
    n=a[i]; fx,fy,ox,oy,r=map(int,a[i+1:i+6]); f=A[fy-r:fy+r,fx-r:fx+r].reshape(-1,3).mean(0); o=B[oy-r:oy+r,ox-r:ox+r].reshape(-1,3).mean(0); print('%-14s film %3d %3d %3d  ours %3d %3d %3d  lin ratio %.2f %.2f %.2f'%((n,)+tuple(f)+tuple(o)+tuple(L(f/255)/L(o/255))))
