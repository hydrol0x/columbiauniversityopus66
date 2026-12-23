import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
X=load(S+'colour/g/t1'); p=dict(F.CAM); print(len(X['z']),len(np.unique(X['s'])))
O=obs(X,p); np.save(S+'colour/t1.obs.npy',O); print(O.shape); L=O[:,5:8]
# by hour
for a,b in ((0,300),(300,700),(700,1020),(1020,1200),(1200,1420),(1420,1700),(1700,2100)):
    k=(O[:,0]>=a)&(O[:,0]<b); print(a,b,'median log ratio film/ours RGB',np.exp([wmed(L[k,j],O[k,4]**.5) for j in range(3)]).round(3))
    for fc,nm in (([8],'up'),([9],'down'),(range(8),'walls')):
        q=k&np.isin(O[:,3],list(fc)); print('     ',nm,q.sum(),np.exp([wmed(L[q,j],O[q,4]**.5) for j in range(3)]).round(3) if q.sum()>3 else '')
def show(ms,C,O,mi,R,key,mn=3):
    rows=[]
    for k,m in enumerate(ms):
        g=mi==k; n=O[g,4].sum(); fr=len(np.unique(O[g,0]))
        if fr<mn: continue
        a=np.median(O[g,8:11],0); t=a*np.exp(C[k]); d=lch(t)-lch(a); d[2]=(d[2]+180)%360-180; sp=np.median(np.abs(R[g]),0); rows.append((n**.5*np.linalg.norm(oklab(t)-oklab(a)),N[int(m//1e8)],int(m%1e8),n,fr,a,t,np.exp(C[k]),d,sp))
    rows.sort(key=lambda r:-r[0]); return rows
B=bins()
if __name__=='__main__':
    day=O[O[:,0]<1020]; 
    for nm,Q in (('day',day),('evening',O[O[:,0]>=1020]),('all',O)):
        for cn,cell in (('per frame',Q[:,[0]]),('per frame and facing',Q[:,[0,3]])):
            ms,C,cs,E,R,mi,ci=solve(Q,cell); print(nm,cn,'residual',np.abs(R).mean().round(3)); 
            if cn=='per frame and facing' and nm=='all' or nm!='all' and cn=='per frame':
                for r in show(ms,C,Q,mi,R,None)[:70]: print('%-12s %-26s n%6d f%3d  ours %.3f %.3f %.3f  x %.2f %.2f %.2f  dL %+.3f dC %+.3f dh %+4.0f  sp %.2f'%(r[1],B.get(r[2],'')[-26:] if r[2] else '-',r[3],r[4],*r[5],*r[7],*r[8],r[9].mean()))
