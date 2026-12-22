# film | before | after for given seconds from two rank folders: trip.py OUT A B SEC...
import cv2,re,sys,numpy as np
def load(n):
    d={}; o=[re.match(r'\s*(\d+)s\s+colour\s+([\d.]+)\s+structure ([\d.]+)',l) for l in open(n+'.txt')]; o=[m for m in o if m]
    for k,m in enumerate(o):
        p='%s/rank_%02d.jpg'%(n,k//5); d[m.group(1)]=(p,k%5,m.group(2),m.group(3))
    return d
C={}
def get(e):
    if e[0] not in C: C[e[0]]=cv2.imread(e[0])
    i=C[e[0]]; return i[e[1]*360:(e[1]+1)*360]
if __name__=="__main__":
    A,B=load(sys.argv[2]),load(sys.argv[3])
    q=[]
    for s in sys.argv[4:]:
        a,b=get(A[s]),get(B[s]); q.append(np.hstack([a[:,:640],a[:,640:],b[:,640:]]))
    cv2.imwrite(sys.argv[1],np.vstack(q))
