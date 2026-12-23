import cv2,numpy as np,sys
T='/tmp/claude-0/s/948675706019/scratchpad/trunks/'; D=sys.argv[1]
r=lambda i,w=900,h=506:cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA)
f=lambda s:cv2.resize(cv2.imread(T+f'sv/raw_{s}.jpg'),(1920,1080),interpolation=cv2.INTER_AREA); o=lambda n:cv2.imread(T+f'{D}/{n}.jpg')
R=[]
for s,(x,y,w) in ((526,(0,0,1920)),(526,(0,330,1060)),(1052,(0,0,1200)),(1290,(200,0,1300))):
    h=w*9//16; c=lambda i:r(i[y:y+h,x:x+w]); R.append(np.hstack([c(f(s)),c(o(f'tour_{s}'))]))
R.append(np.hstack([r(o('at_57_m65_1.65_30_4_60')),r(o('at_60_m60_1.65_30_4_60'))]))
cv2.imwrite(T+'sv/s.jpg',np.vstack(R),[1,88])
