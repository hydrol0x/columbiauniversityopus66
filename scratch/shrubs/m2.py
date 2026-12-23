# m2.py FILE "film x0 y0 x1 y1" "ours x0 y0 x1 y1": means of two different boxes
import sys,cv2
i=cv2.imread(sys.argv[1]); h,w=i.shape[0],i.shape[1]//2
for a,o in ((sys.argv[2],0),(sys.argv[3],w)):
    x0,y0,x1,y1=[float(v) for v in a.split()]; q=i[int(y0*h):int(y1*h),o+int(x0*w):o+int(x1*w)].reshape(-1,3); print('%3d %3d %3d sd %2d'%(*q.mean(0)[::-1],q.mean(1).std()),end=' | ')
print()
