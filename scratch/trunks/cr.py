import sys,numpy as np,cv2
# cr.py OUT GAIN SEC U V W H ... : raw film crops side by side, same height
S='/tmp/claude-0/s/948675706019/scratchpad/'; a=sys.argv[3:]; g=float(sys.argv[2]); o=[]
for k in range(0,len(a),5):
    s,u,v,w,h=map(int,a[k:k+5]); i=cv2.imread(f'{S}refvid/tour/f_{s//2+1:04d}.jpg'); c=i[max(0,v-h//2):v-h//2+h,max(0,u-w//2):u-w//2+w]; o.append(cv2.resize(cv2.convertScaleAbs(c,alpha=g),(int(c.shape[1]*1000/c.shape[0]),1000)))
cv2.imwrite(sys.argv[1],np.hstack(o),[1,90])
