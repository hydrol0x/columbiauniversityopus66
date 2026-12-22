import cv2,numpy as np,math
exec(open('recam.py').read().split('sl=0')[0])
S='/tmp/claude-0/s/948675706019/scratchpad'; K1,K2=-.08,.01
L={}
for l in open('allL.txt'):
    q=l.split()
    if q[0].startswith('f'): v=[float(x) for x in q[2:]]; L[q[0][1:]]=[v[0],v[1],v[2],v[3],v[4],v[6]]
rows=[]
for s,x,ya,yb in (('1914',-99.05,-156,-150),('1934',-99.05,-156,-151),('1938',-99.05,-156,-153),('2014',-99.10,-181,-175.5),('2016',-99.1,-181,-175.5),('1888',-99.05,-155,-146)):
    c=L[s]; im=cv2.imread(f'{S}/all/f_%04d.jpg'%(int(s)//2+1)).astype(np.float32)
    zs=np.arange(44.9,47.6,.01); ys=np.linspace(ya,yb,400); G=np.array([[(x+.18,y,z) for y in ys] for z in zs]).reshape(-1,3)
    U,d=pj(c,G); p=(U-[320,180])/F; r2=(p**2).sum(1,keepdims=True); q=p*(1+K1*r2+K2*r2*r2)*F+[319.5,179.5]
    m=((q[:,0]>2)&(q[:,0]<637)&(q[:,1]>2)&(q[:,1]<357)).reshape(len(zs),-1).all(0)
    R=cv2.remap(im,q[:,0].reshape(len(zs),-1).astype(np.float32),q[:,1].reshape(len(zs),-1).astype(np.float32),cv2.INTER_CUBIC)
    R=R[:,m]; print(s,'cols',m.sum()); 
    if m.sum()<30: continue
    R=cv2.resize(R.astype(np.uint8),(260,len(zs)*4),interpolation=cv2.INTER_AREA)[::-1].copy()
    for z in np.arange(45,47.5,.1): Y=int((zs[-1]-z)/.01*4); cv2.line(R,(0,Y),(8 if round(z*10)%5 else 25,Y),(0,255,255),1); cv2.putText(R,'%.1f'%z,(28,Y+4),0,.35,(0,255,255),1) if round(z*10)%5==0 else 0
    cv2.putText(R,s,(120,20),0,.7,(0,0,255),2); rows.append(R)
    k=np.median(pj(c,np.array([[x+.18,(ya+yb)/2,46.]]))[1]); el=(46-c[2])/abs(x+.18-c[0]); print('  tan elev (dz per unit out)',round(el,3))
cv2.imwrite('u/corn2.jpg',np.hstack(rows))
