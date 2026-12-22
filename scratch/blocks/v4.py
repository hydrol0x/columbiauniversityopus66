# v4.py list OUT.txt VIEW...            : shot list for morningside in the cameras of the 4K films
# v4.py crop PREFIX DIR[,DIR2] "name view u v w" ... : film | ours (| second) cut-outs
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,os.getcwd()+'/tools']
import film as F
n=lambda q:q.replace(':','_')
if sys.argv[1]=='list':
    with open(sys.argv[2],'w') as o:
        for q in sys.argv[3:]: f,s=F.view(q); o.write(f'{n(q)} {F.preset(f,s)} '+' '.join('%.4f'%c for c in F.cam(f,s))+'\n')
else:
    for a in sys.argv[4:]:
        q=a.split(); f,s=F.view(q[1]); u,w0,w=int(q[2]),int(q[3]),int(q[4]); h=w*int(q[5])//100 if len(q)>5 else w*3//4; x=max(0,min(3840-w,u-w//2)); y=max(0,min(2160-h,w0-h//2)); L=[F.film(f,s)[y:y+h,x:x+w]]
        for d in sys.argv[3].split(','): i=cv2.imread(f'{d}/{n(q[1])}.jpg'); L+=[np.full((h,8,3),255,np.uint8),i[y:y+h,x:x+w]]
        cv2.imwrite(f'{S}/blocks/k/{sys.argv[2]}{q[0]}.jpg',np.hstack(L),[1,90])
