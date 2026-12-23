# prof.py axis lo hi a b [step]: profile along axis (x|y) between a,b for the band lo..hi of the other: n ground, z, intensity, n .4-1.4 m, mean h
import sys; from lib import *; from scipy.ndimage import map_coordinates as mc
def load():
    q=np.load(S+'upground/up.npy'); Z=gridz(); return q,q[:,2]-mc(Z,[(q[:,1]-Y0)/ST-.5,(q[:,0]-X0)/ST-.5],order=1,mode='nearest')
if __name__=='__main__':
    ax=0 if sys.argv[1]=='x' else 1; lo,hi,a,b=map(float,sys.argv[2:6]); st=float(sys.argv[6]) if len(sys.argv)>6 else .2; q,h=load(); m=(q[:,1-ax]>lo)&(q[:,1-ax]<hi); q,h=q[m],h[m]
    for t in np.arange(a,b,st):
        k=(q[:,ax]>=t)&(q[:,ax]<t+st); g=k&(np.abs(h)<.16); v=k&(h>.35)&(h<1.5); print('%.2f  g %4d z %6.2f I %6.0f | v %4d h %.2f'%(t+st/2,g.sum(),np.median(q[g,2]) if g.any() else 0,np.median(q[g,5]) if g.any() else 0,v.sum(),np.percentile(h[v],80) if v.sum()>3 else 0))
