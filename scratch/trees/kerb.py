import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees')
from geo import *
from scipy.optimize import least_squares
K={50:((130,268),(293,190),(600,268),(363,179)),54:((80,256.7),(233,196.7),(480,263),(313,193)),58:((80,263),(250,201.7),(463,263),(313,201.7)),62:((83,260),(260,200),(447,263),(327,200)),66:((40,263),(240,201.7),(453,263),(320,193)),70:((0,261.7),(233,200),(393,263),(297,200)),74:((0,261.7),(120,223),(383,268),(267,193))}
road=lambda x: gz(x,-104.75)
def fix(s,YN=-101.05,YS=-108.45,h=.13):
    C,R,_=PS[float(s)]; a,b,c,d=K[s]
    def cam(p): D=cv2.Rodrigues(np.array([p[2],p[3],0.]))[0]; return C+[0,p[0],p[1]],D@R
    def res(p):
        C1,R1=cam(p); r=[]
        for q,Y in ((a,YN),(b,YN),(c,YS),(d,YS)):
            dr=np.r_[und(q),1]@R1; t=(Y-C1[1])/dr[1]; P=C1+dr*t; r.append((P[2]-road(np.clip(P[0],-115,0))-h)*F/np.linalg.norm(P-C1)/2.5)
        return np.r_[r,p[0]/.8,p[1]/.4,p[2]/.02,p[3]/.02]
    o=least_squares(res,np.zeros(4)); C1,R1=cam(o.x); return C1,R1,o.x,res(o.x)[:4]*2.5
if __name__=='__main__':
    import json
    for s in K: C,R,x,r=fix(s); print(s,C.round(2),'h',round(C[2]-road(C[0]),2),'moved',x.round(3),'res px',r.round(1))
