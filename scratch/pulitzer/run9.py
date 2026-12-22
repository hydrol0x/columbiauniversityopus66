import sys; sys.path.insert(0,'.')
from run7 import *
xm=-86.43; ys=-136.97; D=-136.85
def add(s,n,uv,P): pts.append((s,n,uv,P))
zd=lambda U:U['zd']; zl=lambda U:47.46
xw=lambda U:2*xm-U['xc']
for s,L in {1922:dict(pw=(101,153),pwb=(83,201),pe=(608,143),d1w=(146,214),d1e=(216,213),d3w=(479,209),d3e=(556,208)),1924:dict(pw=(38,257),pe=(561,274),d1w=(80,330),d1e=(166,333),d3w=(448,343),d3e=(530,344))}.items():
    add(s,'pod W',L['pw'],[xw,yo,zl]); add(s,'pod E',L['pe'],[xcf,yo,zl])
    if 'pwb' in L: add(s,'pod W zb',L['pwb'],[xw,yo,zb])
    for n,x in (('d1w',lambda U:xm-U['ds']-1.05),('d1e',lambda U:xm-U['ds']+1.05),('d3w',lambda U:xm+U['ds']-1.05),('d3e',lambda U:xm+U['ds']+1.05)): add(s,n,L[n],[x,yo,zd])
zs=54.77
add(1922,'s5w',(96,37),[-97.38,ys,zs]); add(1922,'s5e',(139,34),[-95.62,ys,zs]); add(1922,'s9w',(554,18),[-77.18,ys,zs]); add(1922,'s9e',(600,17),[-75.42,ys,zs]); add(1922,'s4w',(12,43),[-101.68,ys,zs]); add(1922,'s4e',(52,41),[-99.92,ys,zs])
add(1924,'s5w',(72,139),[-97.38,ys,zs]); add(1924,'s5e',(117,141),[-95.62,ys,zs]); add(1924,'s9w',(500,161),[-77.18,ys,zs]); add(1924,'s9e',(540,163.5),[-75.42,ys,zs]); add(1924,'s10w',(571,165),[-72.88,ys,zs]); add(1924,'s10e',(620,169),[-71.12,ys,zs])
add(1924,'belt W',(None,80),[-98,-137.26,60.0]); add(1924,'belt E',(None,102),[-76.3,-137.26,60.0])
# drop the old door picks
pts[:]=[p for p in pts if p[1] not in('d1','d2','d3') or p[0]!=1904]
add(1904,'D3e',(450,64),[lambda U:xm+U['ds']+1.05,yo,zd]); add(1904,'D2e',(349.5,122),[xm+1.05,yo,zd]); add(1904,'D1e',(304,143),[lambda U:xm-U['ds']+1.05,yo,zd])
ya=lambda U:U['ya']; c4=lambda U:U['c4']; c1=lambda U:2*xm-U['c4']; c2=lambda U:xm-U['c3h']; c3=lambda U:xm+U['c3h']
def col(s,n,ua,ub,v,x): k='z_%d_%s'%(s,n); un[k]=(54,20); add(s,n,((ua+ub)/2,v),[x,ya,lambda U,k=k:U[k]])
col(1922,'c1',135,172,100,c1); col(1922,'c2',257,291,100,c2); col(1922,'c4',507,545,100,c4); col(1924,'c1',100,137,200,c1); col(1924,'c2',230.5,262,200,c2); col(1924,'c3',349,372,100,c3); col(1924,'c4',457,484,200,c4); col(1900,'c4',431,468,15,c4); col(1896,'c4',268,291,60,c4)
cams[1922]=[-86.0,-148.5,42.2,90,25,0]; cams[1924]=[-86.6,-148.05,42.24,86.8,43.9,-.5]
un.update(ds=(4.5,.3),ya=(-137.8,.5),c4=(-79.8,.3),c3h=(2.2,.2))
if __name__=='__main__':
    C,U=bundle(cams,pts,un,show=2.0)
    from addpose import add as ap
    for s,c in C.items(): ap(s,c)
