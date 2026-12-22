import sys,cv2,numpy as np,os
os.chdir('/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv; sys.argv=['x','/dev/null']
src=open('crop.py').read().split('\nif __name__')[0]; exec('\n'.join(l for l in src.splitlines() if not l.startswith('crop(')))
# ao.py OUT X0 Y0 X1 Y1 PPM LO HI
x0,y0,x1,y1,k,lo,hi=map(float,a[2:9]); im=crop(x0,y0,x1,y1,k).astype('f4'); im=cv2.GaussianBlur(im,(0,0),k*.06)
if lo<0:
    m=cv2.GaussianBlur(im,(0,0),k*3); im=128+(im-m)*hi
else: im=(im-lo)/(hi-lo)*255
im=np.clip(im,0,255).astype('u1').copy()
for x in range(int(np.ceil(x0)),int(x1)+1): u=int((x-x0)*k); cv2.line(im,(u,0),(u,10 if x%5 else 22),(0,255,255),1); cv2.putText(im,str(x),(u+2,34 if x%2 else 22),0,.4,(0,255,255),1)
for y in range(int(np.ceil(y0)),int(y1)+1): w=int((y1-y)*k); cv2.line(im,(0,w),(10 if y%5 else 22,w),(0,255,255),1); cv2.putText(im,str(y),(12,w+4),0,.4,(0,255,255),1)
cv2.imwrite(a[1],im)
