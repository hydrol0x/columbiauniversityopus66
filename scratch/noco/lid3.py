import numpy as np
p=np.load('pts.npy'); x,y,z=p[:,0],p[:,1],p[:,2]
def fold(m,v,t,a,b,s,z0=62.0,P=5.70,n=19):
    q=((z[m]-z0)%P); print(t,m.sum()); 
    for k in range(n):
        lo,hi=k*P/n,(k+1)*P/n; w=(q>=lo)&(q<hi); c,_=np.histogram(v[m][w],np.arange(a,b+s,s)); print('  +%.2f %5d '%(lo,w.sum()),' '.join('%4d'%i for i in c))
    print('        cols from',a,'step',s)
fold((x<-112)&(y>142)&(y<198)&(z>57)&(z<104),x,'W by x',-118.6,-113,.25)
fold((y>193)&(x>-117)&(x<-98.5)&(z>57)&(z<104),y,'N by y',194,200.4,.25)
fold((x>-103)&(y>174)&(y<198)&(z>76.5)&(z<104),x,'E north part by x',-102.4,-96.8,.25)
fold((x>-103)&(y>141)&(y<171)&(z>60)&(z<98),x,'E glass by x',-102.4,-95.8,.25)
