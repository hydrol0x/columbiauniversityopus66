import urllib.request,urllib.parse,json,time
seen=set()
for q in ("Columbia University 1923 postcard","Earl Hall Columbia University","Columbia University campus","Columbia University New York City","Columbia University Broadway 116th Street"):
  for sp in (1,2):
    try: r=json.loads(urllib.request.urlopen(urllib.request.Request('https://www.loc.gov/photos/?'+urllib.parse.urlencode(dict(q=q,fo='json',c=50,sp=sp)),headers={'User-Agent':'campus-recreation/1.0'}),timeout=60).read())
    except Exception as e: print(q,str(e)[:80]); continue
    for x in r.get('results',[]):
        u=(x.get('image_url') or [''])[-1]
        if u in seen or 'gdcmassbook' in u or 'columbia' not in str(x.get('title','')+str(x.get('description',''))).lower(): continue
        seen.add(u); print(x.get('title','')[:90],'|',str(x.get('date'))[:10],'|',u[:130])
    time.sleep(2)
