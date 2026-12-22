"""wp.py VIEW PLANE U,V [U,V ...]: where pixel rays meet a vertical plane. PLANE x=98.41 | y=-136.82 | z=39.8 ; prints (x,y,z)"""
import sys,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, video_match as v
MP=json.load(open(S+'halls/mypose.json')); f,s=F.view(sys.argv[1]); P={**F.poses(f),**(MP if f=='tour' else {})}; c=P[s]; F.size(3840,2160); B=v.basis(c[3],c[4],c[6]); fo=v.focal(c[5]); ax,val=sys.argv[2].split('='); ax='xyz'.index(ax); val=float(val)
for a in sys.argv[3:]:
    u,w=map(float,a.split(',')); r=np.array([(u-1920)/fo,(w-1080)/fo,1])@B; t=(val-c[ax])/r[ax]; p=np.array(c[:3])+r*t; print(a,'->',p.round(3),'range %.1f'%np.linalg.norm(r*t))
