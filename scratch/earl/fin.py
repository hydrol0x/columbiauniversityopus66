import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lewisohn')
from cam import *
D='/tmp/claude-0/s/948675706019/scratchpad/earl/'
def vid(s): i=undistort(frame(int(s)),4); return i
def ren(d,s): return cv2.resize(cv2.imread(f'{D}{d}/{s}.jpg'),(2560,1440),interpolation=cv2.INTER_CUBIC)
def lab(i,t): i=i.copy(); cv2.putText(i,t,(8,24),0,.7,(0,0,0),4); cv2.putText(i,t,(8,24),0,.7,(0,255,255),2); return i
def row(out,s,box,before):
    x,y,w,h=[int(v*4) for v in box]; k=640/w; f=lambda q: cv2.resize(q[y:y+h,x:x+w],None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
    P=[lab(f(vid(s)),f'video {s} s')]+([lab(f(ren('v0','s'+s)),'before')] if before else [])+[lab(f(ren('v8','s'+s)),'now')]; cv2.imwrite(D+out,np.hstack(P),[1,92])
row('final_west_2264.jpg','2264',(40,0,270,270),True); row('final_west_2260.jpg','2260',(220,0,220,260),False); row('final_north_434.jpg','434',(0,100,240,200),False); row('final_north_436.jpg','436',(110,100,260,200),True)
a=cv2.imread(D+'r1/p03.jpg') ; n=cv2.imread(D+'v6/p03.jpg'); o=cv2.imread(D+'v0/p03.jpg'); c=lambda q: cv2.resize(q[90:390,390:670],(900,964),interpolation=cv2.INTER_CUBIC)
b=cv2.resize(cv2.imread(D+'v0.jpg')[330:1990,250:1800],(900,964)); cv2.imwrite(D+'final_campus_1903.jpg',np.hstack([lab(b,'Library of Congress, 1903'),lab(c(o),'before'),lab(c(cv2.imread(D+'v8/p03.jpg')),'now (same camera)')]),[1,92])
V=lambda n,d='v6': cv2.imread(f'{D}{d}/{n}.jpg'); cv2.imwrite(D+'final_views.jpg',np.vstack([np.hstack([V('porch'),V('wdoor','v8')]),np.hstack([V('nfire','v8'),V('acro')])]),[1,92])
