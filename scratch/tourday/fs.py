import sys,cv2,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/'
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
# fs.py OUT COLS SCALE sec|sec:x0,y0,x1,y1 ...  (u prefix = undistort)
o,c,k=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); T=[]
for q in sys.argv[4:]:
    un=q.startswith('u'); q=q.lstrip('u'); s,_,r=q.partition(':'); i=cv2.imread(S+f'all/f_{int(s)//2+1:04d}.jpg')
    if un: i=v.undistort(i,v.FOV,v.K1)
    x0,y0,x1,y1=(map(int,r.split(',')) if r else (0,0,640,360))
    i=i[y0:y1,x0:x1]; i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    # ruler ticks each 20 px
    for x in range((x0+19)//20*20,x1,20): cv2.line(i,(int((x-x0)*k),0),(int((x-x0)*k),8 if x%100 else 16),(0,255,255),1); 
    for x in range((x0+99)//100*100,x1,100): cv2.putText(i,str(x),(int((x-x0)*k)+2,26),0,.4,(0,255,255),1)
    for y in range((y0+19)//20*20,y1,20): cv2.line(i,(0,int((y-y0)*k)),(8 if y%100 else 16,int((y-y0)*k)),(0,255,255),1)
    for y in range((y0+99)//100*100,y1,100): cv2.putText(i,str(y),(18,int((y-y0)*k)+4),0,.4,(0,255,255),1)
    cv2.putText(i,s,(30,20),0,.6,(0,255,0),2); T.append(i)
w=max(i.shape[1] for i in T); h=max(i.shape[0] for i in T); T=[cv2.copyMakeBorder(i,0,h-i.shape[0]+2,0,w-i.shape[1]+2,cv2.BORDER_CONSTANT) for i in T]
while len(T)%c: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[r:r+c]) for r in range(0,len(T),c)]))
