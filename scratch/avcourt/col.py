# col.py DIR VIEW name:x,y,w,h ... : mean sRGB of film and ours in 4K boxes, and linear ratio film/ours
import cv2,sys,numpy as np; W='/tmp/claude-0/s/948675706019/scratchpad/avcourt/'
D,q=sys.argv[1:3]; f,s=q.split(':'); a=cv2.imread(f'{W}film/{f}_{int(s):04d}.jpg'); b=cv2.imread(f'{W}{D}/{f}_{int(s):04d}.jpg')
lin=lambda c:(np.asarray(c,float)/255)**2.2
for r in sys.argv[3:]:
    n,z=r.split(':'); z=z.split('/'); z=z if len(z)>1 else z*2; m=[]
    for i,t in zip((a,b),z): x,y,w,h=map(int,t.split(',')); m.append(i[y:y+h,x:x+w].reshape(-1,3).mean(0)[::-1])
    print(f'{n:12s} film {np.round(m[0]).astype(int)} ours {np.round(m[1]).astype(int)} ratio {np.round(lin(m[0])/lin(m[1]),2)}')
