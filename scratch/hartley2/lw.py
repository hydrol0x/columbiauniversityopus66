import numpy as np
A=np.load('pts.npy'); 
def wall(nm,ax,sel,rng,step=.1):
    v=A[sel][:,ax]; h,e=np.histogram(v,np.arange(rng[0],rng[1]+step/2,step)); k=np.sort(np.argsort(-h)[:7]); print(nm,int(sel.sum()),' '.join('%.1f:%d'%(e[i],h[i]) for i in k))
z=A[:,2];x=A[:,0];y=A[:,1]
for b,d in (('H',0),('W',-50.42)):
    for nm,yy in (('wing N outer',-144.73),('wing N inner',-156.96),('wing S inner',-174.40),('wing S outer',-187.23)):
        s=(x>99.5)&(x<104)&(abs(y-(yy+d))<1.2)&(z>50)&(z<66); wall(b+' '+nm+' expect %.2f'%(yy+d),1,s,(yy+d-1.2,yy+d+1.2))
        s=(x>107)&(x<116)&(abs(y-(yy+d))<1.2)&(z>50)&(z<66); 
        if 'outer' in nm: wall('   east half',1,s,(yy+d-1.2,yy+d+1.2))
    s=(y>-186+d)&(y<-146+d)&(abs(x-117.5)<1.5)&(z>50)&(z<66); wall(b+' east',0,s,(116,119))
    s=(y>-173+d)&(y<-158+d)&(x>103)&(x<107)&(z>50)&(z<66); wall(b+' main',0,s,(103,107))
    print(b,'main eave profile'); 
    for xx in np.arange(103.4,107.4,.2):
        s=(y>-172+d)&(y<-159+d)&(x>=xx)&(x<xx+.2)&(z>64); q=z[s]; print('  %.1f n%d'%(xx,len(q)),np.round(np.percentile(q,[10,50,90]),2) if len(q)>3 else q)
