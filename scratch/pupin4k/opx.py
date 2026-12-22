import sys; from cam import *
k,ax,val=sys.argv[1],sys.argv[2],float(sys.argv[3]); c=cam(k)
for l in sys.stdin:
    r=l.split(); a,z=float(r[0]),float(r[1]); p={'x':(val,a,z),'y':(a,val,z)}[ax]; uv=project([p],c)[0][0]; print(f'{uv[0]:.1f} {uv[1]:.1f}',*r[2:])
