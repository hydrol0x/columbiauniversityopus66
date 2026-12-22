import requests,json,time,sys
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
from frame import *
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
F={}
def q(b,d=0):
    s,w,n,e=b
    r=S.get('https://api.panoramax.xyz/api/search',params=dict(bbox=f'{w},{s},{e},{n}',limit=1000),timeout=120)
    if not r.ok: print(r.status_code,r.text[:200]);return
    f=r.json().get('features',[])
    if len(f)>=1000 and d<5:
        m,o=(s+n)/2,(w+e)/2
        for bb in((s,w,m,o),(s,o,m,e),(m,w,n,o),(m,o,n,e)): time.sleep(.5);q(bb,d+1)
    else:
        for x in f: F[x['id']]=x
        print(b,len(f),len(F),flush=True)
q((40.8036,-73.9735,40.8172,-73.9600))
json.dump(list(F.values()),open('raw/panoramax.json','w'))
import collections
print(collections.Counter((f['collection'],f['properties'].get('datetime','')[:10],str(f['properties'].get('pers:interior_orientation',{}).get('field_of_view'))) for f in F.values()).most_common(60))
