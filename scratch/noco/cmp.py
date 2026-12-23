# cmp.py NAME... : footage still over render at fitted cameras, or a plain render for the free views
import sys,json,os,cv2,numpy as np; W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a938e2baeba3cbbba'; sys.path.insert(0,W+'/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/noco/'; U=S+'../pupin/'
P={}; pc=json.load(open(U+'cams.json'))
for n in ('504','524','526'): P[n]=json.load(open(S+'c%s.json'%n))[0]
P['509']=pc['509']; P['522']=pc['522']; P.update(json.load(open(S+'cw.json')))
Q={}
def look(n,p,q,f=65): d=np.array(q,float)-p; Q[n]=[*map(float,p),float(np.degrees(np.arctan2(d[1],d[0]))),float(np.degrees(np.arctan2(d[2],np.hypot(d[0],d[1])))),f,0]
look('bway',(-137,142,40.2),(-118,172,49)); look('corner',(-131,210,38.1),(-112,194,46),75); look('lobby',(-84,158,48.7),(-98,168,52),75); look('yard',(-72,118,48.9),(-100,142,64),70); look('air',(-20,60,150),(-108,170,80),50); look('airw',(-190,260,130),(-108,170,75),50); look('gap',(-90,225,38.2),(-95,190,55),75); look('in',(-126,196,38.2),(-112,192,40),75); look('far',(-160,120,42),(-112,175,72),70)
v.W,v.H=int(os.environ.get('RW',1280)),int(os.environ.get('RH',720)); eng=v.Engine(S+'vm%d'%os.getpid(),tex=512,frames=8)
for n in sys.argv[1:]:
    cam=P.get(n) or Q[n]; r=eng.shot('s',cam).rgb
    f=[x for x in (S+'sr%s.png'%n,U+'sr%s.png'%n) if os.path.exists(x)]
    if n in P and f: a=cv2.resize(cv2.imread(f[0]),(v.W,v.H),interpolation=cv2.INTER_AREA); u=v.undistort(a,v.FOV,v.K1); cv2.imwrite(S+'c_%s.png'%n,np.vstack([u,r]))
    else: cv2.imwrite(S+'c_%s.png'%n,r)
eng.close()
