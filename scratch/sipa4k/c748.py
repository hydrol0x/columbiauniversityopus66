import json,sys,numpy as np, pn
from ba import ray,raw
P=np.load('x3.npy')
A='''754.5,341 998,729
760.5,123.5 1030,156
782.5,157 1085.6,228
781.5,197 1081,355
828,190 1224,328
827.5,231 1220,461
884.5,237.5 1381,475
884.5,274 1378,581
781,235 1074,453
777.5,361 1053,787
776.5,435 1040.6,1000
884,414 1355,944
922,267 1476,561
1117,387 2003,888
1146,436 2105,1035'''
X=[];uv=[]
for l in A.split('\n'):
    a,b=l.split(); u,v=map(float,a.split(',')); X.append(P[int(round(v)),int(round(u))]); uv.append(tuple(map(float,b.split(','))))
L=[(1000,1339),(1500,1317),(1900,1306),(2500,1300)]     # top of the fascia: y = -71.2, z = 48.39
def pri(c):
    e=[(c[2]-44.55)*8*2]
    for u,v in L:
        d=ray(c,*raw(u,v)); t=(-71.2-c[1])/d[1]; e.append((c[2]+t*d[2]-48.41)*60)
    return e
if __name__=='__main__':
    print(np.round(X,2).tolist())
    for fr in ((0,1,2,3,4,6),(0,1,2,3,4,5,6)):
        for fov in (38.3,42):
            c,R=pn.fit(X,uv,[141,-98,44.6,113,8,fov,0],fr,4,pri); print(c.round(3).tolist(),np.sqrt((R**2).mean()).round(1),np.round(pri(c),1).tolist(),R.round(0).tolist())
    B=json.load(open('ba.json')); B['c']['oct23:748']=c.tolist(); json.dump(B,open('ba.json','w'))
