# joint.py DIR [CSV]: factor by which each material of each building must be multiplied, per film, light taken out per frame and facing
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *; from camfit import fitcam,group
d=sys.argv[1]; B=names(); FL=('tour','drone1','drone2','feb21','kid'); P=json.load(open(S+'colour/cams.json')); T={}; RES={}
def keyname(m): b=int(m%1e8); return N[int(m//1e8)],B.get(b,'?')[-26:].strip() if b else '-',b
for f in FL:
    X=load(d,f+'_*')
    if f!='tour': X['lum'][:]=0; X['s']=X['s']*0+X['s']%5000; p=dict(P[f],ed=0,ee=0,dr=1,db=1,er=1,eb=1,vig=.0)
    else: p=dict(F.CAM)
    O=obs(X,p,mn=10 if f!='drone1' else 8,zmax=80 if f in('tour','feb21','kid') else 260); ms,C,cs,E,R,mi,ci=solve(O,O[:,[0,3]],ridge=0); RES[f]=(O,ms,C,mi,R)
    for k,m in enumerate(ms):
        g=mi==k; fr=len(np.unique(O[g,0])); n=O[g,4].sum()
        if fr<2 or n<60: continue
        T.setdefault(m,{})[f]=(C[k],n,fr,np.median(np.abs(R[g]).mean(1)),np.average(O[g,8:11],axis=0,weights=O[g,4]),np.median(O[g,11:14],0),np.median(O[g,14:17],0))
for f in FL[1:]:       # same zero as the tour
    c=[m for m in T if f in T[m] and 'tour' in T[m] and .78<T[m][f][4][1]/T[m][f][4][0]<1.06]; D=np.array([T[m][f][0]-T[m]['tour'][0] for m in c]); w=np.array([min(T[m][f][1],T[m]['tour'][1])**.5 for m in c]); q=np.array([wmed(D[:,j],w) for j in range(3)]); print(f,'common',len(c),'shift',q.round(2),'left over, median |d|',np.median(np.abs(D-q),0).round(2))
    for m in T:
        if f in T[m]: T[m][f]=(T[m][f][0]-q,*T[m][f][1:])
ONLY={}; W=dict(tour=2.,drone1=.8,drone2=1.,feb21=1.,kid=.5); rows=[]
for m,v in T.items():
    c=np.array([v[f][0] for f in v]); w=np.array([W[f]*min(1,(v[f][2]/6))**.5*min(1,v[f][1]/300)**.5 for f in v]); t=np.array([wmed(c[:,j],w) for j in range(3)]) if len(v)>1 else c[0]; oth=[i for i,f in enumerate(v) if f!='tour']; lu=wmed(c@LUM,w); h=np.array([wmed((c-(c@LUM)[:,None])[oth,j],w[oth]) for j in range(3)]) if oth else (c-(c@LUM)[:,None])[0]; t=lu+h; ONLY[m]=not oth; a=np.average([v[f][4] for f in v],axis=0,weights=[v[f][1]*W[f] for f in v]); n=sum(v[f][1] for f in v); y=a*np.exp(t); dl=lch(y)-lch(a); dl[2]=(dl[2]+180)%360-180; e=np.linalg.norm(oklab(y)-oklab(a)); lum=[c[i]@LUM for i in range(len(c))]; same=sum(np.sign(x)==np.sign(t@LUM) and abs(x)>.03 for x in lum); rows.append((e*n**.4,m,a,y,np.exp(t),dl,n,len(v),same,{f:v[f] for f in v}))
rows.sort(key=lambda r:-r[0]); import pickle; pickle.dump(rows,open(S+'colour/rows.pkl','wb'))
if __name__=='__main__':
    K=int(sys.argv[2]) if len(sys.argv)>2 else 110
    print('%-12s %-26s %7s | ours albedo        x R    G    B  |  dL     dC    dh | per film: factor on brightness (R/B change) frames'%('material','building','blocks'))
    for r in rows[:K]:
        a,b,i=keyname(r[1]); print(('*' if ONLY[r[1]] else ' ')+'%-12s %-26s %7d | %.3f %.3f %.3f  %.2f %.2f %.2f | %+.3f %+.3f %+4.0f | '%(a,b,r[6],*r[2],*r[4],*r[5])+'  '.join('%s %.2f(%.2f)%d'%(f[0]+f[-1],np.exp(v[0]@LUM),np.exp(v[0][0]-v[0][2]),v[2]) for f,v in r[9].items()))
