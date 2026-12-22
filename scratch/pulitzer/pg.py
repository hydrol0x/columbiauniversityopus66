import cv2,sys
# pg.py OUT SEC x0 y0 x1 y1 k   crop with pixel grid (labels in 640x360 pixels)
o,s,x0,y0,x1,y1,k=sys.argv[1],*map(int,sys.argv[2:8]); im=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{s//2+1:04d}.jpg')[y0:y1,x0:x1]; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
for x in range((x0+9)//10*10,x1,10): cv2.line(im,((x-x0)*k,0),((x-x0)*k,im.shape[0]),(0,255,255) if x%50==0 else (90,160,90),1); cv2.putText(im,str(x),((x-x0)*k+1,9),0,.33,(0,0,255),1)
for y in range((y0+9)//10*10,y1,10): cv2.line(im,(0,(y-y0)*k),(im.shape[1],(y-y0)*k),(0,255,255) if y%50==0 else (90,160,90),1); cv2.putText(im,str(y),(1,(y-y0)*k-1),0,.33,(0,0,255),1)
cv2.imwrite(o,im,[1,93])
