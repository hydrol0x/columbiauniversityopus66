import sys; sys.path.insert(0,'.')
from eave import *
def at_z(s,u,v,z): p,d=ray(s,u,v); return p+d*(z-p[2])/d[2]
def at_x(s,u,v,x): p,d=ray(s,u,v); return p+d*(x-p[0])/d[0]
def show(s,y,L):
    print(s,'y',y)
    for n,u,v in L: p=at_y(s,u,v,y); print('  %-24s x %.2f (u %.2f) z %.2f'%(n,p[0],p[0]+117.73,p[2]))
if __name__=='__main__':
    show(1904,-138.67,(('frame outer E top',455,45),('frame outer E bot',467,270),('open E top',450,64.5),('open E mid',453,150),('open E bot',456,265),('open W top (front arris?)',393,97),('open W arris mid',397,200),('dark edge W top',403,97),('frame outer W top',382,91),('W mid',384,200),('lant bracket W',505,138),('bracket top',505,137),('bracket bot',505,158),('d2 frame E top',359,110),('d2 open E',349.5,122),('d2 open W',328,137),('d2 frame W',321,140),('canopy E end?',360,78),('d1 open E',304,143),('d1 open W',287,152),('last joint',556,235),('corner foot',557,262),('foot@480',480,270)))
    show(1896,-137.05,(('foot',330,269),('foot',370,283),('foot 440',440,303),('last joint',440,257),('last joint-1',440,241.5)))
    show(1886,-137.05,(('foot',360,227.5),('foot',440,253),('foot',540,279)))
