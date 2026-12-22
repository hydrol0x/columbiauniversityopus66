import os,sys
sys.argv=['x'];exec(open('scripts/geo2.py').read().split("pts=[")[0])
seen=set()
def cat(c,d):
    if c in seen: return
    seen.add(c);cont={}
    while 1:
        r=get(action='query',list='categorymembers',cmtitle='Category:'+c,cmlimit=500,cmtype='file|subcat',**cont)
        for m in r.get('query',{}).get('categorymembers',[]):
            if m['ns']==6: P.setdefault(m['title'],{}).setdefault('cats',[]).append(c)
            elif d>0: cat(m['title'][9:],d-1)
        json.dump(P,open('raw/commons_titles.json','w'));print(c,len(P),flush=True)
        if 'continue' in r: cont=r['continue']
        else: break
for c in ['Cherry Walk',"Riverside Park (Manhattan)"]+[f'Riverside Park (Manhattan) in {y}' for y in (2009,2012,2013,2015,2020,2021,2022,2023,2024,2025,2026)]+["Grant's Tomb",'Riverside Drive (Manhattan)','Henry Hudson Parkway','Henry Hudson Parkway in Manhattan','Sakura Park','Amiable Child Monument','Andy Kessler Skatepark','Freedom Tunnel','General Grant National Memorial','Rolling Bench','The Rolling Bench',"Woman's Health Protective Association Fountain",'Claremont Inn (Manhattan)','Riverside Drive']: cat(c,0)
