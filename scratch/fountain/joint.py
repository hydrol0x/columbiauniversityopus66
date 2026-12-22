import sys,json,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/fountain'); import fit as t
from scipy.optimize import brentq
cam=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/fountain/cams.json')); c=np.array(t.C['W'])
def ray(k,uv): cc=cam[k]; uv=np.array(uv,float); d=np.concatenate([(uv-[1920,1080])/t.v.focal(cc[5]),np.ones((len(uv),1))],1)@t.v.basis(cc[3],cc[4],cc[6]); return np.array(cc[:3]),d
def rz(k,uv,th):
    o,d=ray(k,uv); n=np.array([-np.sin(th),np.cos(th)]); s=((c-o[:2])@n)/(d[:,:2]@n); p=o+d*s[:,None]; return np.stack([(p[:,:2]-c)@[np.cos(th),np.sin(th)],p[:,2]-t.Z0],1)
A={('tour:206','FR'):[(1952,1490),(1963,1493),(1975,1500),(1985,1512),(1991,1525),(1996,1540),(1999,1546),(1975,1570),(1968,1580),(1968,1590),(1964,1610),(1963,1640),(1964,1660),(1968,1690),(1971,1702)],
('tour:206','BR'):[(1985,1402),(1965,1420),(1945,1442),(1930,1462),(1917,1480),(1908,1492)],
('tour:208','BR'):[(1499,1496),(1485,1501),(1470,1509),(1455,1522),(1440,1538),(1425,1555),(1410,1577),(1395,1600),(1380,1622),(1365,1642),(1350,1661),(1335,1678),(1320,1691),(1305,1700),(1290,1707)],
('tour:208','FR'):[(1403,1791),(1420,1789),(1440,1791),(1455,1796),(1470,1804),(1482,1815),(1492,1828),(1500,1845),(1507,1870),(1509,1890),(1506,1910),(1500,1930),(1465,1965),(1458,1985),(1456,2010),(1456,2040),(1458,2080),(1460,2105)]}
if __name__=='__main__':
    for (k,j),uv in A.items():
        print(k,j)
        for deg in map(float,sys.argv[1:] or [0]):
            pass
        best=[]
        for deg in np.arange(-90,120,1.):
            p=rz(k,uv,np.radians(deg)); 
            if j=='FR': e=abs(p[:,0].max()-2.6) if p[:,0].min()>1 and p[:,0].max()<4 else 9
            else: e=abs(p[0,0]-2.45) if 0<p[:,0].min() and p[:,0].max()<4 else 9
            best.append((e,deg))
        for e,deg in sorted(best)[:3]: print('  th',deg,'e',round(e,3)); 
        deg=min(best)[1]; print(np.round(rz(k,uv,np.radians(deg)),3).tolist())
