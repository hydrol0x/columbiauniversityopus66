import sys; sys.path.insert(0,'.'); from grid import *
q=[]
for s in sys.argv[2:]:
    im=cv2.resize(und(s),None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC); f=v.focal(55.5)*1.5
    c=P.get(s); t=s
    if c:
        t+=' %.1f %.1f %.1f y%.0f'%(c[0],c[1],c[2],c[3])
        for a in range(-40,41,10): x=int(480-f*np.tan(np.radians(a))); cv2.line(im,(x,530),(x,540),(0,255,255),2); cv2.putText(im,'%d'%((c[3]+a)%360),(x-12,526),0,.4,(0,255,255),1)
    cv2.putText(im,t,(5,22),0,.7,(0,0,255),2); q.append(im)
if len(q)%2: q.append(q[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(q[i:i+2]) for i in range(0,len(q),2)]))
