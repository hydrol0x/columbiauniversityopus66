import sys; sys.path.insert(0,'.'); from grid import *
YC=40.3
pw=[(78.4,44.3),(83.2,44.3),(83.2,49.4),(85.5,49.4),(85.5,51.95),(81.5,51.95),(81.5,54.8),(78.4,54.8)]
pe=[(90.6,43.3),(94.4,43.3),(94.4,54.8),(90.2,54.8),(90.2,51.95),(87.1,51.95),(87.1,49.4),(90.6,49.4)]
ps=[(90.6,35.9),(94.4,35.9),(94.4,25.8),(90.2,25.8),(90.2,28.65),(87.1,28.65),(87.1,32.3),(90.6,32.3)]
pt=[(x,2*YC-y) for x,y in pw]
L=[(p,z) for p,z in ((pw,47.43),(pt,47.43),(pe,47.2),(ps,47.2))]
def over(s,cam=None,L=L,K=2):
    if cam: P[str(s)]=cam
    im=cv2.resize(und(s),None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)
    for (p,z),c in zip(L,((0,255,255),(255,255,0),(0,200,0),(255,80,255))):
        for zz in (z,46.85):
            for a,b in zip(p,p[1:]+p[:1]):
                q=[proj((a[0]+(b[0]-a[0])*k/40,a[1]+(b[1]-a[1])*k/40,zz),s) for k in range(41)]
                for (u,d),(v2,e) in zip(q,q[1:]):
                    if d[0]>.3 and e[0]>.3 and max(abs(u).max(),abs(v2).max())<5000: cv2.line(im,tuple(int(t*K) for t in u[0]),tuple(int(t*K) for t in v2[0]),c,2 if zz==z else 1,cv2.LINE_AA)
    cv2.putText(im,str(s),(5,25),0,.8,(0,0,255),2); return im
if __name__=='__main__':
    q=[over(s,K=1.5) for s in map(int,sys.argv[1:])]
    if len(q)%2: q.append(q[0]*0)
    cv2.imwrite('ov.jpg',np.vstack([np.hstack(q[i:i+2]) for i in range(0,len(q),2)]))
