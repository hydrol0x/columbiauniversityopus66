import requests,json,time,os,sys
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
B=(40.7995,-73.9760,40.8180,-73.9590)
L=dict(shoreline='59xk-wagz',sidewalk='52n9-sdep',curbs='5xvt-8cbk',hydrostruct='6hbv-tek4',monuments='6rrm-vxj9',naturalpoly='8kxq-5wje',waterfeat='8kvz-b7tv',misc='92m5-3pwp',parking='7cgt-uhhz',elevation='9uxf-ng6q',railline='anc7-97cy',openother='b7j8-z8a7',railstruct='dwer-xbgx',median='ees7-4ufv',trees='hn5i-inap',dogruns='hxx3-bwgv',roadbed='i36f-5ih7',recreation='kcqe-vnci',boardwalk='p9cw-7gsv',hydro='pjs3-c3z5',fountains='qnv7-p7a2',transpstruct='r9cu-9r7b',retaining='s2pi-ccum',plazas='ue2e-9jm2',trails='vjbm-hsyr',pavedge='vs44-rznx',turf='weh8-3ujf',openpark='y6ja-fw4f',structures='n8q6-i44s',naturalline='yieu-tq6z',zones='4j29-i5ry',buildings='5zhs-2jue')
s,w,n,e=B
for nm,ds in L.items():
    p=f'raw/{nm}.geojson'
    if os.path.exists(p): continue
    try:
        cols=S.get(f'https://data.cityofnewyork.us/api/views/{ds}/columns.json',timeout=60).json()
        g=[c['fieldName'] for c in cols if c['dataTypeName'] in('point','location','multipolygon','multiline','multilinestring','polygon','line','multipoint')]
        print(nm,ds,g,[c['fieldName'] for c in cols][:40],flush=True)
        if not g: continue
        F=[];off=0
        while 1:
            r=S.get(f'https://data.cityofnewyork.us/resource/{ds}.geojson',params={'$where':f'within_box({g[0]},{n},{w},{s},{e})' if nm in('trees','elevation','monuments','fountains') else f"intersects({g[0]},'POLYGON(({w} {s},{e} {s},{e} {n},{w} {n},{w} {s}))')",'$limit':5000,'$offset':off,'$order':':id'},timeout=120)
            if not r.ok: print('  HTTP',r.status_code,r.text[:200]);break
            f=r.json()['features'];F+=f;off+=len(f)
            if len(f)<5000: break
            time.sleep(.5)
        json.dump({'type':'FeatureCollection','features':F},open(p,'w'));print('  ',len(F),flush=True)
    except Exception as ex: print(nm,'ERR',ex)
    time.sleep(.5)
