import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground')
from df import *
import math
from scipy.optimize import least_squares
k=1920/1817
def cc(cx,cy,w): h=w*.5625; return lambda a,b:(cx-w/2+a*k*w/960,cy-h/2+b*k*w/960)
def az(f,s,u): c,d=dray(f,s,*u); return math.degrees(math.atan2(d[1],d[0])),math.degrees(math.atan2(d[2],math.hypot(d[0],d[1])))
w=lambda a:(a+180)%360-180
def solve(R):
    r=least_squares(lambda q:[w(math.degrees(math.atan2(y-q[1],x-q[0]))+q[2]-a) for (x,y),a in R],[-42,-4,0]); print('cam',r.x.round(2),'cost %.4f'%r.cost); return r.x
a=cc(700,1700,1000); b=cc(2300,1720,900); f='feb21'
S1=(-57.27,-5.06); S2=(-57.27,-3.61); N1=(-57.27,4.29); N2=(-57.27,5.74)
q=solve([(S1,az(f,'392',a(246,345))[0]),(S2,az(f,'392',a(520,345))[0]),(N1,az(f,'392',b(1350-908,283))[0]),(N2,az(f,'392',b(1566-908,283))[0])])
e=az(f,'392',a(383,345))[1]; z=46.05+math.hypot(-57.27-q[0],-4.3-q[1])*math.tan(math.radians(-e)); e2=az(f,'392',b(1458-908,283))[1]; z2=46.05+math.hypot(-57.27-q[0],5-q[1])*math.tan(math.radians(-e2)); print('z',z,z2)
L=az(f,'392',b(948-908,250)); R=az(f,'392',b(1385-908,250)); F=az(f,'392',b(1160-908,262)); K=az(f,'392',b(1160-908,205)); print(L,R,F,K)
m=(L[0]+R[0])/2-q[2]; print('az',m,'width',L[0]-R[0],'at x -49.3 y',q[1]+(-49.3-q[0])*math.tan(math.radians(m)),'at x -51 y',q[1]+(-51-q[0])*math.tan(math.radians(m)))
c=cc(1500,1650,1000); g=lambda x,y:az(f,'386',c(x-908,y-511))
q2=solve([(N1,g(1413,715)[0]),(N2,g(1583,715)[0]),((-57.9,6.4),g(1622,750)[0])])
L=g(1243,745);R=g(1597,755); m=(L[0]+R[0])/2-q2[2]; print('386 az',m,'w',L[0]-R[0],'at x -49.3 y',q2[1]+(-49.3-q2[0])*math.tan(math.radians(m)),'at -51',q2[1]+(-51-q2[0])*math.tan(math.radians(m)))
print('--- triangulated with own cameras')
def cam3(R,El):
    f=lambda q:np.concatenate([[w(math.degrees(math.atan2(y-q[1],x-q[0]))+q[2]-a)*8 for (x,y),a in R],[(q[3]+math.hypot(x-q[0],y-q[1])*math.tan(math.radians(e))-z)*30 for (x,y),z,e in El]])
    r=least_squares(f,[-42,-4,0,47.8]); print('cam',r.x.round(2),'cost %.4f'%r.cost); return r.x
