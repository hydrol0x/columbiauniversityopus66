import numpy as np
from terr0 import *
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad2a2e1538358379f'
import subprocess
open('terrain_old.bin','wb').write(subprocess.run(['git','-C',W,'show','107bee4:assets/world/terrain.bin'],capture_output=True).stdout)
x0,y0,st,Z0=grid('terrain_old.bin'); Z1=np.load('NZ_new.npy'); D=Z1-Z0
at=lambda Z,x,y: float(map_coordinates(Z,[[(y-y0)/st],[(x-x0)/st]],order=1)[0])
print('gate', [(x,round(at(Z0,x,-104.7),2),round(at(Z1,x,-104.7),2)) for x in (-157,-150,-141,-134,-128,-126,-122,-119)])
P=np.load('../raw/lidar_ground.npy')
for x in (-126,-122,-119,-116,-112,-106,-95,-80,-60,-40,0,40,80,100,115,119,123):
    q=P[(abs(P[:,0]-x)<2)&(abs(P[:,1]+104.7)<2)]; print(x, np.round(np.percentile(q[:,2],[10,50,90]),2) if len(q) else None, end=' | ')
print(); print('along x=-122 (east pavement)')
for y in range(-300,340,20): print(y, 'old',round(at(Z0,-122,y)+.15,2),'new',round(at(Z1,-122,y)+.15,2),'lidar',*(np.round(np.median(P[(abs(P[:,0]+122)<1.2)&(abs(P[:,1]-y)<3)][:,2:3],0),2)))

import cv2
def cm(A,lo,hi,c=cv2.COLORMAP_JET): return cv2.applyColorMap(np.clip((A-lo)/(hi-lo)*255,0,255).astype(np.uint8)[::-1],c)
gx,gy=np.gradient(Z1,st); s=np.hypot(gx,gy)
I=[cv2.resize(q,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST) for q in (cm(D,-1,1),cm(s,0,.15,cv2.COLORMAP_VIRIDIS))]; cv2.imwrite('terr.png',np.hstack(I))
print('D at x -313..-300 by y'); 
for y in range(-640,700,40): print(y,[round(at(D,x,y),2) for x in (-320,-312,-306,-300,-292,-284)])
print('beyond', [(x,y,round(at(D,x,y),2)) for x,y in ((-600,0),(-500,-600),(400,-600),(500,0),(300,600),(-200,650),(0,-60),(0,100),(60,-180))])
from terr0 import STREETS
L=P[P[:,0]>-300]
