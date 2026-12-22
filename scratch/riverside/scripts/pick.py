# full-size Panoramax frames -> 1200 px references with position and travel heading in the local frame
import json,sys,os,time,math,requests,collections,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
F=json.load(open('raw/panoramax.json'));C=collections.defaultdict(list)
for f in F: C[f['collection'][:8]].append(f)
for c in C: C[c].sort(key=lambda f:f['properties']['datetime'])
SEL=dict(d7188684=[0,3,5,8,11,13,36,52,57,58,61,72,78,84,85,89,94,98,107,109,123,129,134,146],**{'3c60efa0':[27,57,87,111,147,165,207],'367c3de7':[33,63],'a727316e':[56,72,92,96,100,116,136,140,152,160,172,176,184,192,220,232,248,256,260],'d97941d4':[120,130,136,144,146,148,160,162,170,174,190],'d883c594':[0,1,2,3,4],'3f4a620d':[0],'a1791731':[0],'1a1fe903':[0],'2b7fce89':[0]})
M=json.load(open('raw/pick.json')) if os.path.exists('raw/pick.json') else {}
for c,I in SEL.items():
    L=C[c];XY=np.array([ll2loc(*f['geometry']['coordinates'][:2]) for f in L])
    for i in I:
        k=f'{c}_{i:03d}';f=L[i];p='photos/pano_'+k+'.jpg'
        if not os.path.exists(p):
            r=S.get(f['assets']['sd']['href'],timeout=60)
            if not r.ok: print(k,r.status_code);time.sleep(5);continue
            I_=cv2.imdecode(np.frombuffer(r.content,np.uint8),1);s=1200/I_.shape[1];cv2.imwrite(p,cv2.resize(I_,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),[1,88]);time.sleep(.5)
        a,b=max(0,i-2),min(len(L)-1,i+2);d=XY[b]-XY[a];hd=math.degrees(math.atan2(d[1],d[0]))%360 if np.hypot(*d)>2 else None
        az=f['properties'].get('view:azimuth');M[k]=dict(id=f['id'],x=round(XY[i][0],1),y=round(XY[i][1],1),lat=f['geometry']['coordinates'][1],lon=f['geometry']['coordinates'][0],travel=hd and round(hd),az=az,azloc=None if az is None else round((118.85-az)%360),dt=f['properties']['datetime'][:16],lic=f['properties'].get('license'),who=[q.get('name') for q in f.get('providers',[])] or f['properties'].get('geovisio:producer'))
json.dump(M,open('raw/pick.json','w'),indent=0)
for k,v in M.items(): print(k,v['x'],v['y'],'travel',v['travel'],'az',v['azloc'],v['dt'])
