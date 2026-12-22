import sys,io,contextlib; O='/tmp/claude-0/s/948675706019/scratchpad/lettering/'; sys.path.insert(0,O); D=sys.argv[1]; sys.argv=['x','list']
with contextlib.redirect_stdout(io.StringIO()): import let
import cv2,numpy as np
# name sec zcrop(x0 y0 w) film tile box, ours tile box (tile px at 367 wide, y from tile top)
B=[('JOURNALISM',1924,1560,280,720,(66,86,274,112),(82,88,250,112)),('FOR THE ADV',810,1560,440,700,(58,164,285,186),(62,158,284,184)),('NATURAL SC',810,1560,440,700,(70,186,275,212),(72,182,276,206)),('ERECTED',810,1560,440,700,(90,54,262,74),(92,54,260,78)),('ECCLESIA',894,1100,440,1800,(150,70,268,146),(160,74,274,146)),('HAMILTON sm',1382,700,1900,440,(60,94,332,136),(62,92,300,130)),('JOHN JAY',1542,540,1360,360,(50,138,296,192),(8,106,310,172)),('GRAD SCHOOL',1906,2320,900,540,(74,80,170,150),(108,80,206,140))]
for n,s,x0,y0,w,a,b in B:
    f=let.film(s); o=cv2.imread(f'{D}/t{s:04d}.jpg'); r=[]
    for im,q in ((f,a),(o,b)):
        k=w/367; c=cv2.cvtColor(im[int(y0+q[1]*k):int(y0+q[3]*k),int(x0+q[0]*k):int(x0+q[2]*k)],cv2.COLOR_BGR2GRAY).astype(float); c=(c/255)**2.2; m=cv2.GaussianBlur(c,(0,0),max(6,c.shape[0]/3)); d=c/m; r.append((np.percentile(d,6)/np.percentile(d,70),np.median(c)))
    print('%-12s film cut/stone %.2f (stone %.2f)   ours %.2f (stone %.2f)'%(n,*r[0],*r[1]))
