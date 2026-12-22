# grid.py OUT cols SEC...: film frames with coordinate ticks every 40 px (640x360 coordinates)
import sys; from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'; out,c=sys.argv[1],int(sys.argv[2]); T=[]; sc=1.5
for s in map(int,sys.argv[3:]):
    im=Image.open(f'{S}/all/f_{s//2+1:04d}.jpg').convert('RGB').resize((960,540),Image.LANCZOS); d=ImageDraw.Draw(im); d.text((400,2),str(s),fill=(255,255,0))
    for x in range(0,640,40): d.line((x*sc,0,x*sc,5),fill=(255,255,0)); d.text((x*sc+2,3),str(x),fill=(255,255,0))
    for y in range(40,360,40): d.line((0,y*sc,5,y*sc),fill=(255,255,0)); d.text((7,y*sc-5),str(y),fill=(255,255,0))
    T.append(im)
W=Image.new('RGB',(c*964,((len(T)+c-1)//c)*544))
for k,t in enumerate(T): W.paste(t,((k%c)*964,(k//c)*544))
W.save(out,quality=88)
