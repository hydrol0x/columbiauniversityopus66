# ray.py SEC Z "x y" ...: where the ray through a pixel of the 3840x2160 view meets the height Z; project(p) the other way
import sys,math,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F
F.size(3840,2160); F.lens('tour'); P=F.poses('tour')
def basis(c):
    y,p,r=[math.radians(c[i]) for i in (3,4,6)]; f=np.array([math.cos(y)*math.cos(p),math.sin(y)*math.cos(p),math.sin(p)]); R=np.array([math.sin(y),-math.cos(y),0]); U=np.cross(R,f); return f,R*math.cos(r)+U*math.sin(r),U*math.cos(r)-R*math.sin(r)
def ray(s,z,x,y):
    c=P[str(s)]; f,R,U=basis(c); k=1080/math.tan(math.radians(c[5]/2)); d=f+R*(x-1920)/k-U*(y-1080)/k; t=(z-c[2])/d[2]; return c[0]+d[0]*t,c[1]+d[1]*t
def proj(s,p):
    c=P[str(s)]; f,R,U=basis(c); k=1080/math.tan(math.radians(c[5]/2)); q=np.array(p)-np.array(c[:3]); return 1920+k*q@R/(q@f),1080-k*q@U/(q@f)
if __name__=='__main__':
    for a in sys.argv[3:]: x,y=a.split(); print(a,'-> %.2f %.2f'%ray(sys.argv[1],float(sys.argv[2]),float(x),float(y)))
