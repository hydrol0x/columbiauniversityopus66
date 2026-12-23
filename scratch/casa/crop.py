import sys
from PIL import Image, ImageDraw
P=Image.open('/tmp/claude-0/s/948675706019/scratchpad/casa/photo.png')
def g(n,b,k,st=50,gam=.8):
    a=P.crop(b).point(lambda v:int(255*(v/255)**gam)).resize((int((b[2]-b[0])*k),int((b[3]-b[1])*k)),3).convert('RGB'); d=ImageDraw.Draw(a)
    for x in range((b[0]//st+1)*st,b[2],st): d.line([((x-b[0])*k,0),((x-b[0])*k,8)],fill=(255,0,0)); d.text(((x-b[0])*k+2,0),str(x),fill=(255,60,0))
    for y in range((b[1]//st+1)*st,b[3],st): d.line([(0,(y-b[1])*k),(8,(y-b[1])*k)],fill=(255,0,0)); d.text((2,(y-b[1])*k),str(y),fill=(255,60,0))
    a.save('/tmp/claude-0/s/948675706019/scratchpad/casa/'+n)
if __name__=='__main__': g(sys.argv[1],tuple(int(v) for v in sys.argv[2].split(',')),float(sys.argv[3]))
