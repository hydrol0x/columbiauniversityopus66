# fit.py : windows with a drawn shade in the film; film = a * mirror + b * cloth, least squares per channel.  p3m = renders without cloth light, p3_a = with
import cv2,numpy as np,sys
W=dict(pup1=900,ken1=1300,fur1=1300,avE=1000,fay=1100,mu3=1400,hav1=1200,uri1=1400); Y0=dict(pup1=0,ken1=640,fur1=896,avE=1240,fay=0,mu3=465,hav1=922,uri1=1402)
L=[('pup1',212,112,152,95),('pup1',365,137,322,122),('pup1',505,155,475,145),('pup1',362,275,318,262),('pup1',205,395,145,388),('pup1',358,412,315,400),('pup1',500,425,470,412),('pup1',357,518,312,510),
('ken1',175,795,172,790),('ken1',370,820,378,825),('ken1',498,835,510,840),('fur1',108,970,105,970),('fur1',325,985,333,980),('fur1',458,985,473,985),('avE',140,1420,145,1425),('avE',320,1480,315,1490),('avE',535,1480,550,1480),('avE',530,1640,550,1640),('fay',165,300,170,300),
('hav1',300,1325,240,1290),('hav1',385,1335,330,1300),('uri1',225,1485,240,1485),('uri1',300,1480,300,1485)]
lin=lambda v:np.where(v<10.3,v/255/12.92,((v/255+.055)/1.055)**2.4); ln=lambda b:lin(np.median(b.reshape(-1,3).astype(float),0))[::-1]
A,B=sys.argv[1:3]; F=[];M=[];D=[]
for k,x,y,u,v in L:
    q=W[k]/640; a=cv2.imread(f'{B}/{k}.jpg'); m=cv2.imread(f'{A}/{k}.jpg'); w=W[k]; g=lambda im,x,y:ln(im[int((y-Y0[k]-6)*q):int((y-Y0[k]+6)*q),int((x-6)*q):int((x+6)*q)])
    f=g(a[:,:w],x,y); d=g(a[:,w:2*w],u,v); mm=g(m[:,w:2*w],u,v); F.append(f);M.append(mm);D.append(d-mm); print('%-5s film %s  now %s  mirror %s'%(k,(f*100).round(0),(d*100).round(0),(mm*100).round(0)))
F,M,D=map(np.array,(F,M,D)); 
for c in range(3): s=np.linalg.lstsq(np.c_[M[:,c],D[:,c]],F[:,c],rcond=None)[0]; r=F[:,c]-np.c_[M[:,c],D[:,c]]@s; print('RGB'[c],'mirror x %.2f  cloth x %.2f   rms %.3f of %.3f'%(s[0],s[1],r.std(),F[:,c].mean()))
