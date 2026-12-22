# means.py FILE "x0 y0 x1 y1" ...: mean colour (r g b) of the same box in the film half and in ours, 0..1 of the half
import sys,cv2
i=cv2.imread(sys.argv[1]); h,w=i.shape[0],i.shape[1]//2
for b in sys.argv[2:]:
    x0,y0,x1,y1=[float(v) for v in b.split()]; f=lambda o: i[int(y0*h):int(y1*h),o+int(x0*w):o+int(x1*w)].reshape(-1,3); q=[f(0),f(w)]; print(b,' | '.join('%3d %3d %3d sd %2d'%(*q_.mean(0)[::-1],q_.mean(1).std()) for q_ in q))
