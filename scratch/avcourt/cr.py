# cr.py OUT.jpg DIR VIEW U V W [H] : film | ours crop (from saved 4K renders); DIR may be a,b for before/after
import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, cv2, numpy as np
F.LENS['oct23']=[40,0,0]; import json; OVER=json.load(open(S+'avcourt/over.json')); _p=F.poses; F.poses=lambda f:{**_p(f),**{k.split(':')[1]:c for k,c in OVER.items() if k.split(':')[0]==f}}
o,D,q=sys.argv[1:4]; U,V,w=[int(float(t)) for t in sys.argv[4:7]]; h=int(sys.argv[7]) if len(sys.argv)>7 else w*3//4
f,s=F.view(q); c=S+'avcourt/film/'; os.makedirs(c,exist_ok=True); p=f'{c}{f}_{int(s):04d}.jpg'
if not os.path.exists(p): cv2.imwrite(p,F.film(f,s),[1,95])
I=[cv2.imread(p)]+[cv2.imread(f'{S}avcourt/{d}/{f}_{int(s):04d}.jpg') for d in D.split(',') if d!='-']
x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),max(0,2160-h)); I=[i[y:y+h,x:x+w] for i in I if i is not None]
k=float(os.environ.get('K','0')) or (min(1.,1900/(w*len(I))) if w<h*1.6 or w*len(I)<2400 else min(1.,1900/w)); I=[cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC) for i in I]
cv2.imwrite(o,np.hstack(I) if I[0].shape[1]*len(I)<=2000 else np.vstack(I),[1,92])
