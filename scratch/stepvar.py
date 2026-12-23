# block-to-block colour on the steps: film (top half) against ours (bottom half) in the pairs of film.py. Windows as large as a third of a block on the lit faces; spread of L, a, b after a smooth trend is taken out
import cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/edge/m4/'
R={'tour_0232':(150,790,1200,1060),'tour_0240':(1330,640,1900,1060),'tour_0240b':(0,600,480,1060)}
for k,(x0,y0,x1,y1) in R.items():
    a=cv2.imread(S+k[:9]+'.jpg'); o=[]
    for h in (0,1):
        c=a[h*1080+y0:h*1080+y1,x0:x1]; L=cv2.cvtColor((c/255.).astype(np.float32),cv2.COLOR_BGR2LAB)
        w=cv2.blur(L,(41,7)); t=cv2.GaussianBlur(L,(0,0),75); d=w-t; d=d[20:-20:7,30:-30:20].reshape(-1,3); f=(L-w)[20:-20,30:-30].reshape(-1,3)
        q=np.percentile(d,[5,95],0); o.append('mean %.0f %.1f %.1f | block sd L %.2f a %.2f b %.2f | 5-95%% a %.1f b %.1f'%(*L.reshape(-1,3).mean(0),*d.std(0),*(q[1]-q[0])[1:]))
    print(k,'film',o[0]); print(k,'ours',o[1])
