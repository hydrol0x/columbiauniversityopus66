import cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/st/'; nm=sys.argv[1]; H=int(sys.argv[2]); g=float(sys.argv[3])
for q in sys.argv[4:]:
    n,b=q.split('='); x0,y0,x1,y1=[int(int(t)*2/3) for t in b.split(',')]; a=cv2.imread(S+nm+'_'+n+'.jpg'); w=a.shape[1]//2; k=H/(y1-y0)
    m=np.hstack([cv2.resize(t[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC) for t in (a[:,:w],a[:,w:])]); m=np.clip((m/255.)**g*255,0,255).astype(np.uint8); cv2.imwrite(S+'c_'+n+'.jpg',m,[1,92]); print(n,m.shape)
