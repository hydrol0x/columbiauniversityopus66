import sys; sys.path.insert(0,sys.path[0]); from view import *
L=mk(); L.ev=.45; W,H=1280,720; R=[]
c=list(P['1862']); g=c[2]-1.5; R.append(L.shot([c[0],c[1],g+1.5,95,-42,55,0],[],W,H,n=8,tri=TT))
c=list(P['378']); R.append(L.shot([c[0],c[1]+0,c[2],c[3],c[4]-12,50,0],[],W,H,n=8,tri=TT))
c=list(P['980']); R.append(L.shot([c[0],c[1],c[2],c[3],-20,55,0],[],W,H,n=8,tri=TT)); c=list(P['1136']); R.append(L.shot([c[0],c[1],c[2],c[3],-20,55,0],[],W,H,n=8,tri=TT))
cv2.imwrite(X+'close.jpg',np.vstack([np.hstack(R[:2]),np.hstack(R[2:])]),[1,92])
