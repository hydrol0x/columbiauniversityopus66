import sys; from PIL import Image
o=sys.argv[1]; w=int(sys.argv[2]); n=int(sys.argv[3]); L=[Image.open(f).convert('RGB') for f in sys.argv[4:]]
L=[i.resize((w,int(i.height*w/i.width)),Image.LANCZOS) for i in L]; h=max(i.height for i in L); r=(len(L)+n-1)//n
s=Image.new('RGB',(w*n,h*r)); [s.paste(i,(k%n*w,k//n*h)) for k,i in enumerate(L)]; s.save(o,quality=90); print(s.size)
