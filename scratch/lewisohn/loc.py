import urllib.request,urllib.parse,json,time
for q in ("School of Mines Columbia University","Columbia University Earl Hall Broadway","Columbia University New York Detroit Publishing campus","Columbia University panorama Morningside Heights"):
    try: r=json.loads(urllib.request.urlopen(urllib.request.Request('https://www.loc.gov/photos/?'+urllib.parse.urlencode(dict(q=q,fo='json',c=25)),headers={'User-Agent':'campus-recreation/1.0'}),timeout=60).read())
    except Exception as e: print(q,e); continue
    print('##',q)
    for x in r.get('results',[]): print(x.get('title','')[:100],'|',x.get('date'),'|',(x.get('image_url') or [''])[-1][:140])
    time.sleep(3)
