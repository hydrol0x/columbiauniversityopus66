import numpy as np
p=np.load('pupin/pts.npy')
def line(ax,lo,hi,a0,a1,st=.5,mn=70,q=(50,)):
    # profile along axis ax (0=x), other coord in lo..hi
    o=1-ax; m=(p[:,o]>lo)&(p[:,o]<hi)&(p[:,2]>mn); r=[]
    for t in np.arange(a0,a1,st):
        k=m&(p[:,ax]>=t)&(p[:,ax]<t+st); z=p[k,2]
        r.append('%.1f:%s'%(t+st/2,'-' if len(z)<2 else '/'.join('%.2f'%np.percentile(z,c) for c in q)))
    print('along','xy'[ax],lo,hi,' '.join(r))
print('main range N-S clear of dormers'); line(1,-73.5,-71.8,181,201); line(1,-80,-79,181,201); line(1,-54,-52.5,181,201)
print('W pav N-S'); line(1,-90.3,-86.3,178,201); line(1,-81.5,-78,178,190)
print('W end E-W'); line(0,189,190,-93,-70); line(0,191,192,-93,-70)
print('dormer S W pav'); line(1,-85,-83,178,192); line(0,180.3,181.3,-92,-75); line(0,181.5,182.5,-92,-75); line(0,183,184,-92,-71)
print('E'); line(0,190,191,-56,-32); line(0,186.5,188.5,-50,-32); line(0,180.3,181.3,-51,-33);line(0,181.5,182.5,-51,-33);line(0,183.5,184.5,-56,-33)
print('N dormers'); line(0,198.2,199.2,-92,-70); line(0,197,198,-92,-70); line(0,198.2,199.2,-56,-33)
print('W dormers'); line(1,-90.3,-89.3,178,201); line(1,-89.3,-88.3,178,201); print('E dormers'); line(1,-36.5,-35.5,178,201); line(1,-37.5,-36.5,178,201)
