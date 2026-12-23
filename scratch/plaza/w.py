import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/plaza'); import tr, numpy as np, film as F, video_match as v
def ray(view,u,w,z):
    f,s=F.view(view); F.size(3840,2160); c=F.cam(f,s); B=v.basis(c[3],c[4],c[6]); fo=v.focal(c[5]); d=np.array([(u-v.W/2)/fo,(w-v.H/2)/fo,1])@B; t=(z-c[2])/d[2]; return np.round(np.array(c[:3])+d*t,2)
for a in (('tour:194',1665,1480,42.0),('tour:158',430,1970,41.5),('tour:158',800,1900,41.5)): print(a,ray(*a))
