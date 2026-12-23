# our.py OUT cols SEC...: solved seconds, film | ours, with ticks
import sys; from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'; out,c=sys.argv[1],int(sys.argv[2]); T=[]
for s in map(int,sys.argv[3:]):
    im=Image.open(f'{S}/full/{s:04d}.png').convert('RGB'); im=im.resize((im.width*5//4,im.height*5//4),Image.LANCZOS); d=ImageDraw.Draw(im); d.text((380,2),str(s),fill=(255,255,0))
    for h in (0,800):
        for x in range(0,640,40): d.line((h+x*1.25,0,h+x*1.25,5),fill=(255,255,0)); d.text((h+x*1.25+2,3),str(x),fill=(255,255,0))
    for y in range(40,360,40): d.line((0,y*1.25,5,y*1.25),fill=(255,255,0)); d.text((7,y*1.25-5),str(y),fill=(255,255,0))
    T.append(im)
W=Image.new('RGB',(c*1604,((len(T)+c-1)//c)*454))
for k,t in enumerate(T): W.paste(t,((k%c)*1604,(k//c)*454))
W.save(out,quality=88)
