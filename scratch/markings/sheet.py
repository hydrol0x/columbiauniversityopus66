"""sheet.py OUT.jpg W NAME[:x,y,w,h in 4K] ... -- DIR DIR..: rows of names, columns film and DIRs"""
import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/markings/'; a=sys.argv[1:]; o=a.pop(0); W=int(a.pop(0)); k=a.index('--') if '--' in a else len(a); N=a[:k]; D=a[k+1:] or ['before']; R=[]
for n in N:
    q=n.split('@'); row=[]
    for d in ['film']+D:
        i=cv2.imread(f'{S}{d}/{q[0]}.jpg')
        if i is None: i=np.zeros((2160,3840,3),np.uint8)
        if i.shape[1]!=3840: i=cv2.resize(i,(3840,2160),interpolation=cv2.INTER_CUBIC)
        if len(q)>1: x,y,w,h=map(int,q[1].split(',')); i=i[y:y+h,x:x+w]
        row.append(cv2.resize(i,(W,round(W*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA if i.shape[1]>W else cv2.INTER_CUBIC)); cv2.putText(row[-1],d+' '+q[0],(6,18),0,.55,(0,0,0),3); cv2.putText(row[-1],d+' '+q[0],(6,18),0,.55,(0,255,255),1)
    R.append(np.hstack(row))
cv2.imwrite(o,np.vstack(R),[1,92])
