from view import *
from scipy.optimize import least_squares
B='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6941bf3fdf92151/assets/bake/'
px,l=sky2(B+'sky_clear.pak')
import re
for ln in open('film.txt'):
    n,p,*c=ln.split()
    if p!='clear': continue
    cam=[float(x) for x in c]; im=cv2.resize(cv2.imread(f'after/{n}.jpg'),(640,360),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(float); d,uv=dirs(cam); m=np.zeros((360,640),bool); m[2:70]=True; m&=(im[...,2]>im[...,0]+25)
    L=lookup(px,d)[m]; e=min((np.abs(post(L[::9],2.**e,'clear',uv[m][::9])-im[m][::9]).mean(),e) for e in np.arange(-5,4,.05)); ev=e[1]
    print(n,'ev %.2f err %.1f'%(ev,e[0]),'radiance',np.median(L,0).round(2))
    for t in ([72,142,238],[95,172,254],[130,212,255],[160,243,255]):
        s=least_squares(lambda q:(post(np.exp(q)[None],2.**ev,'clear')[0]-t)/10,np.log([1.,2.,5.])); print('   film',t,'needs',np.exp(s.x).round(2),'gives',post(np.exp(s.x)[None],2.**ev,'clear')[0].round())
