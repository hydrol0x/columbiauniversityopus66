import sys
from PIL import Image
# zoom.py out scale sec x0 y0 x1 y1 [sec ...] crops of footage frames, stacked
out,sc=sys.argv[1],float(sys.argv[2]); a=sys.argv[3:]; ims=[]
for i in range(0,len(a),5):
    s=int(a[i]); x0,y0,x1,y1=map(int,a[i+1:i+5]); ims.append(Image.open(f'../all/f_{s//2+1:04d}.jpg').convert('RGB').crop((x0,y0,x1,y1)).resize((int((x1-x0)*sc),int((y1-y0)*sc)),Image.LANCZOS))
W=max(i.width for i in ims); H=sum(i.height for i in ims); S=Image.new('RGB',(W,H)); y=0
for i in ims: S.paste(i,(0,y)); y+=i.height
S.save(out,quality=90)
