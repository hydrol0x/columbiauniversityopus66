# tru.py OUT SEC.. : lidar lamps (green, top as measured) and the model's (yellow dot at foot)
import sys,cv2,numpy as np,post as p,video_match as v
D=[l.split() for l in open('dump5.txt')]; D=[(float(d[1]),float(d[2]),float(d[3])) for d in D if d[0].startswith('campus_lamp') and 'bronze' not in d[0]]
T=[list(map(float,l.split())) for l in open('truth.txt')]; A=np.load('pts.npy',mmap_mode='r'); O=[]
for s in [q for q in sys.argv[2:] if q in p.P]:
    im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)); im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); c=p.P[s]
    for x,y,H,n,sp in T:
        r=np.hypot(x-c[0],y-c[1])
        if r>50: continue
        z=p.gz(x,y); uv,zz=v.project(np.array([[x,y,z],[x,y,z+H+.09]]),c,v.K1)
        if min(zz)<1 or not -50<uv[0][0]<690: continue
        q=[tuple(int(t*2) for t in a) for a in uv]; cv2.line(im,q[0],q[1],(0,255,0),1); cv2.line(im,(q[1][0]-10,q[1][1]),(q[1][0]+10,q[1][1]),(0,255,0),2); cv2.putText(im,'%.0f,%.0f'%(x,y),(q[1][0]-20,q[1][1]-5),0,.42,(0,255,0),1)
    for x,y,z in D:
        r=np.hypot(x-c[0],y-c[1])
        if r>40: continue
        uv,zz=v.project(np.array([[x,y,z],[x,y,z+4.2]]),c,v.K1)
        if min(zz)<1 or not -50<uv[0][0]<690: continue
        q=[tuple(int(t*2) for t in a) for a in uv]; cv2.circle(im,q[0],4,(0,255,255),2); cv2.circle(im,q[1],3,(0,200,255),1)
    cv2.putText(im,s+' %.0f %.0f'%(c[0],c[1]),(8,28),0,.8,(0,0,255),2); O.append(im)
if len(O)%2: O.append(O[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(O[i:i+2]) for i in range(0,len(O),2)]),[1,90])
