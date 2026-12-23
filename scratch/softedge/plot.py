import numpy as np,cv2,sys
S='/tmp/claude-0/s/948675706019/scratchpad/softedge/'; e=np.fromfile(S+'edges.bin',np.float32).reshape(-1,12)
out,x0,y0,x1,y1,ppm=sys.argv[1],*map(float,sys.argv[2:7]); W,H=int((x1-x0)*ppm),int((y1-y0)*ppm); im=np.full((H,W,3),30,np.uint8)
soft={16,17,18,19}|set(map(int,sys.argv[7].split(','))) if len(sys.argv)>7 else {16,17,18,19}
m=(np.maximum(e[:,0],e[:,2])>x0)&(np.minimum(e[:,0],e[:,2])<x1)&(np.maximum(e[:,1],e[:,3])>y0)&(np.minimum(e[:,1],e[:,3])<y1)
for q in e[m]:
    s=(int(q[7]) in soft)+(int(q[8]) in soft); c=(255,120,60) if q[9]==1 else (60,220,60) if s==1 else (0,200,200) if s==2 else (220,220,220) if abs(q[6])<.03 else (60,60,255)
    cv2.line(im,(int((q[0]-x0)*ppm),int((y1-q[1])*ppm)),(int((q[2]-x0)*ppm),int((y1-q[3])*ppm)),c,1,cv2.LINE_AA)
cv2.imwrite(out,im); print(m.sum()); 
# lists per 1 m cell
R=.45; import collections
E=e[(abs(e[:,0])<250)&(abs(e[:,1])<350)]; cnt=collections.Counter()
for q in E:
    ax,ay,bx,by=q[:4]; 
    for i in range(int(np.floor(min(ax,bx)-R)),int(np.floor(max(ax,bx)+R))+1):
        for j in range(int(np.floor(min(ay,by)-R)),int(np.floor(max(ay,by)+R))+1):
            cx,cy=i+.5,j+.5; t=max(0,min(1,((cx-ax)*(bx-ax)+(cy-ay)*(by-ay))/max(1e-9,(bx-ax)**2+(by-ay)**2))); d=np.hypot(cx-ax-t*(bx-ax),cy-ay-t*(by-ay))
            if d<.707+R: cnt[(i,j)]+=1
v=np.array(list(cnt.values())); print('cells',len(v),'mean',v.mean(),'pct',np.percentile(v,[50,75,90,95,99,99.9]),v.max(), 'refs',v.sum())
