import sys,json,re,cv2,numpy as np
from bstat import *
N='shots/' if len(sys.argv)<2 else sys.argv[1]
def new(s): return cv2.imread(N+f'{s:04d}.png')[:,640:]
for nm,s,(x0,x1,y0,y1),c,k in [('avery 760',760,(585,638,60,280),9.1,(.92,1)),('avery 756',756,(285,375,150,300),4.1,(1.08,1.04)),('avery 756low',756,(285,375,230,320),4.1,(1.08,1.04)),('chapel 892',892,(52,88,215,300),3.4,(1,1))]:
    for tag,a,q in (('film',film(s),1),('old ',ours(s),k[0]),('new ',new(s),k[1])):
        p=a[y0:y1,x0:x1]; r=stats(p if tag=='film' else cv2.GaussianBlur(a,(0,0),.8)[y0:y1,x0:x1],c*q); m=lin(p).reshape(-1,3).mean(0)[::-1]; print(nm,tag,(255*m**(1/2.2)).round().astype(int),{x:float(r[x]) for x in ('loc','course','unit','rg','rgsd','bg','bgsd')},r['pct'])
