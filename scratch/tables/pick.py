# pick.py "view U V [w]" ... : ground place of a round table whose top centre is seen at U V (w: width of the top in pixels, a second estimate)
import sys
from gp import *
for a in sys.argv[1:]:
    q,U,V,*w=a.split(); U,V=float(U),float(V)
    try:
        p=at(q,U,V,.775); f,s=F.view(q); c=F.cam(f,s); D=math.hypot(p[0]-c[0],p[1]-c[1]); t=''
        if w:
            o,d=ray(q,U,V); o2,d2=ray(q,U+float(w[0])/2,V); o1,d1=ray(q,U-float(w[0])/2,V); an=math.acos(np.dot(d1,d2)/np.linalg.norm(d1)/np.linalg.norm(d2)); r=.457/math.tan(an/2); e=o+d/np.linalg.norm(d)*r; t='  by width %s dist %.1f z %.2f'%(np.round(e[:2],2),math.hypot(e[0]-c[0],e[1]-c[1]),e[2]-.775)
        print('%-28s ground %s z %.2f dist %.1f'%(a,np.round(p[:2],2),p[2]-.775,D),t)
    except BaseException as e: print(q,'fail',repr(e)[:80])
