import sys,os,hashlib,urllib.parse,time,cv2,numpy as np,importlib.util
sp=importlib.util.spec_from_file_location('fr','/home/user/columbiauniversityopus66/tools/fetch_refs.py'); fr=importlib.util.module_from_spec(sp); sp.loader.exec_module(fr)
out,wd=sys.argv[1],int(sys.argv[2]); os.makedirs(out,exist_ok=True)
for l in sys.stdin:
    n=l.strip().replace('File:','').replace(' ','_')
    if not n: continue
    n=n[0].upper()+n[1:]; h=hashlib.md5(n.encode()).hexdigest(); q=urllib.parse.quote(n); p=f'{out}/{n[:90]}'; p=p if p.lower().endswith(('jpg','jpeg','png')) else p+'.jpg'
    if os.path.exists(p): continue
    ext='.jpg' if n.lower().endswith(('tif','tiff')) else ''
    pre='lossy-page1-' if ext else ''
    b=fr.get(f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{pre}{wd}px-{q}{ext}') or fr.get(f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}')
    im=cv2.imdecode(np.frombuffer(b,np.uint8),1) if b else None
    if im is None: print('no',n); continue
    if im.shape[1]>wd: im=cv2.resize(im,(wd,im.shape[0]*wd//im.shape[1]),interpolation=cv2.INTER_AREA)
    cv2.imwrite(p,im,[1,90]); print('ok',im.shape,n,flush=True)
