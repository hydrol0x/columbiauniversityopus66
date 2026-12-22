import cv2,numpy as np,glob,math
S='/tmp/claude-0/s/948675706019/scratchpad/sundial/'; P=cv2.imread(S+'raw/plq.jpg'); T={0:(0,0),2:(2,0),-6:(3,1),-8:(0,2),-4:(1,2),-2:(2,2),-12:(2,1),6:(1,1)}; R=[]
for k in (0,-2,-4,-6,-8,-12,6,2):
    a=math.radians(90+15*k); f=S+'t/free_'+'%.3f_%.3f_.50_%.1f_-3_13.5_0.jpg'%(2.6*math.cos(a),2.6*math.sin(a),(90+15*k+180)%360); i=cv2.imread(f); h,w=i.shape[:2]; q=cv2.resize(i[h//2-1010:h//2+1010,w//2-1010:w//2+1010] if h>=2020 else i,(480,480),interpolation=cv2.INTER_AREA); x,y=T[k]; R.append(np.vstack([P[y*480:y*480+480,x*480:x*480+480],q]))
cv2.imwrite(S+'t/v2.jpg',np.vstack([np.hstack(R[:4]),np.hstack(R[4:])]))
