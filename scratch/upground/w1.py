import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground')
from df import *
def hit(f,s,U,V,z): c,d=dray(f,s,U,V); t=(z-c[2])/d[2]; return round(c[0]+d[0]*t,2),round(c[1]+d[1]*t,2)
def cc(cx,cy,w): h=w*.5625; return lambda a,b:(cx-w/2+a*w/960,cy-h/2+b*w/960)
k=1920/1817
for s in ('386','388','390','392'): print(s,np.round(cam('feb21',s),2))
a=cc(2680,2000,800); q=lambda f,p,z:hit('feb21','388',*f(p[0]*k,p[1]*k),z)
for n,p,z in [('well rim L',(187,335),46.85),('well rim R',(690,350),46.85),('rim front',(440,360),46.85),('sign post base',(476,285),46.9),('low block front corner',(525,350),46.0),('low block R bottom',(778,378),46.0),('plinth step R',(858,415),46.0)]: print(n,q(a,p,z))
b=cc(3100,1880,1100); q=lambda f,p,z:hit('feb21','390',*f(p[0]*k,p[1]*k),z)
B=lambda x,y:(x-908,y)
for n,p,z in [('390 well L',B(928,430),46.85),('well R',B(1308,440),46.85),('bench L',B(1412,430),46.45),('bench R',B(1795,425),46.45),('bench leg L',B(1490,483),46.0),('lant base',B(1560,255),46.9)]: print(n,q(b,p,z))
print('---')
import math
def az(f,s,U,V): c,d=dray(f,s,U,V); return round(math.degrees(math.atan2(d[1],d[0])),2),round(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),2)
c3=cc(3180,1720,640)
for n,p in [('lantern top',(445,45)),('roof L',(347,205)),('roof R',(570,205)),('body L',(410,240)),('body R',(530,240)),('base',(470,350)),('hedge top L',(140,370)),('hedge top R',(690,370)),('hedge bot',(400,445))]: print('388',n,az('feb21','388',*c3(p[0]*k,p[1]*k)))
c4=cc(600,1950,1100)
for n,p in [('S lantern roof R',(1197-908,600-511)),('S lantern body L',(1085-908,660-511)),('bush1 L',(1105-908,740-511)),('bush1 R',(1410-908,740-511)),('bush2 R',(1718-908,700-511)),('bench L',(1120-908,965-511)),('bench R',(1575-908,935-511)),('S block R bottom',(1690-908,960-511))]: print('388',n,az('feb21','388',*c4(p[0]*k,p[1]*k)))
for n,p in [('N block front edge bottom',(525,368)),('N block R',(778,378))]: print(n,az('feb21','388',*a(p[0]*k,p[1]*k)))
up=np.load('/tmp/claude-0/s/948675706019/scratchpad/upground/up.npy')[:,:3]
for x in np.arange(-72,-56,1.0):
    print(x,[ (lambda m: '%.1f'%(np.percentile(up[m,2],97)-46) if m.sum()>3 else '  .')((abs(up[:,0]-x)<.5)&(abs(up[:,1]-y)<.5)) for y in np.arange(-14,16,1.0)])
for n,p in [('well rim L',(187,335)),('well rim R',(690,350)),('rim front',(440,360)),('rim back',(440,292)),('face div',(422,480))]: print('388',n,az('feb21','388',*a(p[0]*k,p[1]*k)))
