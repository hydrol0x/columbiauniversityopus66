import numpy as np,sys,cv2,cma4
from cma5 import cost
q=np.load('curlq5.npy'); n=cma4.n; c=cma4.K0+q[:3*n].reshape(n,3); vv=cma4.V0+q[3*n:].reshape(n,3); vv/=np.linalg.norm(vv,axis=1)[:,None]
if len(sys.argv)<2: print(np.round(c,2).tolist()); print(np.round(vv,2).tolist())
E=np.array([-2.98,51.35,49.0]); T=np.array([-1.80,52.25,47.98]); d=(T-E); L=np.linalg.norm(d); d/=L; V=np.array([-.05,-.62,-.76])
c[14]=E; c[13]=E+d*L/2; c[12]=T; c[11]=[-1.45,53.1,47.28]; c[10]=[-1.65,54.3,47.25]; c[9]=[-1.45,55.05,48.25]
vv[14]=vv[13]=vv[12]=V; vv[11]=[0,-.1,-1]; vv[10]=[0,.45,-.9]; vv[9]=[0,1,.05]
c[2]=[1.93,53.4,47.2]; c[3]=[1.15,53.37,47.2]; c[4]=[.52,53.2,47.62]; vv[2]=[0,0,1]; vv[3]=[.3,0,.95]; vv[4]=[.8,0,.6]; vv[5]=[1,0,.1]; vv[6]=[1,.05,0]; vv[7]=[1,.15,0]
Q=np.r_[(c-cma4.K0).ravel(),(vv-cma4.V0).ravel()]; np.save('curlh.npy',Q); print(cost(Q,True))
from prev4 import prev
prev(Q,'pvh.jpg'); cv2.imwrite('pvhs.jpg',cv2.imread('pvh.jpg')[:570]); print(len(c)); print('{'+', '.join('{{%.2ff, %.2ff, %.2ff}, {%.2ff, %.2ff, %.2ff}}'%(*a,*b) for a,b in zip(c,vv/np.linalg.norm(vv,axis=1)[:,None]))+'}',file=open('tab.txt','w'))
