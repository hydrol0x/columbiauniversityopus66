from prof import *
import collections
def hx(n,s): q=P[s&(x>-104)&(x<-68)]; c,e=np.histogram(q[:,0],np.arange(-104,-67.5,.5)); print(n,' '.join(f'{e[i]:.1f}:{c[i]}' for i in range(len(c)) if c[i]))
hx('platform x',(z>46.68)&(z<46.98)&(y>-70.8)&(y<-69.2)); hx('N ledge x',(z>59.5)&(z<59.95)&(y>-70.6)&(y<-69.0)); hx('S ledge x',(z>59.5)&(z<59.95)&(y>-90.5)&(y<-89.4))
r=P[(x>-118)&(x<-55)&(y>-88.5)&(y<-71.5)&(z>67.7)]; zz=67.75+.49*np.minimum(np.minimum(r[:,1]+88.5,-71.5-r[:,1]),np.minimum(r[:,0]+118,-55.35-r[:,0])); d=r[:,2]-zz; print('median resid',np.median(d)); hi=r[d>.35]
g=set((int(p[0]//1),int(p[1]//1)) for p in hi); S=set(g)
while S:
    a=S.pop(); st=[a]; cl={a}
    while st:
        i,j=st.pop()
        for di in(-1,0,1):
            for dj in (-1,0,1):
                n=(i+di,j+dj)
                if n in S: S.remove(n); st.append(n); cl.add(n)
    q=np.array([p for p in hi if (int(p[0]//1),int(p[1]//1)) in cl])
    if len(q)>5: print(len(q),'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),q[:,2].min(),np.percentile(q[:,2],97)))
