import cv2,numpy as np,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; D=S+'lightl/'
for k in ('t290','t1052','t1430'):
    a,b=[cv2.imread(D+q+'/'+k+'.jpg').astype(int) for q in ('base','now')]; d=abs(a-b); print(k,'mean %.3f max %d'%(d.mean(),d.max()))
J=json.load(open(S+'ownphotos/list.json')); R=[]
for i,n in ((19,'q19'),(71,'q71'),(20,'p20'),(48,'p48')):
    p=cv2.resize(cv2.imread(S+'ownphotos/img/'+J[i][1]),(960,540),interpolation=cv2.INTER_AREA); o=cv2.imread(D+'fin/'+n+'.jpg'); cv2.putText(p,'photo %d'%i,(8,30),0,.9,(0,255,255),2); cv2.putText(o,'ours',(8,30),0,.9,(0,255,255),2); R.append(np.hstack([p,o]))
R.append(np.hstack([cv2.imread(D+'fin/n3_ovdusk.jpg'),cv2.imread(D+'fin/g5.jpg')])); R.append(np.hstack([cv2.imread(D+'fin/n4_steps.jpg'),cv2.imread(D+'fin/g3.jpg')])); cv2.imwrite(S+'skyphoto_private/final_night.jpg',cv2.resize(np.vstack(R),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA),[1,88])
