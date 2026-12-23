import cv2,numpy as np,sys
D='/tmp/claude-0/s/948675706019/scratchpad/barnard/'
out=sys.argv[1]; R=[]
for a in sys.argv[2:]:
    n,s=a.split(':'); v=cv2.resize(cv2.imread(D+f'sr{s}.png'),(960,540),interpolation=cv2.INTER_AREA); r=cv2.imread(D+f'r/{n}.jpg'); R.append(np.hstack([v,cv2.resize(r,(960,540))]))
cv2.imwrite(out,np.vstack(R))
