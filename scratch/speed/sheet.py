import glob,sys; from PIL import Image
F=sorted(glob.glob('/dev/shm/sp_%s/*.png'%sys.argv[1]))[int(sys.argv[3]):]; im=Image.new('RGB',(1920,1080))
for i,f in enumerate(F[:20]): im.paste(Image.open(f).resize((384,216)),(i%5*384,i//5*216))
im.save(sys.argv[2],quality=85)
