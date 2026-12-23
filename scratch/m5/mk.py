import sys
V=[l.split() for l in open(sys.argv[1]) if l.strip()]
M={'rest':'32,0,0,0','walk':'32,.03,0,0','side':'32,0,.03,0','turn':'32,0,0,.4'}
o=[]
def put(tag):
    for v in V: o.append(' '.join([v[0]+'_'+tag]+v[1:]))
o+=['scale 1','move']; put('ref')
for s,n in ((1,'full'),(.7071,'half')):
    o.append('scale %s'%s)
    for m in sys.argv[2].split(','): o.append('move '+M[m]); put(n+'_'+m)
print('\n'.join(o))
