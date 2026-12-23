import requests,io,json,sys
from PIL import Image
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
for k,s in enumerate(["Hartley Hall Columbia University","Livingston Hall Columbia University","Columbia University dormitories Amsterdam Avenue","Hamilton Hall Columbia University Hartley"]):
    try: r=S.get('https://www.loc.gov/photos/',params=dict(q=s,fo='json',c=10),timeout=40).json()
    except Exception as e: print(s,str(e)[:80]); continue
    for i,x in enumerate(r.get('results',[])[:10]):
        im=[u.split('#')[0] for u in x.get('image_url',[]) if u.split('#')[0].endswith('.jpg')]; t=x.get('title','')[:90]; print(k,i,t,x.get('date'),im[-1] if im else None)
        if im and any(w in t.lower() for w in ('hartley','livingston','columbia','dormitor','hamilton hall')):
            u=im[-1]; d=S.get(u if u.startswith('http') else 'https:'+u,timeout=40)
            if d.ok: I=Image.open(io.BytesIO(d.content)).convert('RGB');I.save(f'L{k}_{i}.jpg');print('   ',I.size)
