# solves drone frames from hand guesses (uses filmcam / video_match on the rented machine)
import sys,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import filmcam as fc; v=fc.v
G=json.load(open(S+'avcourt/guess.json')); out=S+'avcourt/dposes.json'
import os; P=json.load(open(out)) if os.path.exists(out) else {}
e=v.Engine('/tmp/avd%d'%os.getpid())
for k,g in G.items():
    f,s=k.split(':'); fov=fc.lens(f)[0]; r=fc.solve(e,fc.flat(f,int(s)),[],g+[0]*(7-len(g)) if len(g)<7 else g,fov,True,4); print(k,r,flush=True)
    if r: P[k]=r
e.close(); json.dump(P,open(out,'w'))
