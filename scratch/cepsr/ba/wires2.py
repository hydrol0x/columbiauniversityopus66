# lines of the building from the solved measures (V) -> list of 3D segments with a tag
from cam import *
V=json.load(open(D+'solved.json'))
def lines(V=V):
    L=[]; g=lambda k:V[k]; ya,xa=g('ya'),g('xa'); cx,SP,hw,hh=g('cx'),g('SP'),g('hw'),g('hh'); xb=2*cx-xa
    S=[g(f's{i}') for i in range(5)]; T=[g(f't{i}') for i in range(5)]
    def rect(ax,v,a0,a1,z0,z1,tag):
        P=(lambda a,z:(v,a,z)) if ax=='x' else (lambda a,z:(a,v,z)); q=[P(a0,z0),P(a1,z0),P(a1,z1),P(a0,z1)]
        for i in range(4): L.append((q[i],q[(i+1)%4],tag))
    for s in (-1,1):       # square windows of the south front
        for i in range(5): u=[cx+s*(g('xs0')-cx)*-1,cx+s*(g('xs1')-cx)*-1]; rect('y',ya,min(u),max(u),S[i],T[i],'S')
    for i in range(5):
        for k in range(-4,5): rect('y',ya,cx+k*SP-hw,cx+k*SP+hw,S[i]-.05,S[i]+hh,'S')
    for x,t in ((xa,'W'),(xb,'E')):
        for i in range(5): rect('x',x,g('yw0'),g('yw1'),S[i],T[i],t)
    for s,t in ((-1,'W'),(1,'E')):
        m=lambda x:x if s<0 else 2*cx-x
        xo,xp=m(g('xo')),m(g('xp')); L.append(((xo,g('yb'),53.8),(xo,g('yb'),80),t+'S')); L.append(((m(g('xw')),g('yb'),54.41),(m(g('xw')),g('yb'),72.8),'S'))
        L.append(((xp,g('yp'),54),(xp,g('yp'),80),t)); 
        L+= [((xo,g('yb'),g('zl0')),(xo,g('yb1'),g('zl0')),t),((xo,g('ybw'),g('zl0')),(xo,g('ybw'),g('zl1')),t),((xo,g('yb1'),g('zl0')),(xo,g('yb1'),g('zl1')),t),((xo,g('ybw'),g('zl1')),(xo,g('yb1'),g('zl1')),t),((xo,g('ybw'),g('zu0')),(xo,g('yb1'),g('zu0')),t),((xo,g('ybw'),g('zu1')),(xo,g('yb1'),g('zu1')),t)]
        L+= [((m(g('xl')),g('yl'),g(z)),(m(g('xl')),g('yq'),g(z)),t) for z in ('zled','zledb')]
        L+= [((xo,g('yb'),g('zl0')),(m(xa) if s<0 else xb,g('yb'),g('zl0')),'S')]
    for x in (xa,xb): L.append(((x,ya,48.3),(x,ya,84),'SWE'))
    J=[g('j0')+.6137*i for i in range(9)]
    hp,pf,pd=g('hp'),g('pf'),g('pd')
    for k in range(8):
        x=cx+(k-3.5)*SP; zt,zb=g('zpt'),47.27
        for e in (-1,1): L.append(((x+e*hp,pf,zb),(x+e*hp,pf,zt),'S'))
        for z in (g('zpj'),g('pa'),g('pb'),g('pc')): L.append(((x-hp,pf,z),(x+hp,pf,z),'S')); L.append(((x-hp,pf,z),(x-hp,pf+pd,z),'W')); L.append(((x+hp,pf,z),(x+hp,pf+pd,z),'E'))
        L.append(((x-hp,pf+pd,zb),(x-hp,pf+pd,zt),'W')); L.append(((x+hp,pf+pd,zb),(x+hp,pf+pd,zt),'E'))
    L.append(((g('bx0'),g('bf'),g('zpt')),(2*cx-g('bx0'),g('bf'),g('zpt')),'S'))
    for s,t in ((-1,'W'),(1,'E')):
        m=lambda x:x if s<0 else 2*cx-x
        for i,z in enumerate(J):
            if i<8: L.append(((m(g('xp')),171.35,z),(m(g('xp')),175.2,z),t))
            L.append(((m(g('xo')),g('yb'),z),(m(g('xo')),167.0,z),t)); L.append(((m(g('xo')),169.2,z),(m(g('xo')),171.2,z),t))
            L.append(((m(-25.5),g('yb'),z),(m(-23.4),g('yb'),z),'S')); L.append(((m(xa),ya,z),(m(-18.2),ya,z),'S')); L.append(((m(-16.4),ya,z),(m(-15.0),ya,z),'S'))
            L.append(((m(xa),ya,z),(m(xa),g('yb'),z),t))
        L.append(((m(g('xp')),g('yp'),48.2),(m(g('xp')),g('yp'),53),t)); L.append(((m(g('xo')),g('yb'),48.2),(m(g('xo')),g('yb'),53.8),t+'S'))
        for q in range(5): L.append(((m(g('xp')),171.3,S[q]),(m(g('xp')),179.9,S[q]),t))
    return L
def wire2(k,out,U=None,V_=None,w=None,c=None,L=None,scale=.5):
    i=img(k); c=c or cam(k)
    for a,b,t in L or lines():
        q,z=project(np.array([a,b]),c)
        if (z<.5).any() or np.abs(q).max()>30000: continue
        cv2.line(i,tuple(int(t) for t in q[0]),tuple(int(t) for t in q[1]),(0,0,255) if 'S' in t else (255,0,255),2,16)
    if U is not None: i=i[max(0,V_-w*9//32):,max(0,U-w//2):][:w*9//16,:w]; scale=1800/w
    cv2.imwrite(out,cv2.resize(i,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA))
if __name__=='__main__':
    for k in sys.argv[1:]: wire2(k,D+'w_'+k.replace(':','_')+'.jpg')
