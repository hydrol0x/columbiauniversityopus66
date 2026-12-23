import cv2,numpy as np,sys
from trip import *
R=load(sys.argv[1] if len(sys.argv)>1 else 'after1')
B={'852 block':(852,(100,255,175,300)),'852 mound':(852,(225,280,300,330)),'852 straw':(852,(345,250,405,290)),'852 rhodo':(852,(290,225,335,260)),'852 bigfall':(852,(460,225,530,270)),'848 block':(848,(500,305,630,340)),'848 box':(848,(370,275,460,310)),'848 yew':(848,(45,268,110,300))}
lin=lambda c:(c/255.)**2.2
def m(i,b): return np.array([lin(i[b[1]:b[3],b[0]:b[2],2-c].astype(float)).mean() for c in range(3)])
u={}
for s in ('852','848'):
    i=cv2.imread('fv%s.jpg'%s); u[s]=cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA)
for k,(s,b) in B.items():
    e=get(R[str(s)])[:,640:]; x,y=m(e,b),m(u[str(s)],b); print('%-12s engine %s preview %s ratio %s'%(k,np.round(x*1000,1),np.round(y*1000,1),np.round(x/y,2)))
cv2.imwrite('b.jpg',np.vstack([np.hstack([get(R[s])[:,640:],u[s]]) for s in ('852','848')]))
