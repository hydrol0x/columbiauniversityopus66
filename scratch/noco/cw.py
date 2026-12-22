from cam import *
XW,YS=-117.95,139.4
def fit(n,C,g,pr):
    P=np.array([a for a,b in C],float); uv=np.array([(b[0]/4,b[1]/4) for a,b in C]); g=np.array(g,float); ix=[0,1,2,3,4,6]
    def cam(q): c=g.copy(); c[ix]=q[:6]; return c
    def f(q): p,_=pj(P,cam(q),[0,0]); return np.concatenate([(p-uv).ravel(),(cam(q)[:3]-np.array(pr))*np.array([.4,.15,1.5]),[cam(q)[6]*.3]])
    s=least_squares(f,g[ix],loss='soft_l1',f_scale=1.); c=cam(s.x); p,_=pj(P,c,[0,0]); print(n,c.round(2),(p*4-uv*4).round(0).tolist()); return list(map(float,c))
A=fit(2332,[((XW,YS,93.0),(1497,216)),((XW,YS,87.3),(1497,277)),((-110.85,YS,93.0),(1567,219)),((-110.85,YS,87.3),(1567,285)),((XW,YS,105.35),(1495,102)),((-115.2,142,109.3),(1513,69.5)),((-101.2,142,109.3),(1652,88)),((XW,YS,53.2),(1498,680))],[-158,28,42.6,20,10,55.5,0],[-158,28,42.6])
B=fit(2348,[((XW,YS,93.0),(1157,538)),((XW,YS,87.3),(1157,596)),((-110.85,YS,93.0),(1217,548)),((-110.85,YS,87.3),(1216,604)),((-110.85,YS,98.7),(1218,492)),((XW,YS,53.2),(1148,998))],[-158,40,42.6,25,10,55.5,0],[-158.5,40,42.6])
json.dump({'2332':A,'2348':B},open('cw.json','w'))
