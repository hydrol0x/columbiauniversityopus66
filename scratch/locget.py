import requests,sys,os,json,io,re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
S=requests.Session();S.headers['User-Agent']='campus-map-builder/1.0 (research)'
Q={"m1":"Columbia University, Manhattan 2020","m2":"Columbia University, Graduation 2021","m3":"Columbia University NYC demonstration campus","m4":"Columbia University Morningside Heights exterior","m5":"Columbia University chapel Manhattan","m6":"Teachers College Columbia University building","m7":"Barnard College building New York","m8":"Broadway 116th street New York","m9":"Riverside Church Manhattan 2020","ma":"General Grant National Memorial exterior photo"}
os.makedirs('loc',exist_ok=True);meta={}
def q(kv):
    k,s=kv
    try: r=S.get('https://www.loc.gov/photos/',params=dict(q=s,fo='json',c=12),timeout=50).json()
    except Exception as e: return k,str(e)[:80]
    out=[]
    for i,x in enumerate(r.get('results',[])[:12]):
        im=[u for u in x.get('image_url',[]) if u.split('#')[0].endswith('.jpg')]
        if not im: continue
        out.append((x.get('title','')[:90],x.get('date'),im[-1].split('#')[0],x.get('id')))
        try:
            u=im[-1].split('#')[0]; d=S.get(u if u.startswith('http') else 'https:'+u,timeout=50)
            if d.status_code==200: I=Image.open(io.BytesIO(d.content)).convert('RGB');I.thumbnail((1500,1500));I.save(f'loc/{k}_{i:02d}.jpg',quality=88);meta[f'{k}_{i:02d}']=out[-1]
        except Exception as e: pass
    return k,len(out)
with ThreadPoolExecutor(3) as p:
    for r in p.map(q,Q.items()): print(r)
json.dump(meta,open('loc/meta2.json','w'),indent=0)
for k in sorted(meta): print(k,meta[k][0],meta[k][1],Image.open(f'loc/{k}.jpg').size)
