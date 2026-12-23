# one polite pass: 12 s between requests, honours Retry-After, checkpoints every step
import requests,json,time,os
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
A='https://commons.wikimedia.org/w/api.php'
def get(**p):
    p.update(format='json')
    for k in range(20):
        time.sleep(12);r=S.get(A,params=p,timeout=60)
        if r.status_code==200:
            j=r.json()
            if 'error' not in j: return j
            print(j['error'],flush=True);return {}
        w=float(r.headers.get('retry-after',30))+20+15*k;print('  wait',r.status_code,w,flush=True);time.sleep(w)
    return {}
P=json.load(open('raw/commons_titles.json')) if os.path.exists('raw/commons_titles.json') else {}
pts=[(40.8045,-73.9705),(40.8075,-73.9685),(40.8105,-73.9660),(40.8135,-73.9635),(40.8160,-73.9620)]
for la,lo in pts:
    r=get(action='query',list='geosearch',gscoord=f'{la}|{lo}',gsradius=450,gslimit=500,gsnamespace=6)
    for g in r.get('query',{}).get('geosearch',[]): P[g['title']]=dict(lat=g['lat'],lon=g['lon'],src='geo')
    json.dump(P,open('raw/commons_titles.json','w'));print('geo',la,len(P),flush=True)
