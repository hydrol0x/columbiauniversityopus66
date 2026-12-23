"""pick.py name=x,y,z,yaw,pitch,fov;u,v;u,v ... : material, depth and world place under pixels of a fly view (1920x1280)"""
import sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); a=sys.argv[1:]; sys.argv=['film.py']
import film as F; v=F.v; F.size(1920,1280); e=v.Engine('/tmp/pick%d'%__import__('os').getpid(),tex=512,frames=2)
for q in a:
    n,c=q.split('='); c=c.split(';'); r=e.shot('s',[float(k) for k in c[0].split(',')]+[0],'overcast'); print([k for k in vars(r)] if q==a[0] else '')
    for p in c[1:]:
        u,w=map(int,p.split(',')); print(n,u,w,{k:np.asarray(getattr(r,k))[w,u].tolist() for k in vars(r) if hasattr(getattr(r,k),'shape') and getattr(r,k).ndim>=2 and getattr(r,k).shape[0]>1000})
e.close()
