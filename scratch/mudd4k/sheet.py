import cv2,sys,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
def sheet(f,secs,out,cols=8,w=240):
    ims=[]
    for s in secs:
        p=f'{S}{f}/f_{s//2+1:04d}.jpg'
        if not os.path.exists(p): continue
        i=cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_8 if w<=480 else cv2.IMREAD_REDUCED_COLOR_4); i=cv2.resize(i,(w,w*9//16),interpolation=cv2.INTER_AREA); cv2.putText(i,str(s),(4,16),0,.5,(0,0,0),3); cv2.putText(i,str(s),(4,16),0,.5,(0,255,255),1); ims.append(i)
    while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(out,np.vstack([np.hstack(ims[k:k+cols]) for k in range(0,len(ims),cols)]),[1,90])
if __name__=='__main__':
    f,a,b,st,out=sys.argv[1:6]; sheet(f,range(int(a),int(b),int(st)),out,int(sys.argv[6]) if len(sys.argv)>6 else 8,int(sys.argv[7]) if len(sys.argv)>7 else 240)
