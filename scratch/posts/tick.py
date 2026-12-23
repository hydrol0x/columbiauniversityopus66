# tick.py OUT SEC... : lamps with ticks at 4.2 (green) and 5.1 (red), positions PTS
import sys,cv2,numpy as np,post as p,video_match as v
D=[l.split() for l in open('dump5.txt')]; D=[(float(d[1]),float(d[2]),float(d[3])) for d in D if d[0].startswith('campus_lamp') and 'bronze' not in d[0]]+[(-51.5,-149.98,40.75),(-51.5,-162.31,40.5),(-51.5,-174.83,40.4),(-51.4,-187.67,40.2)]
O=[]
for s in [q for q in sys.argv[2:] if q in p.P]:
    im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)); im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); c=p.P[s]
    for x,y,z in D:
        r=np.hypot(x-c[0],y-c[1])
        if r>38: continue
        uv,zz=v.project(np.array([[x,y,z],[x,y,z+4.2],[x,y,z+5.1]]),c,v.K1)
        if min(zz)<1 or not -50<uv[0][0]<690: continue
        q=[tuple(int(t*2) for t in a) for a in uv]; cv2.line(im,q[0],q[2],(0,255,255),1); cv2.line(im,(q[1][0]-12,q[1][1]),(q[1][0]+12,q[1][1]),(0,255,0),2); cv2.line(im,(q[2][0]-12,q[2][1]),(q[2][0]+12,q[2][1]),(0,0,255),2); cv2.putText(im,'%.0f,%.0f'%(x,y),(q[2][0]-20,q[2][1]-5),0,.35,(0,255,255),1)
    cv2.putText(im,s,(8,28),0,.9,(0,0,255),2); O.append(im)
if len(O)%2: O.append(O[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(O[i:i+2]) for i in range(0,len(O),2)]),[1,90])
