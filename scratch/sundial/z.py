import cv2,numpy as np,sys; S='/tmp/claude-0/s/948675706019/scratchpad/sundial/'
b=cv2.imread(S+'t/oct23_2090.jpg'); h=b.shape[0]//2; a=cv2.imread(S+'t/tour_150.jpg'); c=cv2.imread(S+'t/oct23_2112.jpg')
def z(i,h,x,y,w,hh,k): return np.hstack([cv2.resize(i[y+o:y+o+hh,x:x+w],None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC) for o in (0,h)])
cv2.imwrite(S+'t/z.jpg',np.vstack([z(b,h,640,300,450,260,2.2),z(b,h,700,620,450,300,2.2),np.hstack([cv2.resize(q,(990,int(990*c.shape[0]/1119))) for q in (c[:,:1119],c[:,1119:])])])); cv2.imwrite(S+'t/v1.jpg',a)
for n,(x,y) in dict(top=(900,270),top2=(1250,240),side=(900,500),side2=(1100,380),sideE=(520,440),plate=(620,240),plateR=(1420,170),disc=(1000,150),disc2=(820,150),ring=(250,420),ring2=(1800,420),ros=(790,430)).items(): print(n,'film',a[y-8:y+8,x-12:x+12].mean((0,1))[::-1].round(),'ours',a[y+548+18-8:y+18+548+8,x-12:x+12].mean((0,1))[::-1].round())
