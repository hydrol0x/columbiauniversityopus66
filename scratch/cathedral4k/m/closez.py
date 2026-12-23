# bare ground of the cathedral close from the city's lidar (class 2), 2 m grid, centimetres
import numpy as np, struct, sys
P=np.load('pts.npy'); G=P[P[:,3]==2]; x0,y0,s,W,H=146.,-592.,2.,115,106
S=np.zeros((H,W)); N=np.zeros((H,W)); V=[[[] for _ in range(W)] for _ in range(H)]
for p in G:
    i=int(round((p[0]-x0)/s)); j=int(round((p[1]-y0)/s))
    if 0<=i<W and 0<=j<H: V[j][i].append(p[2])
Z=np.full((H,W),np.nan)
for j in range(H):
    for i in range(W):
        if len(V[j][i])>=4: Z[j,i]=np.percentile(V[j][i],35)
# the steps and landings of the west front, terraces against walls: pull to the pavement level (they are modelled as stone)
for j in range(H):
    y=y0+j*s
    if -459<y<-397:
        z=np.nanmedian([Z[j,i] for i in range(0,2)]);
        for i in range(W):
            if 147.5<x0+i*s<167: Z[j,i]=z if y>-459 else np.nan
M=np.isnan(Z); print('empty',M.mean()); Z[M]=np.nanmean(Z)
for it in range(4000):
    A=np.pad(Z,1,mode='edge'); L=(A[:-2,1:-1]+A[2:,1:-1]+A[1:-1,:-2]+A[1:-1,2:])/4; Z[M]=L[M]
open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f2e00db1d2079db/assets/world/close_z.bin','wb').write(struct.pack('<fffii',x0,y0,s,W,H)+np.round(Z*100).astype('<i2').tobytes())
import cv2
im=cv2.applyColorMap(((Z-Z.min())/(Z.max()-Z.min())*255).astype(np.uint8)[::-1],cv2.COLORMAP_TURBO); im[M[::-1]]=im[M[::-1]]//2; cv2.imwrite('closez.png',cv2.resize(im,None,fx=8,fy=8,interpolation=cv2.INTER_NEAREST)); print(Z.min(),Z.max())
