import cv2,numpy as np,re,sys
H='/tmp/claude-0/s/948675706019/scratchpad/hartley2/'
def rk(d):
    o={}; S=[int(m.group(1)) for m in re.finditer(r'^\s*(\d+)s ',open(H+d+'.log').read(),re.M)]
    for k,s in enumerate(S): i=cv2.imread(H+d+'/rank_%02d.jpg'%(k//5)); y=(k%5)*360; o[s]=i[y:y+360,640:]
    return o
B=rk('rankc'); f=lambda t,i: cv2.putText(i.copy(),t,(8,352),0,.6,(0,255,255),2)
for s in (1402,1448,1526,1524,1504,1446,1380,1528):
    i=cv2.imread(H+f'rg_{s}.jpg')
    if i is None: print('no',s); continue
    cv2.imwrite(H+f'final_{s}.jpg',np.hstack([f(f'film {s} s',i[:360,:640]),f('first pass',B[s]),f('second pass',i[360:,:640])]),[1,92])
p=cv2.imread(H+'rg_ph.jpg'); q=cv2.imread(H+'loc/23616v.jpg')
if p is not None: w=int(1024*360/635); q=cv2.resize(q,(w,360),interpolation=cv2.INTER_AREA); x=(640-w)//2; cv2.imwrite(H+'final_avenue.jpg',np.hstack([q,p[:,x:x+w]]),[1,92])
