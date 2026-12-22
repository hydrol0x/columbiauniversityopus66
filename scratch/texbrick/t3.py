from t2 import *
T={2:(1/ .4225 if 0 else None,)}
import re
w=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a02f4b2ac68d92adf/src/world.cpp').read()
def row(n): m=re.search(r'\{'+n+r', ([\d.]+)f, [\d.-]+f?, 0, 1f?, ([\d.]+)f, ([\d.]+)f, ([\d.]+)f',w); return tuple(map(float,m.groups()))
for l,n in ((2,'M_BRICK_BUFF'),(3,'M_BRICK_MIXED')):
    r=row(n); print(n,r)
    for d in ('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a02f4b2ac68d92adf/assets/textures','tx'):
        s=Sheet(d,l); a=wall(s,r[0],(11,336),r[1:],.0008,.75,.5,hook=wear(.5) if d=='tx' else None,tone=0 if d=='tx' else .26); b=wall(s,r[0],(11,336),r[1:],.006,4,3,hook=wear(.5) if d=='tx' else None,tone=0 if d=='tx' else .26); cv2.imwrite(f'z{l}_{"new" if d=="tx" else "old"}.jpg',np.hstack([cv2.resize(show(x,.25 if l==2 else .12),(900,600)) for x in (a,b)]))
