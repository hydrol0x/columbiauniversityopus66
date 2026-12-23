import gzip,sys,collections as C
f=sys.argv[1]; V=[l.split()[0] for l in open('/tmp/claude-0/s/948675706019/scratchpad/spcpu/views.txt') if l.strip()]
D=C.defaultdict(lambda:[0,0,0,0]); P=C.defaultdict(lambda:C.defaultdict(int)); G=C.defaultdict(lambda:[0,0,0,0,set()])
for l in gzip.open(f,'rt'):
    a=l.split(); fr=int(a[0]); n=a[2] if not a[2].startswith('static') else 'static'; sh='shadow' if a[1]!='main' else 'main'
    t=int(a[5]); px=int(a[6]); P[fr][a[1]+('/st' if n=='static' else '')]+=t
    d=D[(sh,n,a[3])]; d[0]+=t; d[1]+=px; d[2]+=int(a[4]); d[3]+=1
    g=G[(sh,n)]; g[0]+=t; g[1]+=px; g[2]+=int(a[4]); g[3]+=1; g[4].add(fr)
N=len(P)
print('views',N)
for fr in sorted(P): print('%-14s'%V[fr],' '.join('%s %.2f'%(k,v/1e6) for k,v in sorted(P[fr].items())))
for sh in ('main','shadow'):
    tot=sum(v[0] for k,v in D.items() if k[0]==sh); print(sh,'total M tris/view %.2f'%(tot/N/1e6))
    for k,v in sorted(((k,v) for k,v in D.items() if k[0]==sh),key=lambda x:-x[1][0])[:int(sys.argv[2]) if len(sys.argv)>2 else 45]:
        print('  %-24s lod %s  %7.0f k/view %5.1f%%  copies %8d draws %5d tri/copy %6d px/tri %.2f'%(k[1],k[2],v[0]/N/1e3,100*v[0]/tot,v[2],v[3],v[0]/max(1,v[2]),v[1]/max(1,v[0])))
