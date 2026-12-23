# Commons 330 px thumbnails only (the size its rate limiter serves), one every 3 s, stops after 4 refusals
import hashlib,time,os,requests,urllib.parse as U
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0';bad=0
for l in open('raw/queue330.txt').read().splitlines():
    f='small/'+l.replace(' ','_').replace('/','_')
    if os.path.exists(f): continue
    n=l.replace(' ','_');h=hashlib.md5(n.encode()).hexdigest();e=U.quote(n)
    r=S.get(f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{e}/330px-{e}'+('.jpg' if n.lower().endswith(('.tif','.tiff')) else ''),timeout=60)
    if r.status_code==200: open(f,'wb').write(r.content);bad=0
    else:
        print(r.status_code,l,flush=True)
        if r.status_code==429:
            bad+=1;time.sleep(float(r.headers.get('retry-after',10))+20)
            if bad>60: break
    time.sleep(45)
print('done',flush=True)
