import sys; AA=sys.argv[1:]; sys.argv=['x']
import cmp; from cmp import *
S={'362':[('brick 2nd fl',340,196,370,206),('brick S',440,205,475,212),('brick bay',325,196,350,204),('col3',359,200,365,260),('col3 low',358,240,366,262),('frieze',385,136,405,141),('upper pier',262,100,272,115),('win up',285,95,300,105),('win gnd dark',452,245,460,270),('copper',330,64,360,68),('sky',240,20,280,50),('plinth',440,282,480,288),('lunette C',330,225,345,232),('lunette N',285,222,295,232)],
'750':[('brick',360,20,400,30),('brick panel',400,140,430,180),('pier',500,60,560,200),('plinth',400,222,560,236),('lintel',345,102,362,108),('win amber',350,130,366,180),('win dark',307,130,315,160),('paving',150,280,300,330)],
'338':[('brick',220,130,300,140),('brick up',225,80,255,110),('pier',328,60,350,120),('col',70,120,85,220),('upper pier',118,5,130,35),('win3',273,65,290,80),('plinth',180,250,330,257)],
'844':[('brick',330,85,350,95),('pier',255,90,268,200),('win up',378,30,392,60),('win gnd',205,135,212,175),('door glass',330,140,335,155),('paving',330,250,420,300)]}
def med(im,b,k): x=im[int(b[1]*k):int(b[3]*k),int(b[0]*k):int(b[2]*k)].reshape(-1,3); return np.median(x,0)[::-1]
for s in AA[1:]:
    p=pair(AA[0],s); w=p.shape[1]//2; v,r=p[:,:w],p[:,w:]
    for b in S[s]: a,c=med(v,b[1:],1.5),med(r,b[1:],1.5); print(s,'%-14s'%b[0],a.astype(int),c.astype(int),'  lin ratio',np.round(((a+1)/(c+1))**2.2,2))
