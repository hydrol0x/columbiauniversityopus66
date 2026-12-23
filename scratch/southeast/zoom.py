# zoom.py OUT SEC u0 v0 u1 v1 k : frame crop with pixel ticks
import sys,cv2
o,s=sys.argv[1],int(sys.argv[2]); u0,v0,u1,v1=map(int,sys.argv[3:7]) if len(sys.argv)>6 else (0,0,640,360); k=float(sys.argv[7]) if len(sys.argv)>7 else 2.4
im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1))[v0:v1,u0:u1]; im=cv2.convertScaleAbs(im,alpha=1.35,beta=8); im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
st=20 if k>2 else 40
for u in range((u0//st+1)*st,u1,st): cv2.line(im,(int((u-u0)*k),0),(int((u-u0)*k),6),(0,255,255),1); cv2.putText(im,str(u),(int((u-u0)*k)-10,18),0,.38,(0,255,255),1)
for v in range((v0//st+1)*st,v1,st): cv2.line(im,(0,int((v-v0)*k)),(6,int((v-v0)*k)),(0,255,255),1); cv2.putText(im,str(v),(8,int((v-v0)*k)+4),0,.38,(0,255,255),1)
cv2.putText(im,str(s),(im.shape[1]-70,im.shape[0]-10),0,.8,(0,255,255),2); cv2.imwrite(o,im)
