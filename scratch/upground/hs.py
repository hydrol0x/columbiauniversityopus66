# hs.py SEC U VFOOT VTOP [dz] : foot on the lidar ground, height; undistorted 3840 px
import sys; from lib import *
v.W,v.H=3840,2160
def ray(c,U,V): return np.array([(U-1920)/v.focal(c[5]),(V-1080)/v.focal(c[5]),1])@v.basis(c[3],c[4],c[6])
def foot(s,U,V,dz=0.):
    c=P[str(s)]; c=c['pose'] if isinstance(c,dict) else c; r=ray(c,U,V); z=45.9
    for _ in range(12): t=(z-c[2])/r[2]; x,y=c[0]+r[0]*t,c[1]+r[1]*t; z=float(zat([[x]],[[y]])[0,0])+dz
    return x,y,z,c
if __name__=='__main__':
    s,U,a,b=[float(q) for q in sys.argv[1:5]]; x,y,z,c=foot(int(s),U,a,float(sys.argv[5]) if len(sys.argv)>5 else 0.); d=np.hypot(x-c[0],y-c[1]); r=ray(c,U,b); print('foot %.2f %.2f %.2f  dist %.2f  h %.3f'%(x,y,z,d,c[2]+r[2]*d/np.hypot(r[0],r[1])-z))
def foot2(s,U,V,h=1.55):      # on a level plane h below the camera: 1.55 m fits people, trees and the walk's width at 312-316
    c=P[str(s)]; r=ray(c,U,V); t=-h/r[2]; return round(float(c[0]+r[0]*t),2),round(float(c[1]+r[1]*t),2)
