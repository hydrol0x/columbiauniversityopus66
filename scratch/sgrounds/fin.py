import cv2,numpy as np,os,glob
C={1304:(0,480,1100,1080),1308:(0,440,1100,1080),1312:(0,300,1920,1080),1316:(0,380,1920,1080),1326:None,1350:None,1356:None,1390:None,1436:None,1450:None,1456:None,1508:None,1520:None,1544:None,1574:None,1586:None,1592:None,1616:(0,440,1920,1080),1672:None,1680:(0,300,1100,920),1696:(0,300,1920,1080),1700:None,1704:None,1712:None,1720:None,1742:None,1756:None,1848:(0,300,1300,1080),1862:(0,300,1920,1080),1874:None,1896:None,1904:None,1912:None,66:None,84:None,100:None,114:None,142:None,150:None,158:None,1290:None}
for f in glob.glob('final_*.jpg'): os.remove(f)
out=[]
for s,c in C.items():
    a=cv2.imread(f'p0/tour_{s:04d}.jpg'); b=cv2.imread(f'f1/tour_{s:04d}.jpg')
    if a is None or b is None: print('missing',s,a is None,b is None)
    if b is None: continue
    x0,y0,x1,y1=c or (0,0,1920,1080); w=1000; h=int(w*(y1-y0)/(x1-x0))
    if a is None: a=np.full_like(b,60)
    T=[cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA) for i in (b[y0:y1,x0:x1],a[1080+y0:1080+y1,x0:x1],b[1080+y0:1080+y1,x0:x1])]
    for t,l in zip(T,('film %d'%s,'before','after')): cv2.putText(t,l,(12,h-14),0,.8,(0,0,0),4); cv2.putText(t,l,(12,h-14),0,.8,(0,255,255),2)
    cv2.imwrite(f'final_{s:04d}.jpg',np.hstack(T),[1,90]); out.append((s,cv2.resize(np.hstack(T),(1500,int(1500*h/3000)))))
new=[q for q in out if q[0] in (66,84,100,114,142,150,158,1290)]
for n,g in (('u1',new[:8]),('u2',new[8:])): cv2.imwrite(f'r/{n}.jpg',np.vstack([q for _,q in g]))
