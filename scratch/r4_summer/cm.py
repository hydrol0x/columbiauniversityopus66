import urllib.request,urllib.parse,json,sys,time
def api(**k):
    k.update(format='json',action='query'); r=urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(k),headers={'User-Agent':'campus-light-study/1.0'}); return json.load(urllib.request.urlopen(r,timeout=60))
out={}
for q in sys.argv[1:]:
    ns={'gsrnamespace':6}
    d=api(generator='search',gsrsearch=q,gsrlimit=50,prop='imageinfo',iiprop='size|url|extmetadata|metadata',iiextmetadatafilter='DateTimeOriginal',**ns)
    for p in (d.get('query') or {}).get('pages',{}).values():
        i=p['imageinfo'][0]; m={a['name']:a['value'] for a in (i.get('metadata') or []) if a['name'] in('DateTimeOriginal','Model','FocalLengthIn35mmFilm','ExposureTime','FNumber','ISOSpeedRatings')}
        out[p['title']]=(i['width'],i['height'],i['extmetadata'].get('DateTimeOriginal',{}).get('value','')[:40],m,i['url'])
    time.sleep(2)
import re
for t,v in sorted(out.items(),key=lambda x:x[1][3].get('DateTimeOriginal','')):
    d=v[3].get('DateTimeOriginal','')
    if d[5:7] in('05','06','07','08','09') and v[0]*v[1]>4e6: print(t,v)
