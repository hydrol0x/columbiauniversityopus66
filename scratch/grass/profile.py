# brightness of the turf by distance, blades against bare surface: profile.py DIR
import cv2,numpy as np,sys,math
d=sys.argv[1]; G='/tmp/claude-0/s/948675706019/scratchpad/grass/'
for n in ('overcast','golden','dusk','summer'):
    a=cv2.imread(f'{G}{d}/A_{n}.jpg'); b=cv2.imread(f'{G}{d}/off/A_{n}.jpg')
    if a is None or b is None: continue
    out=[]
    for ds in (2.2,3,4,6,8,12,16,22,30,40):
        r=[]
        for im in (a,b):
            h,w=im.shape[:2]; f=h/2/math.tan(math.radians(31)); th=math.atan2(1.6,ds)-math.radians(14); y=int(h/2+f*math.tan(th)); 
            if y>=h-3: r.append(None); continue
            k=max(1,h//120); q=(im[y-k:y+k+1,int(w*.45):int(w*.98)].reshape(-1,3)[:,::-1]/255.)**2.2; r.append(q.mean(0))
        if r[0] is None: out.append('   -   '); continue
        L=lambda c:c@[.21,.72,.07]; out.append('%.2f/%.2f/%.2f'%(L(r[0])/L(r[1]),(r[0][0]/r[0][1])/(r[1][0]/r[1][1]),L(r[0])*100))
    print(n,' '.join(out))
