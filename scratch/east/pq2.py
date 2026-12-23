import requests,json,time,sys,collections
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
from frame import *
F={f['id']:f for f in json.load(open('/tmp/claude-0/s/948675706019/scratchpad/riverside/raw/panoramax.json'))}; print(len(F))
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
r=S.get('https://panoramax.openstreetmap.fr/api/search',params=dict(bbox='-73.9665,40.7995,-73.9545,40.8115',limit=1000),timeout=100).json()['features']; print(len(r))
for f in r: F[f['id']]=f
G=[]
for f in F.values():
    x,y=ll2loc(*f['geometry']['coordinates'][:2]); f['xy']=[x,y]
    if 60<x<520 and -720<y<300: G.append(f)
json.dump(G,open('panoramax.json','w')); print(len(G))
C=collections.defaultdict(list)
for f in G: C[(f['collection'][:8],f['properties'].get('datetime','')[:10],str(f['properties'].get('pers:interior_orientation',{}).get('field_of_view')))].append(f)
import numpy as np
for k,v in sorted(C.items(),key=lambda t:-len(t[1])): a=np.array([f['xy'] for f in v]); print(k,len(v),a.min(0).round(),a.max(0).round())
