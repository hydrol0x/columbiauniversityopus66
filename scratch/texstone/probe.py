# probe.py sec u v [sec u v ...] (4K pixels): material, place, normal, film and our linear colour (box of 25 px) (build/morningside)
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, numpy as np, re
v=F.v; W=os.getcwd(); s=open(W+'/src/world.h').read() if os.path.exists(W+'/src/world.h') else ''
import glob
for f in glob.glob(W+'/src/*.h'):
    t=open(f).read()
    if 'M_COUNT' in t and 'enum' in t: s=t
E=[x.strip().split('=')[0].strip() for x in re.sub(r'//.*','',re.search(r'enum Mat[^{]*\{(.*?)\}',s,re.S)[1]).split(',')]
a=sys.argv[1:]; F.lens('tour'); F.size(3840,2160); e=v.Engine('/tmp/pr%d'%os.getpid(),tex=2048,frames=6); D={}
for i in range(0,len(a),3): D.setdefault(a[i],[]).append((int(a[i+1]),int(a[i+2])))
lin=lambda i:(i[...,::-1].astype(float)/255)**2.2
for s,L in D.items():
    f,k=F.view('tour:'+s); c=F.poses(f).get(k); r=e.shot('s',c,F.preset(f,k))
    try: u=F.film(f,k)
    except AttributeError: u=None
    for x,y in L:
        P=v.unproject(np.array([[x,y]],float),np.array([r.z[y,x]]),c)[0]; n=r.id[y,x,1:].astype(float)/127.5-1; b=(slice(y-12,y+13),slice(x-12,x+13)); o=lin(r.rgb[b]).mean((0,1)); q=lin(u[b]).mean((0,1)) if u is not None else o*0
        print(s,x,y,E[int(r.id[y,x,0])],P.round(2),n.round(2),'ours',o.round(4),'film',q.round(4),'f/o',(q/o).round(2),flush=True)
e.close()
import shutil; shutil.rmtree('/tmp/pr%d'%os.getpid(),ignore_errors=True)
