# zoom.py NAME X Y [W]: reference | new | difference x8, cut out and enlarged
import sys; from PIL import Image; import numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/speed/'; n,x,y=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); w=int(sys.argv[4]) if len(sys.argv)>4 else 240; h=w*9//16
a=Image.open(S+'ref2/'+n+'.jpg');b=Image.open(S+'new/'+n+'.jpg'); d=Image.fromarray(np.clip(np.abs(np.asarray(a,np.int16)-np.asarray(b,np.int16))*8,0,255).astype(np.uint8))
im=Image.new('RGB',(1920,1080)); box=(x,y,x+w,y+h)
im.paste(d.resize((960,540)),(0,0)); im.paste(d.crop(box).resize((960,540),0),(960,0)); im.paste(a.crop(box).resize((960,540),0),(0,540)); im.paste(b.crop(box).resize((960,540),0),(960,540)); im.save(S+'a.jpg',quality=88)
