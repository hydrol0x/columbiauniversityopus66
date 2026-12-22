import sys; from PIL import Image
o=sys.argv[1]; I=[Image.open(f).resize((960,1080)) for f in sys.argv[2:6]]; c=Image.new('RGB',(1920,2160)); [c.paste(i,((k%2)*960,(k//2)*1080)) for k,i in enumerate(I)]; c.save(o,quality=90)
