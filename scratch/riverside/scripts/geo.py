import requests,json,time,sys
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
from frame import *
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
A='https://commons.wikimedia.org/w/api.php'
def get(**p):
    p.update(format='json',maxlag=10)
    time.sleep(4)
    for k in range(12):
        r=S.get(A,params=p,timeout=40)
        if r.status_code==429 or r.status_code>=500: time.sleep(float(r.headers.get('retry-after',10+k*5))+3);continue
        try:
            j=r.json()
            if 'error' in j and j['error'].get('code')=='maxlag': time.sleep(5);continue
            return j
        except ValueError: time.sleep(5+k*5)
    return {}
P={}
pts=[(40.8035,-73.9712),(40.8060,-73.9705),(40.8060,-73.9680),(40.8078,-73.9690),(40.8095,-73.9675),(40.8095,-73.9650),(40.8112,-73.9660),(40.8130,-73.9640),(40.8130,-73.9615),(40.8148,-73.9630),(40.8165,-73.9610),(40.8180,-73.9610)]
for la,lo in pts:
    r=get(action='query',list='geosearch',gscoord=f'{la}|{lo}',gsradius=330,gslimit=500,gsnamespace=6,gsprop='type|name')
    for g in r.get('query',{}).get('geosearch',[]): P[g['title']]=dict(lat=g['lat'],lon=g['lon'],src='geo')
    time.sleep(.6)
print('geo',len(P),flush=True);json.dump(P,open('raw/commons_titles.json','w'))
seen=set()
def cat(c,d):
    if c in seen: return
    seen.add(c);cont={};print('  cat',c,len(P),flush=True);json.dump(P,open('raw/commons_titles.json','w'))
    while 1:
        r=get(action='query',list='categorymembers',cmtitle='Category:'+c,cmlimit=500,cmtype='file|subcat',**cont)
        for m in r.get('query',{}).get('categorymembers',[]):
            if m['ns']==6: P.setdefault(m['title'],{}).setdefault('cats',[]).append(c)
            elif d>0: cat(m['title'][9:],d-1)
        time.sleep(.4)
        if 'continue' in r: cont=r['continue']
        else: break
for c,d in [('Riverside Park (Manhattan)',2),('Riverside Drive (Manhattan)',1),("Grant's Tomb",2),('Cherry Walk',1),('Henry Hudson Parkway',1),('Sakura Park',1),('Amiable Child Monument',1),('Riverside Church',1),("Women's Health Protective Association Fountain",1),('General Daniel Butterfield (Borglum)',1),('Claremont Playground',0),('Riverside Drive Viaduct',1),('Freedom Tunnel',1)]:
    n=len(P);cat(c,d);print(c,len(P)-n,flush=True)
json.dump(P,open('raw/commons_titles.json','w'));print(len(P),sorted(seen))
