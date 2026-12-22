# cmp3.py OUT DIR SEC... : film | before | after rows
import sys; from PIL import Image,ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'; out,d=sys.argv[1:3]; N=[int(x) for x in sys.argv[3:]]; W,H=720,405
im=Image.new('RGB',(3*W,len(N)*H))
for k,s in enumerate(N):
    a=Image.open(f'{S}/full/{s:04d}.png').convert('RGB'); w=a.width//2; L=a.crop((0,0,w,a.height)).resize((W,H),Image.LANCZOS); R=a.crop((w,0,2*w,a.height)).resize((W,H),Image.LANCZOS)
    im.paste(L,(0,k*H)); im.paste(R,(W,k*H)); im.paste(Image.open(f'{d}/s{s:04d}.jpg').convert('RGB').resize((W,H),Image.LANCZOS),(2*W,k*H)); ImageDraw.Draw(im).text((4,k*H+3),str(s),fill=(255,0,255))
im.save(out,quality=90)
