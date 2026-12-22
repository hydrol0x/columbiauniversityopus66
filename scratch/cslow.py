# polite, single-threaded reference fetch
import requests,io,time,os,json
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
S=requests.Session();S.headers['User-Agent']='campus-map-builder/1.0 (research)'
Q=[l.strip().split(':') for l in open('queries.txt') if l.strip()]
def req(u,**k):
    w=20
    for t in range(12):
        r=S.get(u,timeout=60,**k)
        if r.status_code==200: return r
        w=max(w,float(r.headers.get('retry-after',0)));time.sleep(min(w,300));w*=1.5
    return None
meta=json.load(open('ref/meta.json')) if os.path.exists('ref/meta.json') else {}
for pre,n,q in Q:
    if pre+'_done' in meta: continue
    r=req('https://commons.wikimedia.org/w/api.php',params=dict(action='query',format='json',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=n,prop='imageinfo',iiprop='url|extmetadata|size'))
    if not r or 'query' not in r.json(): print('gave up',pre,flush=True);continue
    for i,p in enumerate(sorted(r.json().get('query',{}).get('pages',{}).values(),key=lambda p:p['index'])):
        ii=p['imageinfo'][0]
        if ii.get('size',0)>18e6: continue
        x=req(ii['url'].split('?')[0]);f=f'ref/{pre}_{i:02d}.jpg'
        if not x: continue
        try: im=Image.open(io.BytesIO(x.content)).convert('RGB')
        except Exception: continue
        im.thumbnail((1400,1400),Image.LANCZOS);im.save(f,quality=88)
        meta[f]=[p['title'],ii['extmetadata'].get('LicenseShortName',{}).get('value')];time.sleep(2)
    meta[pre+'_done']=1;json.dump(meta,open('ref/meta.json','w'));print(pre,'ok',flush=True);time.sleep(6)
