import cv2,numpy as np,post as p,video_match as v,sys
O=[]
for s in [q for q in sys.argv[2:] if q in p.P]:
    im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)); im=cv2.resize(im,None,fx=2,fy=2); c=p.P[s]
    for x,y,z,t,col in ((41.2,-46.3,46.1,71.6,(0,255,0)),(-41.2,-46.5,46.1,71.45,(0,255,0)),(42.6,-46.6,46.1,70.1,(0,255,255)),(-43.6,-46.6,46.1,70.1,(0,255,255)),(40.4,-46,46.1,48,(255,0,255)),(-41.4,-46,46.1,48,(255,0,255))):
        uv,zz=v.project(np.array([[x,y,z],[x,y,z+3],[x,y,z+8],[x,y,z+14],[x,y,t]]),c,v.K1)
        for a,b,za,zb in zip(uv,uv[1:],zz,zz[1:]):
            if min(za,zb)>1 and max(abs(a).max(),abs(b).max())<4000: cv2.line(im,tuple(int(t*2) for t in a),tuple(int(t*2) for t in b),col,1)
    cv2.putText(im,s+' %.0f %.0f'%(c[0],c[1]),(8,28),0,.8,(0,0,255),2); O.append(im)
if len(O)%2: O.append(O[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(O[i:i+2]) for i in range(0,len(O),2)]),[1,90])
