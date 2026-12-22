from cam import *
from scipy.optimize import least_squares
F=55.5
PA=[(-107.58,-17.07,52.59,1332,262),(-110.02,-17.07,52.59,1412,178),(-102.5,-17.07,52.59,1232,402),(-104.94,-17.07,52.59,1282,338),(-102.5,-17.07,57.95,1212,180),(-104.94,-17.07,57.95,1252,128)]
SH=[((350,622),(1221,447)),((504,630),(1362,425)),((430,625),(1300,432)),((578,628),(1435,420)),((278,622),(1190,455)),((640,560),(1590,350)),((205,560),(1096,425))]
RA=[(958,565),(100,542),(1540,582),(400,549)]; RB=[(800,450),(1060,383),(1290,322),(1440,295),(1850,212)]   # top rail
BA=[(10,1078)]; 
def unpack(p):
    a=np.r_[p[:5],F,p[5]]; b=np.r_[p[6:11],F,p[11]]; return a,b,p[12],p[13],p[14],p[15:15+2*len(SH)].reshape(-1,2),p[-2:]
def res(p):
    a,b,xe,ys,yn,sh,fl=unpack(p); r=[]
    q=project([x[:3] for x in PA],a)*3-np.array([x[3:] for x in PA]); r+=list(q.ravel())
    def vert(c,x,y,u,v): z=zat(x,y,v/3,c); return project([(x,y,z)],c)[0][0]*3-u
    r+=[vert(a,xe,ys,758,350),vert(a,xe,yn,222,350),vert(a,xe,yn,243,250),vert(b,xe,yn,1099,250),vert(b,xe,ys,1590,250),vert(b,-100.2,17.81,836,250),vert(b,-117.36,17.81,335,350)]
    S=np.c_[np.full(len(sh),xe),sh]; r+=list((project(S,a)*3-np.array([s[0] for s in SH])).ravel())+list((project(S,b)*3-np.array([s[1] for s in SH])).ravel())
    for c,R in ((a,RA),(b,RB)):
        for u,v in R: q=onx(u/3,v/3,c,-118.3); r.append((q[2]-(fl[0]+fl[1]*q[1]))*60)
    r+=[a[6]*3,b[6]*3,(a[2]-42.45)*8,(b[2]-42.45)*8,(xe+99.3)*8,(ys+6)*6,(yn-6.8)*6,(a[0]+122)*2,(b[0]+122)*2]
    return np.array(r)
x0=np.r_[-123,-9,42.3,-4,18,1, -123,-10,42.3,30,8,0, -99.3,-6,6.8, np.array([[3,47.9],[-.3,47.8],[1.3,47.9],[-2,47.8],[4.6,47.9],[-3.3,49.4],[6.8,49.4]]).ravel(), 43.75,.02]
s=least_squares(res,x0,loss='soft_l1',f_scale=4)
a,b,xe,ys,yn,sh,fl=unpack(s.x)
if __name__=='__main__':
    print(np.round(a,2),np.round(b,2),'earl',np.round([xe,ys,yn],2),'\n',np.round(sh,2).tolist(),np.round(fl,3)); print(np.round(res(s.x),1))
np.save('bun.npy',np.r_[a,b,xe,ys,yn])
