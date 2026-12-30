# From the top folder: python3 docs/handover_dark_faces/heads.py OUTFOLDER   One of side A's heads (ife) in four skin tones, as files for "own FILE" in lists of --shots. No photograph is in it.
import sys; sys.path.insert(0,'tools/person/own')
import headfile as h, numpy as np
from PIL import Image
F='assets/person/face'
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def code(l): l=np.clip(l,0,1); return np.where(l<.0031308,l*12.92,1.055*l**(1/2.4)-.055)
T={'brown':(150,106,82),'dark':(112,76,58),'vdark':(78,54,43),'light':(214,170,148)}
m=h.mean(f'{F}/ife.bin'); s0=np.array(m['look'][0],float)
for k,t in T.items():
    g=lin(np.array(t)/255)/s0
    def col(i): a=lin(np.asarray(i.convert('RGB')).astype(float)/255)*g; return Image.fromarray(np.uint8(np.round(code(a)*255)))
    M,p,q=h.person(F,'ife',colour=col); six=np.array(m['look'],float); six[0]=lin(np.array(t)/255); piv=np.frombuffer(q['TONE'][20:],'<f4').reshape(2,3); q['TONE']=h.tone(six,piv); h.write(f'{sys.argv[1]}/{k}.head',0,q)
