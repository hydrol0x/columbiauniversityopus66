# sh.py OUT TAGS SEC U V W ...: rows of film | tags, each 800x450
import sys,cv2,numpy as np; O='/tmp/claude-0/s/948675706019/scratchpad/northplaza/k4/'; a=sys.argv; R=[]
for i in range(3,len(a),4):
    s=a[i]; U,V,W=map(int,a[i+1:i+4]); H=W*9//16; x=min(max(0,U-W//2),3840-W); y=min(max(0,V-H//2),2160-H); r=[]
    for t in ['film']+a[2].split(','):
        im=cv2.imread(O+f'tour_{s}_{t}.jpg'); im=np.zeros((450,800,3),'u1') if im is None else cv2.resize(im[y:y+H,x:x+W],(800,450),interpolation=cv2.INTER_AREA if W>800 else cv2.INTER_CUBIC); cv2.putText(im,f'{s} {t} {U} {V} {W}',(8,20),0,.6,(0,255,255),2); r.append(im)
    R.append(np.hstack(r))
cv2.imwrite(a[1],np.vstack(R),[1,88])
