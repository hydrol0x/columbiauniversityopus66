"""tri.py OUT w VIEW x0 y0 W H ... : film | theirs | mine, same crop"""
import sys,cv2,numpy as np
O='/tmp/claude-0/s/948675706019/scratchpad/plaza/'; o,w=sys.argv[1],int(sys.argv[2]); D=(__import__('os').environ.get('D') or 'theirs,mine').split(','); a=sys.argv[3:]; R=[]
for i in range(0,len(a),5):
    q=a[i].replace(':','_'); x,y,W,H=map(int,a[i+1:i+5]); T=[]
    for n,d in zip(['film']+D,['film']+D):
        im=cv2.imread(f'{O}{d}/{q}.jpg'); im=np.zeros((2160,3840,3),np.uint8) if im is None else im; im=im[max(0,y):y+H,max(0,x):x+W]; im=cv2.resize(im,(w,int(w*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA if W>w else cv2.INTER_CUBIC); cv2.putText(im,f'{q} {n}',(6,20),0,.6,(0,255,255),2); T.append(im)
    R.append(np.hstack(T))
cv2.imwrite(O+o,np.vstack(R))
