import sys,glob
from PIL import Image
d=sys.argv[1]; F=sorted(glob.glob(d+'/rank_*.jpg')); I=[Image.open(f).convert('RGB') for f in F]; rows=[]
for i in I:
    for k in range(i.height//360): rows.append(i.crop((0,k*360,1280,k*360+360)))
rows=[r for r in rows if r.getextrema()!=((0,0),)*3][:int(sys.argv[2]) if len(sys.argv)>2 else 99]
o=Image.new('RGB',(1280,360*len(rows))); [o.paste(r,(0,360*k)) for k,r in enumerate(rows)]; o.save(d+'/all.jpg',quality=88); print(o.size)
