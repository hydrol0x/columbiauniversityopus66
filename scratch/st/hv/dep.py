import sys,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/st/'; sys.path[:0]=[D,D+'hv']; import stublib; from mdl import load; import alma_bust as b
P,I,v=load(D+'hv/old.mdl')[0]; P=P+np.array([0,1.40*.664,.385-1.659])
def dm(P,h=.01):
    x=np.arange(-.80,.80,h); z=np.arange(1.5,2.5,h); M=np.full((len(x),len(z)),9.); T=P[I]
    for k in range(0,1):
        rs=np.random.RandomState(0); w=rs.dirichlet((1,1,1),40)
        for q in w:
            p=np.einsum('i,nij->nj',q,T); a=((p[:,0]+.80)/h).astype(int); c=((p[:,2]-1.5)/h).astype(int); m=(a>=0)&(a<len(x))&(c>=0)&(c<len(z))&(p[:,1]>1.0); np.minimum.at(M,(a[m],c[m]),p[m,1])
    return x,z,M
for n,Q in (('old',P),('aside',b.aside(P))):
    x,z,M=dm(Q); print(n); print('z\\x ',*['%5.2f'%t for t in np.arange(-.70,.71,.07)])
    for t in np.arange(2.42,1.69,-.06):
        print('%.2f'%t,*['%5.2f'%(M[int(round((a+.80)/.01))-1:int(round((a+.80)/.01))+2,int(round((t-1.5)/.01))-1:int(round((t-1.5)/.01))+2].min()) for a in np.arange(-.70,.71,.07)])
