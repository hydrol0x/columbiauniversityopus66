# mk.py OUT sec,.. x,y[,z] ... : crosses at world points on undistorted film (z from lidar when absent), 960 px each
import sys; from hs import *
def proj(c,p): d=np.array(p,float)-np.array(c[:3]); q=v.basis(c[3],c[4],c[6])@d; return None if q[2]<.2 else (1920+q[0]/q[2]*v.focal(c[5]),1080+q[1]/q[2]*v.focal(c[5]))
if __name__=='__main__':
    o=[]; K=[(0,0,255),(0,255,0),(255,80,0),(0,255,255),(255,0,255),(255,255,0),(255,255,255),(0,128,255)]
    for s in sys.argv[2].split(','):
        c=P[s]; u=und(img(int(s)))
        for k,a in enumerate(sys.argv[3:]):
            t=[float(q) for q in a.split(',')]; t=t if len(t)>2 else t+[float(zat([[t[0]]],[[t[1]]])[0,0])]; q=proj(c,t)
            if q and abs(q[0])<1e4 and abs(q[1])<1e4: cv2.drawMarker(u,(int(q[0]),int(q[1])),K[k%8],0,70,7)
        u=cv2.resize(u,(960,540),interpolation=cv2.INTER_AREA); cv2.putText(u,s,(8,30),0,1,(0,255,255),2); o.append(u)
    if len(o)%2: o.append(o[-1]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]),[1,90])
