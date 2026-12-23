import cv2,sys,numpy as np
# st.py OUT W img... : stacks film|ours strips
o=sys.argv[1]; W=int(sys.argv[2]); L=[]
for f in sys.argv[3:]:
    i=cv2.imread(f); i=cv2.resize(i,(W,i.shape[0]*W//i.shape[1]),interpolation=cv2.INTER_AREA); cv2.putText(i,f.split('/')[-1][:-4],(8,24),0,.7,(0,255,255),2); L.append(i)
cv2.imwrite(o,np.vstack(L),[1,90])
