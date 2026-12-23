# sh2.py OUT cols W dir name... : contact sheet of renders
import sys; from PIL import Image,ImageDraw
out,c,W,d=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; N=sys.argv[5:]; H=W*9//16
im=Image.new('RGB',(c*W,(len(N)+c-1)//c*H))
for k,n in enumerate(N):
    p=Image.open(f'{d}/{n}.jpg').convert('RGB').resize((W,H),Image.LANCZOS); im.paste(p,(k%c*W,k//c*H)); ImageDraw.Draw(im).text((k%c*W+4,k//c*H+3),n,fill=(255,0,255))
im.save(out,quality=90)
