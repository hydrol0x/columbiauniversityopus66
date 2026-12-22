import sys,cv2,numpy as np; sys.path.insert(0,'.'); import orth as O
BX=lambda k:(lambda a:-a if k<0 else a)(3.798*abs(k) if abs(k)<2 else 7.506+3.616*(abs(k)-2)); XC=-.37
fr=sys.argv[2:]; rows=[]
for k in range(7,-8,-1):
    if abs(k)<2: continue
    x=XC+BX(k); r=[]
    for f in fr:
        i=cv2.resize(O.ortho(f,-211.45,x-1.15,x+1.15,50.15,50.98,190),(436,158)); g=cv2.cvtColor(i,6); g=cv2.createCLAHE(3,(3,2)).apply(g); g=cv2.addWeighted(g,1.8,cv2.GaussianBlur(g,(0,0),4),-.8,0); r.append(g)
    a=np.hstack(r); cv2.putText(a,str(k),(4,16),0,.5,255,1); rows.append(a)
cv2.imwrite(sys.argv[1],np.vstack(rows))
print(np.vstack(rows).shape)
