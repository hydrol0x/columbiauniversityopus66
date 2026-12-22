import cv2,glob,numpy as np,pickle,os,sys
cv2.setNumThreads(1)
d=sys.argv[1]; f=sorted(glob.glob(d+'/*.png')); F={}
for p in f:
    n=int(os.path.basename(p)[1:7]); g=cv2.imread(p,0); g=cv2.createCLAHE(2.,(8,5)).apply(g); g=cv2.resize(g,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC); m=np.full(g.shape,255,np.uint8); m[:45,870:]=0
    k,de=cv2.SIFT_create(2500,contrastThreshold=.02).detectAndCompute(g,m); pt=np.array([q.pt for q in k],np.float32)/1.5; F[n]=(pt,(de/ (np.linalg.norm(de,axis=1,keepdims=True)+1e-9)).astype(np.float32))
pickle.dump(F,open(d+'.feat','wb')); print(len(F),np.mean([len(v[0]) for v in F.values()]))
