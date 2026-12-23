"""tops.py OUT SECS : rectified film | lab, 2.2-7.2 m ahead"""
import sys; sys.path.insert(0,sys.path[0]); from view import *; from gsr import top,sharpen,und; from many import ground
L=mk(); L.ev=.42; mat=('M_HERRINGBONE','M_DECKBRICK','M_TANPAVER'); O=[]
for s in map(int,sys.argv[2].split(',')):
    try: h,n=ground(s,mat)
    except Exception as e: print(s,e); continue
    p=X+f'st_{s:04d}.png'; im=cv2.imread(p) if os.path.exists(p) else cv2.resize(und(cv2.imread(S+f'all/f_{s//2+1:04d}.jpg')),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    o=L.shot(P[str(s)],[],1920,1080,n=4,tri=TT); r=[]
    for q,sh in ((im,2.),(o,.6)):
        t=sharpen(top(q,s,3,-2.2,2.2,2.2,7.2,80,z=h),2.4,sh); md=np.median(t[120:300].reshape(-1,3).max(1)); r.append(np.clip(t*(140/max(md,20)),0,255).astype(np.uint8))
    a=np.hstack(r); K=P[str(s)]; cv2.putText(a,f's{s} at {K[0]:.0f},{K[1]:.0f} yaw {K[3]%360:.0f}',(6,16),0,.45,(0,255,255),1); O.append(a)
while len(O)%3: O.append(O[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(O[i:i+3]) for i in range(0,len(O),3)]),[1,92])
