import cv2,sys,numpy as np
# g.py OUT sec x0 y0 x1 y1 scale : crop with pixel ruler of the original frame
s,x0,y0,x1,y1,sc=[int(float(v)) for v in sys.argv[2:8]]
i=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1))[y0:y1,x0:x1]; i=(((i/255.)**.7)*255).astype(np.uint8)
i=cv2.resize(i,None,fx=sc,fy=sc,interpolation=cv2.INTER_LANCZOS4)
for u in range((x0+9)//10*10,x1,10): cv2.line(i,((u-x0)*sc,0),((u-x0)*sc,i.shape[0]),(0,255,255) if u%50==0 else (120,120,120),1); cv2.putText(i,str(u),((u-x0)*sc+1,10),0,.38,(0,255,0),1)
for v in range((y0+9)//10*10,y1,10): cv2.line(i,(0,(v-y0)*sc),(i.shape[1],(v-y0)*sc),(0,255,255) if v%50==0 else (120,120,120),1); cv2.putText(i,str(v),(1,(v-y0)*sc-1),0,.38,(0,255,0),1)
cv2.imwrite(sys.argv[1],i)
