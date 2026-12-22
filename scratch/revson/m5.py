from gp import *
from scipy.optimize import least_squares
f=focal(55.5)
def proj(p,c):
    q=(np.array(p)-np.array(c[:3]))@basis(c[3],c[4],c[5]).T; return np.array([W/2+f*q[0]/q[2],H/2+f*q[1]/q[2]])
def run(piers,name):
    P=[((163.0,y,51.5),(u,215)) for y,u in piers]+[((153.4,-69.5,53.45),(617,193)),((162.,-24.6,75.5),(127,4)),((162.6,-24.6,57),(110,150))]
    def r(c): 
        e=[]
        for p,uv in P: q=proj(p,[c[0],c[1],50.05,c[2],c[3],c[4]]); e+= [q[0]-uv[0],(q[1]-uv[1])*.6]
        return np.array(e+[(c[4])*.5])
    best=None
    for y0 in (-35,-45,-55):
        s=least_squares(r,[127,y0,0,5,0],loss='soft_l1',f_scale=3)
        if best is None or s.cost<best.cost: best=s
    print(name,round(best.cost,1),best.x.round(2),r(best.x)[:2*len(piers):2].round(1),r(best.x)[2*len(piers):].round(1)); return best.x
A=[-28.14,-34.76,-41.38,-48.0,-54.62,-61.24,-67.86,-74.48]
px=[170,None,294,356,408,475,532,588]
run([(a,b) for a,b in zip(A,px) if b],'doorsym')
for off in (-.7,.7,1.3,2,2.6,3.3): run([(a+off,b) for a,b in zip(A,px) if b],'off %.1f'%off)
