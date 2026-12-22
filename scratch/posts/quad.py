import json,numpy as np,itertools
from scipy.optimize import least_squares
M=[(p['x'],p['y']) for p in json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c/assets/world/features.json'))['points'] if p['k']=='lamp' and 40<p['x']<100 and -230<p['y']<-150]
E=[(86.09,-200.0),(86.0,-182.36),(82.69,-210.65)]
OBS={'1510':((88.6,-193.4,-81),[(29.8,8.6),(8,15.4),(33.6,16.7)]),'1514':((89,-192,-150),[(-18.5,8.35),(-31.8,16),(-29.5,23.5),(0,20),(35,15)]),'1518':((90,-195,-160),[(-2,8.5),(-26.6,16),(-29.8,23.5),(1,22.5),(32.5,17.9)])}
for name,C in (('model only',M),('with lidar',M+E)):
    for s,(c0,o) in OBS.items():
        best=None
        for x0 in np.arange(82,96,2):
          for y0 in np.arange(-206,-184,2):
            for yaw0 in range(-240,-60,15):
                def pred(c): 
                    d=np.array(C)-c[:2]; a=np.radians(c[2]); f=d@[np.cos(a),np.sin(a)]; r=d@[np.sin(a),-np.cos(a)]; return f,r
                def assign(c):
                    f,r=pred(c); an=np.degrees(np.arctan2(r,f)); idx=[]; 
                    for a,D in o:
                        e=((an-a)/2.)**2+(np.log(np.maximum(f,.1)/D)/.1)**2; e[f<1]=1e9; e[idx]=1e9; idx.append(int(e.argmin()))
                    return idx
                c=np.array([x0,y0,yaw0],float); 
                for _ in range(4):
                    idx=assign(c)
                    def res(c):
                        f,r=pred(c); return np.concatenate([[(np.degrees(np.arctan2(r[i],f[i]))-a)/2.,np.log(max(f[i],.1)/D)/.1] for i,(a,D) in zip(idx,o)])
                    # small gauss-newton
                    J=np.array([(res(c+d)-res(c-d))/(2*abs(d).max()) for d in np.diag([.05,.05,.1])]).T; q=np.linalg.lstsq(J,-res(c),rcond=None)[0]; q=np.clip(q,-4,4); c=c+q
                e=(res(c)**2).sum()
                if best is None or e<best[0]: best=(e,c.round(1),[C[i] for i in idx])
        print(name,s,'cost %.1f'%best[0],best[1],best[2])
