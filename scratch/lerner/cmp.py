# cmp.py OUT sec... : undistorted frame | render, stacked
import sys,cv2,numpy as np,und,os
rows=[]
for s in sys.argv[2:]:
    a=cv2.resize(und.und(int(s)),(960,540),interpolation=cv2.INTER_AREA); f=[p for p in (f'r/s{s}.png',f'r/s{s}.jpg') if os.path.exists(p)][0]; b=cv2.resize(cv2.imread(f),(960,540)); cv2.putText(a,s,(8,24),0,.8,(0,0,255),2); rows.append(np.hstack([a,b]))
cv2.imwrite(sys.argv[1],np.vstack(rows),[1,90])
