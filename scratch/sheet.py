# sheet.py OUT.jpg COLS W FILE.. : contact sheet with file numbers
import sys,cv2,numpy as np
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[]
for f in sys.argv[4:]:
    i=cv2.imread(f,cv2.IMREAD_REDUCED_COLOR_4); i=cv2.resize(i,(w,w*9//16),interpolation=cv2.INTER_AREA); cv2.putText(i,f.split('_')[-1][:4],(4,18),0,.6,(0,0,0),3); cv2.putText(i,f.split('_')[-1][:4],(4,18),0,.6,(0,255,255),1); L.append(i)
while len(L)%c: L.append(np.zeros_like(L[0]))
cv2.imwrite(o,np.vstack([np.hstack(L[k:k+c]) for k in range(0,len(L),c)]),[1,82])
