import sys,cv2,numpy as np
# cmpf.py out dir k k ...: film left, ours right
out,d=sys.argv[1:3]; R=[]
for k in sys.argv[3:]:
    s=int(k); f=cv2.imread(f'../all/f_{s//2+1:04d}.jpg'); o=cv2.imread(f'{d}/s{k}.jpg'); h,w=o.shape[:2]; f=cv2.resize(f,(w,h),interpolation=cv2.INTER_CUBIC); cv2.putText(f,k,(8,24),0,.8,(255,255,255),2); R.append(np.hstack([f,o]))
cv2.imwrite(out,np.vstack(R),[1,88])
