import sys,os
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'
def sheet(items, out, cols=2, w=950):
    ims=[]
    for it in items:
        film,s=it.split(':'); f='%s/refvid/%s/f_%04d.jpg'%(S,film,int(s)//2+1)
        im=Image.open(f); im.draft('RGB',(1920,1080)); im=im.convert('RGB').resize((w,w*9//16),3); ImageDraw.Draw(im).text((8,8),it,fill=(255,0,0)); ims.append(im)
    r=(len(ims)+cols-1)//cols; O=Image.new('RGB',(cols*w,r*(w*9//16)))
    for i,im in enumerate(ims): O.paste(im,((i%cols)*w,(i//cols)*(w*9//16)))
    O.save(out,quality=88)
sheet(sys.argv[2:],sys.argv[1])
