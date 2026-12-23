from eave import *
def cross(picks):      # list of (sec,u,v): least squares (y,z) of an edge running along x
    A=[];b=[]
    for s,u,v in picks:
        p,d=ray(s,u,v); n=np.array([-d[2],d[1]]); n/=np.linalg.norm(n); A.append(n); b.append(n@p[1:])
    A=np.array(A);b=np.array(b); q,_,_,_=np.linalg.lstsq(A,b,rcond=None); return q,(A@q-b)
if __name__=='__main__':
    B24=[(1924,175,22.7),(1924,300,29.4),(1924,420,37.6)]; T24=[(1924,175,16.3),(1924,300,22.9),(1924,420,31.)]
    print('green bottom',cross(B24+[(1800,290,102.2),(1800,250,107.9)]))
    print('green top   ',cross(T24+[(1800,290,95.5)]))
    for s,u,v in [(1800,290,95.5),(1800,290,102.2),(1800,250,107.9)]: print(u,v,[(y,np.round(at_y(s,u,v,y),2)) for y in (-138.0,-137.5)])
    for v in (16.3,22.7): print('1924 at 175',v,[np.round(at_y(1924,175,v,y),2) for y in (-138.3,-138.0,-137.7)])
    print('bed light line',[np.round(at_y(1924,175,37.5,y),2) for y in (-137.1,-136.9)],[np.round(at_y(1924,300,43.2,y),2) for y in (-137.1,-136.9)])
