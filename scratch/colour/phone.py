# phone.py DIR: wanted G/R and B/G of each material by the other films and by the tour, with and without the phone shift taken out, sorted by redness
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
d=sys.argv[1]; BN=names(); P=json.load(open(S+'colour/cams.json')); T={}
for f in ('tour0','tour1','drone1','drone2','feb21','kid'):
    t=f[:4]=='tour'; X=load(d,(f[:4] if t else f)+'_*')
    if t: p=dict(F.CAM,phone=int(f[4]))
    else: X['lum'][:]=0; p=dict(P[f],ed=0,ee=0,dr=1,db=1,er=1,eb=1,vig=.0)
    O=obs(X,p,mn=10 if f!='drone1' else 8,zmax=80 if f[:5] in('tour0','tour1','feb21','kid') else 260)
    # light from pale stones and greys only, so that reds do not steer it
    grey=lambda a:(a[:,1]/a[:,0]>.78)&(a[:,1]/a[:,0]<1.06); k=grey(O[:,8:11]); cell=O[:,0]*10+O[:,3]; E={}
    for c in np.unique(cell):
        g=k&(cell==c)
        if g.sum()>=2: E[c]=np.array([wmed(O[g,5+j],np.minimum(O[g,4],300)**.5) for j in range(3)])
    ok=np.array([c in E for c in cell]); O=O[ok]; L=O[:,5:8]-np.array([E[c] for c in cell[ok]]); mk=O[:,1]*1e8+O[:,2]
    for m in np.unique(mk):
        g=mk==m
        if len(np.unique(O[g,0]))<3: continue
        w=np.minimum(O[g,4],400)**.5; q=np.array([wmed(L[g,j],w) for j in range(3)]); a=np.average(O[g,8:11],axis=0,weights=w); T.setdefault(m,{})[f]=(a*np.exp(q),len(np.unique(O[g,0])))
R=[]
for m,v in T.items():
    o=[f for f in v if f[:4]!='tour']
    if 'tour1' not in v or len(o)<1: continue
    W=np.array([v[f][1] for f in o],float)**.5; oth=np.exp(np.average([np.log(v[f][0]) for f in o],axis=0,weights=W)); R.append((oth[1]/oth[0],oth[2]/oth[1],v['tour0'][0],v['tour1'][0],m,'+'.join('%s%d'%(f[0]+f[-1],v[f][1]) for f in o),v['tour1'][1]))
R.sort(key=lambda r:r[0]); print('%-13s %-20s %-18s G/R: others  tour raw  tour shifted | B/G: others  raw  shifted'%('material','building','films'))
for r in R:
    if r[6]>=3: print('%-13s %-20s %-18s %3d   %.2f     %.2f     %.2f       |  %.2f   %.2f   %.2f'%(N[int(r[4]//1e8)],BN.get(int(r[4]%1e8),'-')[:20],r[5],r[6],r[0],r[2][1]/r[2][0],r[3][1]/r[3][0],r[1],r[2][2]/r[2][1],r[3][2]/r[3][1]))
A=np.array([(r[0],r[2][1]/r[2][0],r[3][1]/r[3][0],min(r[6],12)) for r in R if r[6]>=3])
for lo,hi in ((0,.42),(.42,.52),(.52,.62),(.62,.75),(.75,.9),(.9,1.2)):
    k=(A[:,0]>lo)&(A[:,0]<=hi)
    if k.sum(): print('others %.2f-%.2f  n %2d  tour raw/others %.2f   shifted/others %.2f'%(lo,hi,k.sum(),np.exp(np.average(np.log(A[k,1]/A[k,0]),weights=A[k,3])),np.exp(np.average(np.log(A[k,2]/A[k,0]),weights=A[k,3]))))
