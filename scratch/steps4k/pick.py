import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad/'
import importlib.util as iu; a=sys.argv[1:]; sys.argv=['film']; sp=iu.spec_from_file_location('film',S+'film.py'); F=iu.module_from_spec(sp); sp.loader.exec_module(F)
import re; f,s=F.view(a[0]); F.film(f,s); F.size(3840,2160); e=F.v.Engine('/tmp/pick%d'%os.getpid(),tex=1024,frames=4); w=e.shot('s',F.cam(f,s),F.preset(f,s))
M=[x.split('=')[0].strip() for x in re.sub(r'//.*','',re.search(r'enum Mat[^{]*\{(.*?)\};',open('src/world.h').read(),re.S)[1]).replace('\n',' ').split(',')]
for p in a[1:]:
    x,y=map(int,p.split(',')); q=w.id[y,x]; print(p,q,w.rgb[y,x], getattr(w,'z',None) is not None and w.z[y,x])
print(w.id.shape,w.__dict__.keys(),len(M)); e.close()
