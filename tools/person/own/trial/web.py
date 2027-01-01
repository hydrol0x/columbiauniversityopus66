# the engine of the trial for browsers: objects of the release where nothing has changed, the rest compiled anew
import os,re,subprocess,shutil,glob,concurrent.futures as cf
T='/work/face/engine/tree/'; R='/work/repo/build-web/o/'; O=T+'build-web/o/'; os.makedirs(O,exist_ok=True)
names=[os.path.basename(f)[:-2] for f in glob.glob(R+'*.o') if os.path.basename(f)[:-2] not in ('flora_lawns','masonry_test','pushplates','surface_test')]+['ownhead','ownskin','ownhair']; inc={}
def includes(f,seen):
    if f in seen or not os.path.exists(f): return seen
    seen.add(f)
    if f not in inc: inc[f]=re.findall(r'#include "([^"]+)"',open(f,errors='replace').read())
    for i in inc[f]:
        for d in (T+'src/',T+'third_party/'): includes(d+i,seen)
    return seen
changed={T+'src/'+f for f in ('person.h','render.h','ownhead.h','main.cpp','person.cpp','render.cpp','ownhead.cpp','ownskin.cpp','ownhair.h','ownhair.cpp')}
todo=[]
for n in names:
    s=T+'src/%s.cpp'%n; s=s if os.path.exists(s) else T+'third_party/meshoptimizer/%s.cpp'%n; o=O+n+'.o'; hit=includes(s,set())&changed
    if not hit:
        if not os.path.exists(o): os.link(R+n+'.o',o) if False else shutil.copy(R+n+'.o',o)
    elif not os.path.exists(o) or os.path.getmtime(o)<max(os.path.getmtime(f) for f in hit|{s}): todo.append((s,o))
print(len(names),'objects,',len(todo),'to compile:',' '.join(os.path.basename(s) for s,_ in todo),flush=True)
E='. /opt/emsdk/emsdk_env.sh >/dev/null 2>&1; export PATH=/opt/emsdk/upstream/emscripten:$PATH; cd %s; '%T
def one(j): r=subprocess.run(['bash','-c',E+'ccache em++ -std=c++17 -O3 -ffast-math -msimd128 -Isrc -Ithird_party -c %s -o %s'%j],capture_output=True,text=True); return j,r.returncode,r.stderr
bad=0
with cf.ThreadPoolExecutor(2) as p:
    for (s,o),c,e in p.map(one,todo):
        if c: bad=1; print(s,e[:3000],flush=True)
if not bad:
    os.system('cd %sbuild-web/o && rm -f flora_lawns.o masonry_test.o pushplates.o surface_test.o; bash %s../bin/weblink.sh 2>&1 | head -5; ls -la %sbuild-web/*.wasm'%(T,T,T))
