import numpy as np, cal0 as cal
from scipy.optimize import least_squares
p=np.load('cam.npy')[:7]
def cornerN(uv): return least_squares(lambda v: (cal.proj([[149.15-v[0],19.75+v[0],v[1]]],p)[0]-uv),[.8,66]).x
def cornerS(uv): return least_squares(lambda v: (cal.proj([[149.15-v[0],-10.4-v[0],v[1]]],p)[0]-uv),[.8,66]).x
for n,uv in dict(tiletop=(357,425),gutterbot=(358,462),coronabot=(360,482),modbot=(368,560),frz=(368,562),arch=(370,585),attictop=(371,592),band=(365,725)).items(): print('N',n,np.round(cornerN(uv),2))
for n,uv in dict(tiletip=(1640,1182),cor=(1624,1205),soff=(1590,1228),band=(1610,1352),bandmid=(1687,1820),low=(1740,2215)).items(): print('S',n,np.round(cornerS(uv),2))
# x-plane solving: point at known y offset? balcony corners: unknown (d) with symmetric assumption
def onplane(uv,d):   # s,z of a pixel on the plane at distance d in front of the wall
    f=lambda v: (cal.proj([[149.15-d,19.75-v[0],v[1]]],p)[0]-uv)
    return least_squares(f,[10,50]).x
if __name__=='__main__':
    pass
