import requests,sys,time
S=requests.Session();S.headers['User-Agent']='campus-map-builder/1.0 (research)'
A='https://commons.wikimedia.org/w/api.php'
def get(**p):
    p.update(format='json')
    for k in range(6):
        r=S.get(A,params=p,timeout=30)
        try: return r.json()
        except ValueError: time.sleep(float(r.headers.get('retry-after',2+k*2)))
    return {}
def cat(c,depth,seen):
    if c in seen: return
    seen.add(c)
    for m in get(action='query',list='categorymembers',cmtitle='Category:'+c,cmlimit=500,cmtype='file|subcat').get('query',{}).get('categorymembers',[]):
        if m['ns']==6: print(c,'|',m['title'],flush=True)
        elif depth>0: cat(m['title'][9:],depth-1,seen)
if __name__=='__main__':
    seen=set()
    for c in sys.argv[1:]: cat(c,2,seen)
