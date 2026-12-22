# big crops with a 25 px grid for reading folds (lens removed as in video_match.py)
import sys; sys.argv=['x']; exec(open('/tmp/claude-0/s/948675706019/scratchpad/st/alv.py').read().split("if __name__")[0])
for nm,f,s,(x0,y0,x1,y1),g in (('d1','feb21','248',(1290,1440,1880,2160),.65),('d2','feb21','248',(1830,1440,2420,2160),.65),('d3','feb21','248',(1430,1130,2290,1560),.65),('d4','kid','206',(1540,980,2420,1360),.7)):
    k=1500/max(x1-x0,y1-y0); c=np.clip((img(f,s)[y0:y1,x0:x1]/255.)**g*255,0,255).astype(np.uint8); c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    for q in range((x0//50+1)*50,x1,50): X=int((q-x0)*k); cv2.line(c,(X,0),(X,c.shape[0]),(0,190,190),1); cv2.putText(c,str(q),(X+2,12),0,.42,(60,60,255),1)
    for q in range((y0//50+1)*50,y1,50): Y=int((q-y0)*k); cv2.line(c,(0,Y),(c.shape[1],Y),(0,190,190),1); cv2.putText(c,str(q),(2,Y-3),0,.42,(60,60,255),1)
    cv2.imwrite(S+'st/%s.jpg'%nm,c,[1,92]); print(c.shape)
