import cv2,numpy as np,sys
D='/tmp/claude-0/s/948675706019/scratchpad/texglass/'+sys.argv[2]+'/'; r=[]
for s in sys.argv[3:]:
    i=cv2.imread(D+f'{int(s):04d}.png'); cv2.putText(i,s,(8,26),0,.9,(0,255,255),2); r.append(i)
r+=[r[0]*0]*(len(r)%2); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[k:k+2]) for k in range(0,len(r),2)])[::1],[1,92])
