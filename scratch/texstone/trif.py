# tri.py OUT.jpg W DIRS(comma) names...: film | dir1 | dir2 rows
import sys,cv2,numpy as np; T='/tmp/claude-0/s/948675706019/scratchpad/texstone/'; o,W,D=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(','); R=[]
for n in sys.argv[4:]:
    q=[]
    for d in ['fc']+D:
        i=cv2.imread(f'{T}{d}/{n}.jpg')
        if i is None: i=np.zeros((W*3//4,W,3),np.uint8)
        i=cv2.resize(i,(W,int(i.shape[0]*W/i.shape[1])),interpolation=cv2.INTER_AREA if i.shape[1]>W else cv2.INTER_CUBIC); cv2.putText(i,n+' '+{'fc':'film','a0':'before','a4':'after'}.get(d,d),(8,26),0,.8,(0,0,0),4); cv2.putText(i,n+' '+{'fc':'film','a0':'before','a4':'after'}.get(d,d),(8,26),0,.8,(0,255,255),2); q.append(i)
    h=min(i.shape[0] for i in q); R.append(np.hstack([i[:h] for i in q]))
cv2.imwrite(o,np.vstack(R),[1,92])
