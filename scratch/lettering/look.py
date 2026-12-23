# look at the cut letters shaded: look.py OUT FACE TEXT
import sys; sys.argv, A = [sys.argv[0]], sys.argv[1:]
sys.path.insert(0,'tools'); import cook_type as C, numpy as np
from fontTools.ttLib import TTFont; from PIL import Image, ImageDraw
import os
f=TTFont(os.path.join(C.SRC,C.FACES[int(A[1])])); gs=f.getGlyphSet(); cm=f.getBestCmap(); k=1/700 if 'Cinzel' in C.FACES[int(A[1])] else 1/700
from fontTools.pens.boundsPen import BoundsPen; bp=BoundsPen(gs); gs[cm[72]].draw(bp); k=1/bp.bounds[3]
im=Image.new('RGB',(1500,260),(150,146,138)); d=ImageDraw.Draw(im); x=.2; Z=150; n=0
for c in A[2]:
    if c==' ': x+=.4; continue
    g=C.shape(gs,cm[ord(c)],k,.0035); v,t,D=C.groove(g); n+=len(t)
    for (a,b,e),dd in zip(t,D):
        P=np.c_[v[[a,b,e]][:,:2],-v[[a,b,e]][:,2]*1.0]; N=np.array([-dd[0]*.7,-dd[1]*.7,.7]); up=N[1]; s=.85+.38*up-.12*abs(N[0]); s*=1-.5*v[[a,b,e]][:,2].mean()/.08
        d.polygon([(int((x+q[0])*Z),int((1.35-q[1])*Z)) for q in P],fill=tuple(int(255*min(1,max(0,s))*w) for w in (.6,.57,.52)))
    x+=gs[cm[ord(c)]].width*k+.08
im.save(A[0]); print(n,'tris')
