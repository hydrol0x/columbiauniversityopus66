# read Commons file pages (HTML, 4 s apart): licence, author, location, heading, source
import requests,re,html,json,time,os,sys,urllib.parse as U
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0'
M=json.load(open('raw/meta.json')) if os.path.exists('raw/meta.json') else {}
for t in sys.stdin.read().splitlines():
    t=t.strip()
    if not t or t in M: continue
    r=S.get('https://commons.wikimedia.org/wiki/File:'+U.quote(t.replace(' ','_')),timeout=60)
    if r.status_code!=200: print(r.status_code,t,r.headers.get('retry-after'),flush=True);time.sleep(float(r.headers.get('retry-after',5))+5);continue
    h=r.text;d={}
    m=re.search(r'geohack\.php\?[^"]*?params=([\d.]+)_([NS])_([\d.]+)_([EW])[^"]*',h)
    if m: d['lat']=float(m[1])*(1 if m[2]=='N' else -1);d['lon']=float(m[3])*(1 if m[4]=='E' else -1);q=re.search(r'heading:([\d.NSEW]+)',m[0]);d['heading']=q[1] if q else None
    x=re.sub(r'<(script|style)[\s\S]*?</\1>','',h);x=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x)))
    m=re.search(r'(Creative Commons [A-Z][^.]{5,80}(?:license|Dedication)|public domain in the United States|released this work into the public domain|This work is in the public domain|CC0)',x);d['lic']=m[1] if m else ''
    m=re.search(r'class="licensetpl_short"[^>]*>([^<]*)',h);d['lic']=html.unescape(m[1]) if m else d['lic']
    m=re.search(r'Date and time of data generation ([\d:, A-Za-z]{8,40})',x);d['date']=m[1] if m else ''
    m=re.search(r'Description (.{0,400}?) (?:Date|Source)',x);d['desc']=m[1][:300] if m else ''
    d['loc']=re.findall(r'(?:loc\.gov/pictures/item/|habshaer/)[^"\s<]*',h)[:3]
    m=re.search(r'Lens focal length ([\d.]+) mm',x);d['f']=m[1] if m else '';m=re.search(r'Camera model (.{3,30}?) (?:Author|Exposure)',x);d['cam']=m[1] if m else ''
    m=re.search(r'35 mm film (?:equivalent)?[^\d]*([\d.]+)',x);d['f35']=m[1] if m else ''
    M[t]=d;json.dump(M,open('raw/meta.json','w'),indent=0);print(t[:60],d,flush=True);time.sleep(4)
