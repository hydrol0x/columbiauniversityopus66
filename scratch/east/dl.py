import sys,os,hashlib,urllib.parse,time,subprocess,random
L=[l.rstrip('\n').split('|') for l in open('want.txt') if '|' in l]   # dir|File name|width
t0=time.time(); left=[(d,n.strip().replace('File:','').replace(' ','_'),w) for d,n,w in L]; rnd=0
while left and time.time()-t0<5400 and rnd<40:
    rnd+=1; rest=[]
    for d,n,w in left:
        n=n[0].upper()+n[1:]; os.makedirs(d,exist_ok=True); p=f'{d}/{n[:100]}'; p=p if p.lower().endswith(('jpg','jpeg','png')) else p+'.jpg'
        if os.path.exists(p) and os.path.getsize(p)>20000: continue
        h=hashlib.md5(n.encode()).hexdigest(); q=urllib.parse.quote(n); tif=n.lower().endswith(('tif','tiff')); u=f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/'+(f'lossy-page1-{w}px-{q}.jpg' if tif else f'{w}px-{q}')
        r=subprocess.run(['curl','-s','-m','40','-o','tmp.bin','-w','%{http_code}','-A','campus-recreation/1.0',u],capture_output=True,text=True).stdout
        if r=='200' and os.path.getsize('tmp.bin')>20000: os.replace('tmp.bin',p); print('ok',n,flush=True); time.sleep(2)
        elif r in('404','400') : print(r,n,flush=True); rest.append((d,n,'1280' if w=='1920' else '960')) if w!='960' else None; time.sleep(3)
        else: rest.append((d,n,w)); time.sleep(5)
    left=rest; print('round',rnd,'left',len(left),flush=True)
