from PIL import Image
import sys
d=sys.argv[1]; n=sys.argv[3:]; w=int(sys.argv[2]); cols=int(1920//w)
ims=[Image.open(f'{d}/{k}.jpg') if '/' not in k else Image.open(k+'.jpg') for k in n]; h=int(w*ims[0].height/ims[0].width)
W=Image.new('RGB',(w*cols,h*((len(n)+cols-1)//cols)))
for i,k in enumerate(ims): W.paste(k.resize((w,h),Image.LANCZOS),((i%cols)*w,(i//cols)*h))
W.save('sheet.jpg',quality=88)
