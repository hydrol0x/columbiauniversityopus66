import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'
# sheet.py OUT start step n cols w
o,a,st,n,c,w=sys.argv[1],*map(int,sys.argv[2:7]); h=w*9//16; r=(n+c-1)//c; im=Image.new('RGB',(c*w,r*h))
for k in range(n):
    s=a+st*k
    try: t=Image.open(f'{S}/all/f_{s//2+1:04d}.jpg').convert('RGB').resize((w,h),Image.LANCZOS)
    except Exception: continue
    ImageDraw.Draw(t).text((3,2),str(s),fill=(255,255,0)); im.paste(t,(k%c*w,k//c*h))
im.save(o,quality=90)
