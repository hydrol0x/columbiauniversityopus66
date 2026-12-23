import requests,json,time,sys,collections
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
from frame import *
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
F={}
def q(b,d=0):
    s,w,n,e=b
    r=S.get('https://api.panoramax.xyz/api/search',params=dict(bbox=f'{w},{s},{e},{n}',limit=500),timeout=100)
    if not r.ok: print(r.status_code,r.text[:200]);return
    f=r.json().get('features',[])
    if len(f)>=500 and d<5:
        m,o=(s+n)/2,(w+e)/2
        for bb in((s,w,m,o),(s,o,m,e),(m,w,n,o),(m,o,n,e)): time.sleep(.5);q(bb,d+1)
    else:
        for x in f: F[x['id']]=x
        print(b,len(f),len(F),flush=True)
q((40.7995,-73.9665,40.8115,-73.9545))
G=[]
for f in F.values():
    x,y=ll2loc(*f['geometry']['coordinates'][:2]); f['xy']=[x,y]
    if 60<x<520 and -720<y<300: G.append(f)
json.dump(G,open('panoramax.json','w')); print(len(G))
print(collections.Counter((f['collection'][:8],f['properties'].get('datetime','')[:10],str(f['properties'].get('pers:interior_orientation',{}).get('field_of_view'))) for f in G).most_common(60))
