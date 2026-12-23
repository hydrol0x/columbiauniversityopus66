from kerb import *
import json
def fix2(s,pts,Y,h=1.62,sy=.8,sr=.02,hs=.05):
    C,R,_=PS[float(s)]
    def cam(p): D=cv2.Rodrigues(np.array([p[2],p[3],0.]))[0]; return C+[0,p[0],p[1]],D@R
    def res(p):
        C1,R1=cam(p); r=[]
        for q in pts: dr=np.r_[und(q),1]@R1; t=(Y-C1[1])/dr[1]; P=C1+dr*t; r.append((P[2]-road(np.clip(P[0],-115,0))-.13)*F/np.linalg.norm(P-C1)/2.5)
        return np.r_[r,p[0]/sy,(C1[2]-road(C1[0])-h)/hs,p[2]/sr,p[3]/sr]
    o=least_squares(res,np.zeros(4)); C1,R1=cam(o.x); return C1,R1,o.x,res(o.x)[:len(pts)]*2.5
if __name__=='__main__':
    J=json.load(open('kfix.json'))
    for s,p,Y in ((38,((0,288),(180,328)),-108.45),(40,((0,280),(190,328)),-108.45),(46,((490,328),(640,305)),-101.05),(48,((293,328),(613,200)),-101.05),(36,((0,320),(213,228)),-101.05),(2176,((0,268),(320,230),(480,202)),-101.05)):
        if str(s) in J: continue
        C,R,x,r=fix2(s,p,Y); print(s,C.round(2),'moved',x.round(3),'res',r.round(1)); J[str(s)]=[C.tolist(),R.tolist()]
    json.dump(J,open('kfix.json','w'))
