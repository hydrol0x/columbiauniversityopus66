# search commons, download originals, downscale to 1400px. usage: cfetch.py prefix N query...
import sys,io,time,concurrent.futures as cf
from commons import S,get
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
def one(a):
    pre,i,p=a;ii=p['imageinfo'][0];f=f'ref/{pre}_{i:02d}.jpg'
    if ii.get('size',0)>25e6: return f'{f} skip big {p["title"][5:70]}'
    for k in range(4):
        x=S.get(ii['url'].split('?')[0],timeout=50)
        if x.ok: break
        time.sleep(3+3*k)
    try:
        im=Image.open(io.BytesIO(x.content)).convert('RGB');im.thumbnail((1400,1400),Image.LANCZOS);im.save(f,quality=88)
    except Exception as e: return f'{f} ERR {x.status_code}'
    return f'{f} {p["title"][5:85]} | {ii["extmetadata"].get("LicenseShortName",{}).get("value")} {ii["width"]}'
jobs=[]
for a in sys.argv[1:]:
    pre,n,q=a.split(':',2)
    r=get(action='query',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=int(n),prop='imageinfo',iiprop='url|extmetadata|size')
    jobs+=[(pre,i,p) for i,p in enumerate(sorted(r.get('query',{}).get('pages',{}).values(),key=lambda p:p['index']))]
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(one,jobs): print(r,flush=True)
