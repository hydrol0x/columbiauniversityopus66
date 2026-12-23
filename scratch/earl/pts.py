# where key points of the model fall in frame 2264, against the edges read off the film
from hs import *
import json
P=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2b45d180dbc53719/poses_mine.json')); c=P['2264']
XC,YC=-86.5,.4; x=XC-12.72
Q={'win1 lintel L':((x,YC+4.16,53.4),(97,141)),'cwin R':((x+.4,YC-.82,53.2),(173,143)),'win3 L':((x+.4,YC-2.6,53.2),(188,144)),'win3 R':((x+.4,YC-3.72,53.2),(217,143)),'sill up L1':((x,YC+4.16,55.0),(101,120)),'lintel':((x,YC+3.9,58.3),(125,81)),'gable top':((XC-12.57-.58,YC,60.64+6.94*.378),(173,26)),'cornice N':((XC-13.15,YC+6.94,60.6),(79,49)),'cornice S':((XC-13.15,YC-6.94,60.6),(256,58)),'door L':((XC-12.64,YC+.82,47.6),(133,215)),'door R':((XC-12.64,YC-.82,47.6),(153,215)),'corner S':((XC-12.57,YC-6.36,52.5),(250,150)),'corner N':((XC-12.57,YC+6.36,50.8),(63,170))}
E=[]
for n,(p,uv) in Q.items(): q=project([p],c)[0]; e=np.hypot(q[0]-uv[0],q[1]-uv[1]); E.append(e); print('%-14s model %.0f %.0f  film %d %d  off %.1f px'%(n,q[0],q[1],*uv,e))
print('median %.1f px of 640'%np.median(E))
from scipy.optimize import least_squares
pp=[v[0] for v in Q.values()]; uv=np.array([v[1] for v in Q.values()],float)
def f(q): cc=[q[0],q[1],q[2],q[3],q[4],55.5,q[5]]; return np.concatenate([(np.array(project(pp,cc))[:,:2]-uv).ravel(), (np.array(q[2])-c[2])[None]*4 if False else np.array([(q[2]-c[2])*4])])
r=least_squares(f,[c[0],c[1],c[2],c[3],c[4],c[6]],loss='soft_l1'); d=f(r.x)[:-1].reshape(-1,2); e=np.hypot(*d.T); print('refit camera',np.round(r.x,2)); [print('%-14s %.1f'%(n,v)) for n,v in zip(Q,e)]; print('median %.1f px'%np.median(e))
