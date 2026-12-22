# lq.py x0 y0 x1 y1 : histogram of lidar heights in a rectangle; with 5th/6th arg axis step -> profile
import sys,numpy as np
A=np.load('/tmp/claude-0/s/948675706019/scratchpad/uppercampus/pts.npy',mmap_mode='r'); x0,y0,x1,y1=map(float,sys.argv[1:5]); m=(A[:,0]>x0)&(A[:,0]<x1)&(A[:,1]>y0)&(A[:,1]<y1)&(A[:,3]!=7); P=np.array(A[m])
if len(sys.argv)>5:
    k=0 if sys.argv[5]=='x' else 1; st=float(sys.argv[6]); lo=(x0,y0)[k]; hi=(x1,y1)[k]
    for a in np.arange(lo,hi-1e-6,st):
        q=P[(P[:,k]>=a)&(P[:,k]<a+st)][:,2]
        if len(q): print('%.2f n%d min %.2f p10 %.2f med %.2f p90 %.2f max %.2f'%(a+st/2,len(q),q.min(),*np.percentile(q,[10,50,90]),q.max()))
else:
    h,e=np.histogram(P[:,2],bins=np.arange(P[:,2].min()-.05,P[:,2].max()+.15,.1)); o=np.argsort(-h)[:14]; print(len(P),' '.join('%.2f:%d'%(e[i]+.05,h[i]) for i in sorted(o)))
