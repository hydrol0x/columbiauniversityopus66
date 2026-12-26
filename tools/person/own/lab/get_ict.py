import urllib.request, numpy as np, json, concurrent.futures as cf, time, os
B='https://raw.githubusercontent.com/USC-ICT/ICT-FaceKit/master/FaceXModel/'
D='/work/face/lab/ict/'
def get(n):
    for k in range(5):
        try: return urllib.request.urlopen(B+n,timeout=60).read().decode()
        except Exception as e: err=e; time.sleep(2*k+1)
    raise err
def verts(t): return np.array([l.split()[1:4] for l in t.split('\n') if l.startswith('v ')],np.float32)
g=get('generic_neutral_mesh.obj'); open(D+'generic.obj','w').write(g)
v0=verts(g); cfg=json.loads(get('vertex_indices.json')); json.dump(cfg,open(D+'cfg.json','w'))
names=[f'identity{i:03d}' for i in range(100)]+cfg['expressions']
out={}
def one(n): return n,verts(get(n+'.obj'))-v0
with cf.ThreadPoolExecutor(5) as ex:
    for n,d in ex.map(one,names): out[n]=d
np.savez(D+'ict.npz',v0=v0,names=np.array(names),d=np.stack([out[n] for n in names]).astype(np.float32))
print(v0.shape, v0.min(0), v0.max(0))
