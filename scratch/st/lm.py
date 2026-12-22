# statue crops with a grid, lens removed (film.py / video_match.py)
import sys; sys.argv=['x']; exec(open('/tmp/claude-0/s/948675706019/scratchpad/st/alv.py').read().split("if __name__")[0])
for f,s,(x0,y0,x1,y1) in (('tour','234',(2500,740,3350,1600)),('tour','266',(1860,820,2460,1440)),('kid','206',(1360,60,2700,1400)),('tour','256',(1350,0,2350,1000)),('tour','240',(1000,0,2100,1100))):
    c=np.clip((img(f,s)[y0:y1,x0:x1]/255.)**.6*255,0,255).astype(np.uint8); k=1500/(x1-x0); c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    for g in range((x0//50+1)*50,x1,50): X=int((g-x0)*k); cv2.line(c,(X,0),(X,c.shape[0]),(0,200,200) if g%100==0 else (0,110,110),1); cv2.putText(c,str(g),(X+2,12),0,.42,(0,0,255),1)
    for g in range((y0//50+1)*50,y1,50): Y=int((g-y0)*k); cv2.line(c,(0,Y),(1500,Y),(0,200,200) if g%100==0 else (0,110,110),1); cv2.putText(c,str(g),(2,Y-3),0,.42,(0,0,255),1)
    cv2.imwrite(S+'st/l_%s%s.jpg'%(f,s),c,[1,90]); print(c.shape)
