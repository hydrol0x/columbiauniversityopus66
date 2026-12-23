import cv2,sys
# zoom: OUT SEC x0 y0 x1 y1 scale
o,s,x0,y0,x1,y1,k=sys.argv[1],int(sys.argv[2]),*map(int,sys.argv[3:7]),float(sys.argv[7])
im=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{s//2+1:04d}.jpg')[y0:y1,x0:x1]
im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); im=cv2.convertScaleAbs(im,alpha=1.5,beta=20)
st=20 if k>=3 else 40
for x in range((x0//st+1)*st,x1,st): cv2.line(im,(int((x-x0)*k),0),(int((x-x0)*k),6),(0,255,255),1); cv2.putText(im,str(x),(int((x-x0)*k)+2,14),0,.4,(0,255,0),1)
for y in range((y0//st+1)*st,y1,st): cv2.line(im,(0,int((y-y0)*k)),(6,int((y-y0)*k)),(0,255,255),1); cv2.putText(im,str(y),(8,int((y-y0)*k)+4),0,.4,(0,255,0),1)
cv2.imwrite(o,im,[1,93])
