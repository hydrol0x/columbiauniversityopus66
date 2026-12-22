import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lewisohn')
from cam import *
D='/tmp/claude-0/s/948675706019/scratchpad/earl/'
def crop(i,b,k): x,y,w,h=[int(v*4) for v in b]; return cv2.resize(i[y:y+h,x:x+w],(int(w*k),int(h*k)),interpolation=cv2.INTER_CUBIC)
R=[]
for s,b in (('2264',(0,130,120,110)),('2260',(170,120,120,110))):
    v=undistort(frame(int(s)),4); r=cv2.resize(cv2.imread(f'{D}v8/s{s}.jpg'),(2560,1440),interpolation=cv2.INTER_CUBIC); R.append(np.hstack([crop(v,b,1.6),crop(r,b,1.6)]))
cv2.imwrite(D+'chk.jpg',np.vstack(R))
