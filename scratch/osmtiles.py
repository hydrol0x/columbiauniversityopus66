import requests,json,time,os
S=requests.Session();S.headers['User-Agent']='campus-map-builder/1.0'
B=(40.7995,-73.9745,40.8175,-73.9525);NY,NX=3,3
t0=time.time();allel={}
def q(b):
    s=','.join(map(str,b))
    return f'[out:json][timeout:50];(way({s});node[~"."~"."]({s});relation["type"="multipolygon"]({s}););out body geom;'
for i in range(NY):
    for j in range(NX):
        p=f'raw/osm_{i}{j}.json'
        b=(B[0]+(B[2]-B[0])*i/NY,B[1]+(B[3]-B[1])*j/NX,B[0]+(B[2]-B[0])*(i+1)/NY,B[1]+(B[3]-B[1])*(j+1)/NX)
        k=0
        while not os.path.exists(p) and time.time()-t0<1500:
            try:
                r=S.post('https://overpass.kumi.systems/api/interpreter',data={'data':q(b)},timeout=55)
                d=r.json();
                if d.get('elements') and 'remark' not in d: open(p,'w').write(r.text)
            except Exception as e: k+=1;time.sleep(2)
        if os.path.exists(p):
            for e in json.load(open(p))['elements']: allel[(e['type'],e['id'])]=e
        else: print('missing',i,j)
json.dump({'elements':list(allel.values())},open('raw/osm.json','w'));print(len(allel))
