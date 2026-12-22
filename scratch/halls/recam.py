import sys,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import filmcam as fc, video_match as v
O=S+'halls/mypose.json'
try: M=json.load(open(O))
except: M={}
P={int(k):w for k,w in json.load(open(S+'refvid/tour.poses.json')).items()}; F={int(k) for k in json.load(open(S+'refvid/tour.fit.json'))}
F|={int(k) for k in M}; P.update({int(k):w for k,w in M.items()})
v.W,v.H=640,360; e=v.Engine('/tmp/recam_h'); fov=fc.lens('tour')[0]
for a in sys.argv[1:]:
    s=int(a); nb=sorted((k for k in P if k in F and k!=s),key=lambda k:abs(k-s))[:3]; nb=[n for n in nb if abs(n-s)<=10]
    r=fc.solve(e,fc.flat('tour',s),[(fc.flat('tour',n),P[n]) for n in nb],P.get(s,P[nb[0]]),fov,rounds=4,pre=v.light(str(s)))
    print(s,'old',P.get(s),'new',r,'from',nb,flush=True)
    if r and r['fit'][0]>=60: M[str(s)]=r['cam']; P[s]=r['cam']; F.add(s)
e.close(); json.dump(M,open(O,'w'))
