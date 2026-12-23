import json,sys,os,time,requests
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
F=json.load(open('raw/panoramax.json'));step={'3fc58e68':1,'cc60d1e8':1,'3c60efa0':3,'367c3de7':3,'d7188684':1,'34712bdd':3,'e466a7aa':3,'d97941d4':2,'a727316e':4,'2b7fce89':4,'1a1fe903':1,'d883c594':1,'e9bcb8c0':1,'3f4a620d':1,'a1791731':1}
import collections;C=collections.defaultdict(list)
for f in F: C[f['collection'][:8]].append(f)
k=0
for c,st in step.items():
    L=sorted(C[c],key=lambda f:f['properties']['datetime'])
    for i,f in enumerate(L):
        x,y=ll2loc(*f['geometry']['coordinates'][:2])
        if i%st or not -760<y<730: continue
        p=f'pano/{c}_{i:03d}.jpg'
        if os.path.exists(p): continue
        if 'mapcomplete' in f['assets']['thumb']['href']: continue
        for t in range(4):
            r=S.get(f['assets']['thumb']['href'],timeout=40)
            if r.ok: open(p,'wb').write(r.content);k+=1;break
            time.sleep(5*(t+1))
        time.sleep(.12)
    print(c,len(L),k,flush=True)
