import urllib.request,json,urllib.parse
u='https://www.loc.gov/photos/?'+urllib.parse.urlencode(dict(q='Columbia University South Hall library Gottscho',fo='json',c=40))
try:
    r=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'campus-recreation/1.0'}),timeout=60).read())
    for x in r['results']: print(x.get('date'),x.get('title'),x.get('id'),(x.get('image_url') or [''])[-1])
except Exception as e: print(e)
