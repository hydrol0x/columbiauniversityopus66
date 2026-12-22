# hz.py SEC k x0 y0 plane=val  X,Y X,Y ... : zoomed pixels -> world (other two coordinates)
import sys,os; os.environ.setdefault('PJ','p5.json'); import ray as R, numpy as np
s,k,x0,y0,pl=sys.argv[1],*map(float,sys.argv[2:5]),sys.argv[5]
for a in sys.argv[6:]:
    X,Y=map(float,a.split(',')); print(a,np.round(R.hit(s,pl,x0+X/k,y0+Y/k),2),end='  ')
print()
