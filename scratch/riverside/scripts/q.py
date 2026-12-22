# slow queue for Commons images (1280 px standard thumbnails); list in raw/queue.txt, re-read each loop
import hashlib,time,os,requests,urllib.parse as U
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
gap=8.;fails={}
def url(n,w):
    n=n.replace(' ','_');h=hashlib.md5(n.encode()).hexdigest();e=U.quote(n)
    return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{e}/{w}px-{e}'+('.jpg' if n.lower().endswith(('.tif','.tiff')) else ''),f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{e}'
t0=time.time()
while time.time()-t0<9000:
    L=[l.rstrip('\n') for l in open('raw/queue.txt') if l.strip()];todo=[l for l in L if not os.path.exists('big/'+l.replace(' ','_').replace('/','_')) and fails.get(l,0)<3]
    if not todo: time.sleep(15);continue
    l=todo[0];a,b=url(l,1280);r=S.get(a,timeout=60)
    if r.status_code in(400,404): r=S.get(b,timeout=90)   # original smaller than 1280
    if r.status_code==200: open('big/'+l.replace(' ','_').replace('/','_'),'wb').write(r.content);print('ok',l,len(r.content),flush=True);gap=max(4,gap*.9)
    elif r.status_code==429: w=float(r.headers.get('retry-after',10))+35;gap=10;print('429',time.strftime('%H:%M:%S'),flush=True);time.sleep(w)
    else: fails[l]=fails.get(l,0)+1;print(r.status_code,l,flush=True)
    time.sleep(gap)
