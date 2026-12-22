from ov import *
from scipy.optimize import least_squares
# (px,py, x,y,z) ; None coordinate -> free param name; 'L' line picks: (px,py,x,y) with free z
A=[(326,163,-115.95,-89.15,48.1),(347,50.5,-114.22,-88.95,54.71),(342,7,-114.95,-88.63,58.5),(338,36,-115.32,-88.98,55.5),(376,49,-113.12,-88.98,55.5)]
Ln=[(280,7),(276,50),(271,100),(268,143)]
def run(sec,A,Ln,cor,p0,fix=None):
    names=['Zc','Zl']
    def res(v):
        cam=list(v[:5])+[55.5,v[5]]; r=[]
        for px,py,x,y,z in A:
            q,_=V.project(np.array([(x,y,z)]),cam,V.K1); r+= [q[0,0]-px,q[0,1]-py]
        for i,(px,py) in enumerate(Ln):
            q,_=V.project(np.array([(-117.87,-88.92,v[8+i])]),cam,V.K1); r+= [q[0,0]-px,q[0,1]-py]
        for (px,py,x,y),k in cor:
            q,_=V.project(np.array([(x,y,v[k])]),cam,V.K1); r+= [q[0,0]-px,q[0,1]-py]
        r.append((v[2]-42.1)/.15*1.0)
        return r
    best=None
    for dp in (0,10,20):
        for dy in (-10,0,10):
            x0=[p0[0],p0[1],42.1,p0[3]+dy,p0[4]+dp,p0[6],67.8,67.0]+[58,55,52,50][:len(Ln)]
            s=least_squares(res,x0,loss='soft_l1',f_scale=1.5,max_nfev=300)
            if best is None or s.cost<best.cost: best=s
    s=best; print(sec,'cost %.2f'%s.cost,np.round(s.x,2)); print(np.round(res(s.x),1)); return s
run(2192,A,Ln,[((232.5,68.5,-118.95,-70.35),6),((223,107.5,-118.6,-62.3),7)],P['2192'])
