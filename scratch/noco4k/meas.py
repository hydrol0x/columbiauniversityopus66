import cv2,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/noco4k/'
c=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/userphotos/noco_corner_from_above.jpg'); d=cv2.imread(D+'ph_corner_overcast.jpg')
def s(i,b): x,y,w,h=b; return i[y:y+h,x:x+w].reshape(-1,3).mean(0)[::-1]
B=dict(frame=(458,240,8,20),ledge=(380,379,60,8),hood=(280,220,60,20),low=(280,269,60,14),Zfin=(365,320,20,20),brace=(0,0,0,0),stone=(385,1070,60,30),Sz=(478,245,14,40))
f1=s(c,B['frame']); f2=s(d,B['frame'])
for k,b in B.items():
    if b[2]: p,o=s(c,b),s(d,b); print(k,'photo',p.round(),(p/f1).round(2),'ours',o.round(),(o/f2).round(2))
print('Chandler stone photo',s(c,(585,850,10,40)).round())
for x in (610,615,620): print(x,s(d,(x,850,6,40)).round())
c=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/userphotos/noco_plaza_autumn.jpg'); d=cv2.imread(D+'ph_plaza_overcast.jpg')
B=dict(bridgeband=(450,206,20,5),bridgeblank=(430,220,18,40),shade6=(588,95,20,20),shade4=(690,200,20,20),open5=(630,140,12,12),open8=(600,5,12,10))
for k,b in B.items(): print(k,s(c,b).round(),s(d,b).round())
