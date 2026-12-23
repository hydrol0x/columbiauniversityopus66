import re,html,glob,os,time,requests,urllib.parse as U,sys
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
pat=re.compile(sys.argv[1]);k=0
for f in glob.glob('raw/cat/*.html'):
    for u in re.findall(r'src="https://thumb\.wikimedia\.org(/wikipedia/commons/thumb/[^"?]+)',open(f).read()):
        u='https://upload.wikimedia.org'+html.unescape(u);n=U.unquote(u.split('/')[-2])
        if not pat.search(n): continue
        p='cth/'+n.replace('/','_')
        if os.path.exists(p): continue
        u=re.sub(r'/(lossy-page1-|lossless-page1-)?\d+px-',lambda m:'/'+(m.group(1) or '')+'250px-',u);r=S.get(u,timeout=40)
        if r.status_code==200: open(p,'wb').write(r.content);k+=1;print(k,n,flush=True)
        else: print(r.status_code,r.headers.get('retry-after'),n);time.sleep(float(r.headers.get('retry-after',10))+5)
        time.sleep(2.5)
print(k)
