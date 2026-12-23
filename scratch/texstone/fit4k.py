# flat limestone at the 4K film's scale: std of bands 1..16 px (3.3 mm a pixel); film targets from John Jay, Kent, Philosophy
VERT=0
import bench as b,numpy as np,cv2,sys
D=7.; Q=b.wall('M_LIMESTONE',ch=62,h=12,w=40); W=960; FL=300*D
VF=1; fov=2*np.degrees(np.arctan((540 if VERT else W)/2/FL)); B=(1,2,4,8,16)
for z in (1.7,4.):
    c=b.shade(None,Q,(3.,-D,z),90,0,w=W,h=540,ss=2,fov=2*np.degrees(np.arctan(np.tan(np.radians(fov/2))*(1 if VF else 1)))); l=np.log(c[...,1]**(1/2.2)+.01); q=[cv2.GaussianBlur(l,(0,0),a)-cv2.GaussianBlur(l,(0,0),2*a) for a in B]; R=[]
    for y in range(20,340,60):
        for x in range(20,760,80): R.append([float(t[y:y+150,x:x+150].std()) for t in q])
    print('z',z,'q25',np.percentile(R,25,axis=0).round(4),'median',np.median(R,0).round(4))
print('film            [.0010 .0015 .0020 .0024 .0031] John Jay, [.0013 .0021 .0038 .0061 .0070] Kent, [.0014 .0020 .0025 .0027 .0027] Philosophy')
