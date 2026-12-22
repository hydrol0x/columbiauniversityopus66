# mon.py OUT DIR name:x0,y0,x1,y1[:H] ... (coordinates in the 1920x1080 frame): film left, ours right, stacked
import sys
from PIL import Image
out,d=sys.argv[1:3]; rows=[]
for a in sys.argv[3:]:
    p=a.split(':'); im=Image.open(f'{d}/{p[0]}.jpg').convert('RGB'); x0,y0,x1,y1=map(int,p[1].split(',')); H=int(p[2]) if len(p)>2 else 500
    A=im.crop((x0,y0,x1,y1)); B=im.crop((x0,y0+1080,x1,y1+1080)); k=H/(y1-y0); s=(int((x1-x0)*k),H); r=Image.new('RGB',(s[0]*2+6,H),(255,0,255)); r.paste(A.resize(s,3),(0,0)); r.paste(B.resize(s,3),(s[0]+6,0)); rows.append(r)
W=max(r.size[0] for r in rows); o=Image.new('RGB',(W,sum(r.size[1]+6 for r in rows)),(255,0,255)); y=0
for r in rows: o.paste(r,(0,y)); y+=r.size[1]+6
o.save(out,quality=88); print(o.size)
