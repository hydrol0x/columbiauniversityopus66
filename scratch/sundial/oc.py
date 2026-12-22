import cv2,sys
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
def c(q,x0,y0,x1,y1,o,k=1.):
    f,s=q.split(':'); i=cv2.imread(f'{S}{f}/f_{int(s)//2+1:04d}.jpg'); H=i.shape[0]/2160; i=i[int(y0*H):int(y1*H),int(x0*H):int(x1*H)]; i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC if k>1 else cv2.INTER_AREA); cv2.imwrite(o,i,[1,93])
a=sys.argv[1:]
while a: c(a[0],*map(int,a[1:5]),a[5],float(a[6])); a=a[7:]
