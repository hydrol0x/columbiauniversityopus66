# phone2.py DIR...: strength of the phone shift frame by frame: reds of the tour (light from the greys of the frame) against the colour the other films give the same material
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
BN=names(); P=json.load(open(S+'colour/cams.json')); D=sys.argv[1:]
def lights(O): k=(O[:,9]/O[:,8]>.78)&(O[:,9]/O[:,8]<1.06); return k
REF={}
for f in ('drone1','drone2','feb21','kid'):
    X=load(D[0],f+'_*'); X['lum'][:]=0; p=dict(P[f],ed=0,ee=0,dr=1,db=1,er=1,eb=1,vig=.0); O=obs(X,p,mn=8); g=lights(O)
    for s in np.unique(O[:,0]):
        a=g&(O[:,0]==s)
        if a.sum()<2: continue
        e=np.array([wmed(O[a,5+j],O[a,4]**.5) for j in range(3)])
        for r in O[(O[:,0]==s)&~g]:
            b=r[8:11]*np.exp(r[5:8]-e)
            if b[1]/b[0]<.72: REF.setdefault((r[1],r[2]),{}).setdefault(f,[]).append(np.log(b/b[0]))
ref={k:np.mean([np.median(q,0) for q in v.values()],0) for k,v in REF.items() if sum(len(q) for q in v.values())>=5 and len(v)>=2}; print(len(ref),'reds with a reference', {N[int(k[0])]+' '+BN.get(int(k[1]),'-')[:12]:tuple(np.exp(v[1:]).round(2)) for k,v in ref.items()})
p=dict(F.CAM); rows=[]
for d in D:
    X=load(d,'tour_*'); c=invert(X['u'],p); f=shade_factor(X,p); ours=(X['h']+X['g'])*f; ok=(X['u'].max(1)<238)&(X['u'].min(1)>3)&(X['z']<80)
    for s in np.unique(X['s']):
        k=ok&(X['s']==s); al=X['a']; gr=k&(al[:,1]/al[:,0]>.78)&(al[:,1]/al[:,0]<1.06)&np.isin(X['m'],[N.index(m) for m in ('LIMESTONE','PALESTONE','JURA','STEP','GRANITE','AGGREGATE','HEX','TERRACOTTA','SLAB','KERB')])
        if gr.sum()<150: continue
        e=np.median(np.log(np.maximum(c[gr],1e-4)/np.maximum(ours[gr],1e-4)),0); E=np.exp(e)      # film over ours on greys (the shift hardly moves these)
        for (m,b),v in ref.items():
            q=k&(X['m']==m)&(X['b']==b)
            if q.sum()<40: continue
            L=ours[q]/al[q]*E; t=np.median(L,0); red=np.median(c[q],0); want=np.exp(v)*t; want=want/want[0]*red[0]      # what stood there, by the other films
            sh=1.08-.52*min(np.interp(s,*zip(*LT)),.75); PH=(want[1]-red[1])/max(red[0]-sh*want[1],1e-6)      # c.g = g + PH*(s g - r)
            rows.append((s,PH,want[1]/want[0],red[1]/red[0],q.sum(),N[int(m)],BN.get(int(b),'-')[:14]))
rows.sort(); A=np.array([(r[0],r[1],r[2],r[4]) for r in rows]); import collections
if '-v' in os.environ.get('V',''): [print(r) for r in rows]
print('strength by time (median, 25-75 %)')
for a,b in ((0,250),(250,330),(330,500),(500,700),(700,860),(860,960),(960,1100),(1100,1250),(1250,1450),(1450,1700),(1700,1900),(1900,2012),(2012,2500)):
    k=(A[:,0]>=a)&(A[:,0]<b)
    if k.sum(): print('  %4d-%4d n %3d  %s'%(a,b,k.sum(),np.percentile(A[k,1],[25,50,75]).round(2)))
print('by redness of the material')
for a,b in ((0,.38),(.38,.46),(.46,.55),(.55,.62),(.62,.75)):
    k=(A[:,2]>=a)&(A[:,2]<b)
    if k.sum(): print('  G/R %.2f-%.2f n %3d  %s'%(a,b,k.sum(),np.percentile(A[k,1],[25,50,75]).round(2)))
print('by material'); M=collections.defaultdict(list); [M[r[5]+' '+r[6]].append(r[1]) for r in rows]
for n,v in sorted(M.items(),key=lambda t:-len(t[1])): print('  %-28s n %3d median %.2f'%(n,len(v),np.median(v)))
