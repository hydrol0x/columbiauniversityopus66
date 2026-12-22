from ph3 import *
p=np.load('ph3.npy'); c=Cam(p)
P=lambda a:print(np.round(a,2))
# SE corner projection
for u in (2832,2829,2820): 
    s=least_squares(lambda q:[c.proj([(-68.1-q[0],-6.54+q[0],55)])[0,0]-u],[.5]); print('corner',u,s.x)
xc=-67.326
for a,b,v in ((2976,3064,1860),(2978,3069,2610),(2969,3079,2650)):
    # silhouettes of cylinder at (xc, .3-4.636)
    y0=.3-4.636
    for r in np.arange(.35,.7,.01):
        L=tang(c,p,1,r,(xc,y0)); Rr=tang(c,p,-1,r,(xc,y0))
        if Rr-L>b-a: print('col r',r,L,Rr,a,b); break
xf=-67.326+.45
vz=lambda u,v,x=xf:c.on(0,x,u,v)
print('floor / base'); P([vz(3021,2657),vz(3254,2660)])
print('col1 top of shaft..'); 
for n,u,v,x in (('echinus bottom',3021,1846,-66.8),('abacus bottom',3000,1822,-66.88),('arch bottom',3100,1814,-66.88),('arch top',2996,1741,-66.88),('taenia bottom/frieze bottom',2996,1734,-66.88),('guttae bottom',3040,1752,-66.86),('frieze top',2996,1652,-66.88),('corona bottom',2974,1637,-66.25),('corona top',2974,1605,-66.2),('sima bottom',2974,1600,-66.18)): print(n,np.round(c.on(0,x,u,v),2))
