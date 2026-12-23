import sys,cv2,os
os.chdir('/tmp/claude-0/s/948675706019/scratchpad'); out=sys.argv[1]; a=list(map(float,sys.argv[2:7])); sys.argv=['crop.py']
src=open('crop.py').read().split('\nif __name__')[0]; src='\n'.join(l for l in src.splitlines() if not l.startswith('crop(')); exec(src)
im=crop(*a).copy(); x0,y0,x1,y1,p=a
for g in range(int(x0//5)*5,int(x1)+1,5): cv2.line(im,(int((g-x0)*p),0),(int((g-x0)*p),8),(0,255,255),1); cv2.putText(im,str(g),(int((g-x0)*p)+2,20),0,.42,(0,255,0),1)
for g in range(int(y0//5)*5,int(y1)+1,5): cv2.line(im,(0,int((y1-g)*p)),(8,int((y1-g)*p)),(0,255,255),1); cv2.putText(im,str(g),(10,int((y1-g)*p)),0,.42,(0,255,0),1)
cv2.imwrite(out,im)
