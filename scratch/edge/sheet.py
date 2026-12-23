from PIL import Image,ImageDraw
import glob,os,sys
f=sorted(glob.glob('/tmp/claude-0/s/948675706019/scratchpad/edge/m4/*.jpg')); n=min(8,len(f)); r=(n+3)//4
im=Image.new('RGB',(4*640,r*720))
for i,x in enumerate(f[:8]): p=Image.open(x).convert('RGB').resize((640,720)); ImageDraw.Draw(p).text((6,14),os.path.basename(x),fill=(255,255,0)); im.paste(p,(i%4*640,i//4*720))
im.save('/tmp/claude-0/s/948675706019/scratchpad/edge/m4s0.jpg',quality=88)
