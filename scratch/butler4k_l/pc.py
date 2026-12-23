import sys; from up import *
import cv2
def ours(f,s):
    o=cv2.imread(f'../butler4k/o/{f}_{s}.jpg'); return cv2.resize(o,(3840,2160),interpolation=cv2.INTER_CUBIC) if o.shape[1]!=3840 else o
v0=sys.argv[1]; f,s=v0.split(':'); A=F.film(f,float(s) if '.' in s else int(s)); O=ours(f,s)
for a in sys.argv[2:]:
    n,r=a.split(':'); p=r.split('/'); r1=list(map(int,p[0].split(','))); r2=list(map(int,p[1].split(','))) if len(p)>1 else r1
    for t,I,q in (('film',A,r1),('ours',O,r2)):
        g=I[q[1]:q[1]+q[3],q[0]:q[0]+q[2]].mean(2); g=cv2.resize(I[q[1]:q[1]+q[3],q[0]:q[0]+q[2]],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).mean(2); P=np.percentile(g,[2,10,25,50,75,95]).round(); print(n,t,P,'p5/p75 %.2f'%(np.percentile(g,5)/np.percentile(g,75)))
