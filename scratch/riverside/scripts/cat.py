import requests,sys,json
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
for q in sys.argv[1:]:
    r=S.get('https://data.cityofnewyork.us/api/catalog/v1',params=dict(q=q,limit=60,domains='data.cityofnewyork.us'),timeout=60).json()
    print('=====',q)
    for x in r['results']:
        a=x['resource'];print(a['id'],a['type'],a['parent_fxf'],a['name'][:80],a.get('updatedAt','')[:10])
