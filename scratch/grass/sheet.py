import cv2,numpy as np,sys
d,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); n=sys.argv[5:]
I=[]
for x in n:
    i=cv2.imread(f'{d}/{x}.jpg'); i=cv2.resize(i,(w,w*i.shape[0]//i.shape[1]),interpolation=cv2.INTER_AREA); cv2.putText(i,x,(8,22),0,.6,(0,0,255),2); I.append(i)
while len(I)%cols: I.append(I[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)]))
