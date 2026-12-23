import sys; from PIL import Image
o,w,h,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); a=[Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS) for f in sys.argv[5:]]; r=(len(a)+n-1)//n
im=Image.new('RGB',(w*n,h*r)); [im.paste(x,((i%n)*w,(i//n)*h)) for i,x in enumerate(a)]; im.save(o,quality=90)
