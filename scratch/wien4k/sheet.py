import cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
def sheet(o,f,secs,cols=6,w=420):
    r=[]
    for s in secs:
        i=cv2.imread(f'{S}{f}/f_{s//2+1:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_4)
        if i is None: i=np.zeros((w*9//16,w,3),np.uint8)
        i=cv2.resize(i,(w,w*9//16),interpolation=cv2.INTER_AREA); cv2.putText(i,f'{s}',(8,28),0,.8,(0,255,255),2); r.append(i)
    while len(r)%cols: r.append(np.zeros_like(r[0]))
    cv2.imwrite(o,np.vstack([np.hstack(r[k:k+cols]) for k in range(0,len(r),cols)]),[1,85])
if __name__=='__main__': o,f,a,b,s=sys.argv[1:6]; sheet(o,f,list(range(int(a),int(b),int(s))),*(int(q) for q in sys.argv[6:]))
