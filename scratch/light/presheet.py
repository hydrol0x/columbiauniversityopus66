import cv2,numpy as np,glob,sys
S='/tmp/claude-0/s/948675706019/scratchpad/ld/'; A,B,out,ns=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4].split(','); R=[]
def rd(d,n): f=[q for q in glob.glob(S+d+'/'+n+'.*') if q.endswith(('.png','.jpg','.ppm'))][0]; return cv2.resize(cv2.imread(f),(800,450),interpolation=cv2.INTER_AREA)
for n in ns: a,b=rd(A,n),rd(B,n); cv2.putText(a,n,(8,24),0,.7,(0,255,255),2); R.append(np.hstack([a,b])); print(n,a.mean((0,1))[::-1].round(),b.mean((0,1))[::-1].round())
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/light/'+out,np.vstack(R),[1,92])
