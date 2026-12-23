import numpy as np
A=np.load('pts.npy');A=A[A[:,3]!=7]
def sel(x0,x1,y0,y1,z0,z1): return A[(A[:,0]>x0)&(A[:,0]<x1)&(A[:,1]>y0)&(A[:,1]<y1)&(A[:,2]>z0)&(A[:,2]<z1)]
def hist(n,B,ax,st=.1):
    v=B[:,ax]; h,e=np.histogram(v,np.arange(np.floor(v.min()*10)/10,v.max()+st,st)); print(n,len(v)); print('  ',' '.join(f'{a:.1f}:{c}' for a,c in zip(e,h) if c>max(3,h.max()*.08)))
if __name__=='__main__':
    hist('tower W wall x',sel(264,269,0,30,66,99),0)
    hist('tower W wall x, N/S',sel(264,269,-22,-10,66,99),0)
    hist('tower E wall x',sel(279,283,0,30,50,99),0)
    hist('tower N wall y',sel(267,280,44,50,66,99),1)
    hist('tower S wall y W part',sel(267,271,-26,-21,60,99),1)
    hist('tower S wall y E part',sel(273,280,-24,-17,60,99),1)
    hist('W roof edge x',sel(264,269,0,30,102,104.6),0)
    hist('E roof edge x',sel(278,283,0,30,102,104.6),0)
    hist('N roof edge',sel(268,279,44,50,102,105),1); hist('S roof W',sel(267,271,-26,-20,102,105),1); hist('S roof E',sel(273,280,-24,-17,102,105),1)
    hist('step x at S',sel(270,275,-23,-21,100,105),0)
    hist('low W wall x',sel(230,236,0,40,50,61),0); hist('low E wall x',sel(245,250,28,36,50,63),0); hist('low N wall y',sel(234,246,42,48,50,63),1); hist('low S y',sel(234,246,-25,-20,56,63),1)
