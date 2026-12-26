import sys; sys.path.insert(0,'src'); import see,cv2,numpy as np,glob,time
R=[]
for f in sorted(glob.glob('pics/p??.png')):
    a=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB); a=cv2.resize(a,(512,512),interpolation=cv2.INTER_CUBIC); t=time.time(); q=see.points(a); t1=time.time(); m,k=see.masks(a); t2=time.time()
    b=a.copy()
    for x,y,z in q[0]: cv2.circle(b,(int(x),int(y)),1,(0,255,0),-1)
    c=(m@np.array([[0,0,0],[255,0,255],[255,160,0],[255,220,180],[0,90,255],[0,255,0]],float)).clip(0,255).astype(np.uint8)
    R.append(np.hstack([b,c,cv2.cvtColor((k*255).clip(0,255).astype(np.uint8),cv2.COLOR_GRAY2RGB)])); print(f,round(t1-t,3),round(t2-t1,3),{k:round(v,2) for k,v in q[1].items() if v>.3})
R=[cv2.resize(r,(768,256),interpolation=cv2.INTER_AREA) for r in R]; 
while len(R)%3: R.append(R[0]*0)
n=len(R)//3; cv2.imwrite('see.jpg',cv2.cvtColor(np.hstack([np.vstack(R[i*n:i*n+n]) for i in range(3)]),cv2.COLOR_RGB2BGR))
