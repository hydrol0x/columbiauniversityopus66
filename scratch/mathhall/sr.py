import cv2,numpy as np,sys,glob
cv2.setNumThreads(2)
out,ref,s=sys.argv[1],sys.argv[2],int(sys.argv[3]); files=sorted(glob.glob(sys.argv[4])); x0,y0,x1,y1=map(int,sys.argv[5:9])
R=cv2.imread(ref); g=cv2.cvtColor(R,6); acc=None; n=0
orb=cv2.SIFT_create(3000,contrastThreshold=.01); mask=np.zeros(g.shape,np.uint8); mask[y0:y1,x0:x1]=255; k0,d0=orb.detectAndCompute(g,mask)
S=np.array([[s,0,-s*x0],[0,s,-s*y0],[0,0,1.]]); W,H=(x1-x0)*s,(y1-y0)*s
for f in files:
    I=cv2.imread(f); gi=cv2.cvtColor(I,6); k,d=orb.detectAndCompute(gi,None); m=cv2.BFMatcher().knnMatch(d,d0,k=2); m=[a for a,b in m if a.distance<.75*b.distance]
    if len(m)<25: print(f,'few',len(m)); continue
    p=np.float32([k[a.queryIdx].pt for a in m]); q=np.float32([k0[a.trainIdx].pt for a in m]); M,inl=cv2.findHomography(p,q,cv2.RANSAC,1.0)
    if M is None or inl.sum()<20: print(f,'bad'); continue
    # sharpness weight
    w=cv2.Laplacian(gi,cv2.CV_64F).var(); J=cv2.warpPerspective(I,S@M,(W,H),flags=cv2.INTER_CUBIC).astype(np.float32); acc=J*w if acc is None else acc+J*w; n+=w; 
A=acc/n; b=cv2.GaussianBlur(A,(0,0),s*.9); A=A+(A-b)*1.6; b=cv2.GaussianBlur(A,(0,0),s*.45); A=A+(A-b)*1.0; A=np.clip(A,0,255)
A=255*(A/255)**.75; cv2.imwrite(out,A,[1,92]); print(out,A.shape)
