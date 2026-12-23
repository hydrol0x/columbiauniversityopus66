import sys
from PIL import Image,ImageDraw
# zoom.py out plate half scale u,v u,v ...   tiles with 10 px ticks
out,P,h,k=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]); im=Image.open(f'/tmp/claude-0/s/948675706019/scratchpad/schermerhorn/ref/{P}.png').convert('RGB'); pts=[tuple(map(int,q.split(','))) for q in sys.argv[5:]]
n=len(pts); c=min(n,4); s=int(2*h*k); W=Image.new('RGB',(c*(s+6),((n+c-1)//c)*(s+6)))
for i,(u,v) in enumerate(pts):
    t=im.crop((u-h,v-h,u+h,v+h)).resize((s,s),Image.LANCZOS); d=ImageDraw.Draw(t)
    for x in range((u-h)//10*10+10,u+h,10): X=(x-u+h)*k; d.line([(X,0),(X,s if x%50==0 else 8)],fill=(255,60,60) if x%50==0 else (90,200,255)); (x%20==0) and d.text((X+1,8),str(x),fill=(255,255,0))
    for y in range((v-h)//10*10+10,v+h,10): Y=(y-v+h)*k; d.line([(0,Y),(s if y%50==0 else 8,Y)],fill=(255,60,60) if y%50==0 else (90,200,255)); (y%20==0) and d.text((9,Y-5),str(y),fill=(255,255,0))
    W.paste(t,(i%c*(s+6),i//c*(s+6)))
W.save(out)
