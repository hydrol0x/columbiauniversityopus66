import requests,re,html,json,time,os,urllib.parse as U
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
def page(u,n):
    p='raw/cat/'+n
    if os.path.exists(p): return open(p).read()
    for k in range(5):
        r=S.get(u,timeout=60)
        if r.status_code==200: open(p,'w').write(r.text);time.sleep(4);return r.text
        if r.status_code==404: return ''
        time.sleep(float(r.headers.get('retry-after',30))+10)
    return ''
Q=['Riverside Park (Manhattan)']+[f'Riverside Park (Manhattan) in {y}' for y in (2009,2012,2013,2015,2020,2021,2022,2023,2024,2025,2026)]+['Cherry Walk','Riverside Drive (Manhattan)','Henry Hudson Parkway','Henry Hudson Parkway in Manhattan','Sakura Park','Amiable Child Monument',"Andy Kessler Skatepark",'Freedom Tunnel','Claremont Inn (Manhattan)',"Grant's Tomb"]
O=json.load(open('raw/catfiles.json')) if os.path.exists('raw/catfiles.json') else {}
for c in Q:
    t=page('https://commons.wikimedia.org/wiki/Category:'+U.quote(c.replace(' ','_')),re.sub(r'\W+','_',c)+'.html')
    f=sorted(set(html.unescape(x) for x in re.findall(r'title="(File:[^"]*)"',t)));s=sorted(set(html.unescape(x) for x in re.findall(r'title="Category:([^"]*)"',t)))
    O[c]=f;print(c,len(f),flush=True);json.dump(O,open('raw/catfiles.json','w'))
