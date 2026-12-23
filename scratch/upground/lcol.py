# lcol.py : mean linear colour film / ours of patches in pairs (film above, ours below, 1920x1080 each)
import sys,numpy as np
from PIL import Image
D=sys.argv[1]
def lin(a): a=a/255.; return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
for q in sys.argv[2:]:
    n,fx,fy,ox,oy,w=q.split(','); im=np.asarray(Image.open(f'{D}/{n}.jpg').convert('RGB')).astype(float); fx,fy,ox,oy,w=map(int,(fx,fy,ox,oy,w)); h=w//2
    a=lin(im[fy-h//2:fy+h//2,fx-w//2:fx+w//2]).reshape(-1,3); b=lin(im[1080+oy-h//2:1080+oy+h//2,ox-w//2:ox+w//2]).reshape(-1,3); print(q,'film',a.mean(0).round(4),'ours',b.mean(0).round(4),'f/o',(a.mean(0)/b.mean(0)).round(2),'sd',(a.mean(1).std()/a.mean()).round(2),(b.mean(1).std()/b.mean()).round(2))
