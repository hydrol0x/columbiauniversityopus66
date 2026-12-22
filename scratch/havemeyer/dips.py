import numpy as np, sys
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from scipy.signal import find_peaks
F={'A':np.array(Image.open('4a11092u.tif'),float),'B':np.array(Image.open('4a23556u.tif'),float)}
def dips(k,u0,u1,v0,v1,prom=18):
    p=F[k][v0:v1,u0:u1].mean(1); q=np.convolve(p,np.ones(3)/3,'same'); pk,_=find_peaks(-q,prominence=prom,distance=8); return [int(x+v0) for x in pk]
if __name__=='__main__':
    for k,n,a in (('A','SE',(3040,3050,1450,2760)),('A','NE',(4070,4080,1720,2740)),('A','SW',(930,937,2050,2770)),('A','Wp',(1294,1302,1950,2770)),('A','Wr',(1392,1400,1950,2770)),('A','Ep',(2160,2168,1720,2750)),
                  ('B','SE',(2076,2084,1300,3170)),('B','NE',(4176,4184,1680,3170)),('B','SW',(471,476,2240,3160)),('B','Wp',(720,730,2110,3160)),('B','Wr',(868,876,2110,3160)),('B','Ep',(1349,1356,1880,3160))):
        d=dips(k,*a); print(k,n,len(d),d); print('   diff',list(np.diff(d)))
