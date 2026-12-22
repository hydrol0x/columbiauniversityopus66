import sys; sys.path.insert(0,sys.path[0])
from grid import *
def up(s,px,py,w=960,zg=None):
    c=cam(s); h=w*9//16; f,R,U=basis(c); F=h/2/np.tan(np.radians(c[5])/2); u,v=(px-w/2)/F,(h/2-py)/F; a,b=u,v
    for _ in range(12): q=a*a+b*b; k=1-.08*q+.01*q*q; a,b=u/k,v/k
    d=f+a*R+b*U; z=zg if zg else c[2]-1.8; t=(z-c[2])/d[2]; return (round(c[0]+t*d[0],1),round(c[1]+t*d[1],1))
if __name__=='__main__':
    s=int(sys.argv[1])
    for a in sys.argv[2:]: x,y=a.split(','); print(a,up(s,float(x),float(y)))
