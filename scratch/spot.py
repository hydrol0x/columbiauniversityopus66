import sys,os,json; T='/home/user/columbiauniversityopus66/tools'; sys.path.insert(0,T)
src=open(T+'/cook_world.py').read(); j=src.index('street = pts'); S='/tmp/claude-0/s/948675706019/scratchpad/'; box=list(map(float,sys.argv[1:5])); sys.argv=['x',S+'raw',S+'junk']; os.makedirs(S+'junk',exist_ok=True)
ns={}; exec(compile(src[:j],'c','exec'),ns)
for p in sorted(map(tuple,ns['pts'])):
    if box[0]<p[0]<box[2] and box[1]<p[1]<box[3]: print('%.1f %.1f %.2f'%p)
r=json.load(open(S+'raw/retaining.geojson'))
for f in r['features']:
    g=f['geometry']; c=g['coordinates']
    while isinstance(c[0][0],list): c=c[0]
    q=[ns['ll2loc'](*k[:2]) for k in c]; xs=[a for a,b in q]; ys=[b for a,b in q]
    if max(xs)>box[0] and min(xs)<box[2] and max(ys)>box[1] and min(ys)<box[3]: print(g['type'],{k:v for k,v in f['properties'].items() if v and k in('elevation','feat_code','height')},[(round(a,1),round(b,1)) for a,b in q][:20])
