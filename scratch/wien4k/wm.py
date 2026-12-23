import sys,time,json,urllib.parse,requests
S=requests.Session(); S.headers['User-Agent']='campus-recreation/1.0'
def api(p):
    for k in range(6):
        r=S.get('https://commons.wikimedia.org/w/api.php',params=dict(format='json',**p),timeout=30)
        if r.status_code==200:
            j=r.json()
            if 'error' not in j: return j
        time.sleep(float(r.headers.get('retry-after') or 10)+5*k)
    return {}
for q in sys.argv[1:]:
    j=api(dict(action='query',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=20,prop='imageinfo',iiprop='url|size')); print('##',q)
    for p in (j.get('query') or {}).get('pages',{}).values(): print(p['title'],p['imageinfo'][0]['width'],p['imageinfo'][0]['height'],p['imageinfo'][0]['url'])
    time.sleep(12)
