from gp import *
s=1080
P=lambda n,u,v,z=ZD: print(n,G(s,u,v,z))
for n,u,v in [('bedE near',268,712),('bedE mid',436,612),('bedE far',560,535)]: P(n,u,v)
for n,u,v in [('P1 corner',1195,703),('P1 right',1536,838),('P1 mid',1350,765)]: P(n,u,v)
c=G(s,1195,703); print('P1 h',up(s,c,1203,624))
for n,u,v in [('P2 L',900,600),('P2 corner',1017,640),('P2 R',1300,612),('P3 L',818,572),('P3 corner',840,578),('P3 R',910,574)]: P(n,u,v)
c=G(s,1017,640); print('P2 h',up(s,c,1015,578))
# columnar evergreens assume on y? 
for n,u,v in [('grey line L',540,530),('grey line R',815,530)]: P(n,u,v)
# law ground floor concrete wall top/bottom on plane x=? 
for x in (156,157,158,159,160): print(x, VX(s,1240,462,x), VX(s,1330,455,x),VX(s,1330,540,x), VX(s,1140,470,x),VX(s,1140,530,x))
# fin bottoms at x=161.3
for x in (159.5,160.5,161.5,162.5): print(x,[VX(s,u,v,x).tolist()[1:] for u,v in [(1480,228),(1400,258),(1330,275),(1270,297),(1215,313),(1165,326),(1125,338)]])
# law columns blue-grey (1385..1470 @440) (1145..1180@440) (1018..1030)
for x in (160.5,161.5,162.5,163.5): print(x,[VX(s,u,v,x).tolist()[1:] for u,v in [(1385,440),(1470,440),(1147,440),(1178,440),(1017,440),(1028,440)]])
# Casa S face y=-10.05
Y=-10.05
for n,u,v in [('W edge',572,300),('E edge',840,300),('string',700,425),('str2',700,213),('corn bottom',700,160),('corn top',700,125),('ridge',700,100),('belv',760,55)]: print(n,VY(s,u,v,Y))
for n,u0,v0,u1,v1 in [('smL',623,476,647,458),('smR',766,476,789,458),('bigL',623,404,651,349),('bigR',766,404,791,353),('arch',690,404,727,335),('w3L',624,289,651,241),('w3C',696,289,722,246),('w3R',766,295,792,249),('atL',626,207,651,176),('atC',697,208,722,179),('atR',767,214,791,184),('niche',694,520,727,460)]:
    a=VY(s,u0,v0,Y); b=VY(s,u1,v1,Y); print(n,'x',a[0],b[0],'z',a[2],b[2])
