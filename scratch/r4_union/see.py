import json,sys,math
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
P=tuple(map(float,sys.argv[1:4])); N=int(sys.argv[4]) if len(sys.argv)>4 else 12
def proj(p,P,W=3840,H=2160):
    x,y,z,yaw,pit,fov,rol=p; a=math.radians(yaw); b=math.radians(pit)
    f=(math.cos(a)*math.cos(b) if 0 else None)
    # yaw 0 = +Y?, determined below
    fx,fy=YA(a); F=(fx*math.cos(b),fy*math.cos(b),math.sin(b)); R=(fy,-fx,0); U=(R[1]*F[2]-R[2]*F[1],R[2]*F[0]-R[0]*F[2],R[0]*F[1]-R[1]*F[0])
    d=(P[0]-x,P[1]-y,P[2]-z); D=sum(i*j for i,j in zip(d,F)); r=sum(i*j for i,j in zip(d,R)); u=sum(i*j for i,j in zip(d,U))
    if D<=1: return None
    k=H/2/math.tan(math.radians(fov/2)); return W/2+k*r/D,H/2-k*u/D,k/D,D
YA=lambda a:(math.cos(a),math.sin(a))
if __name__=='__main__':
    for f in ['drone1','drone2','kid','feb21','oct23','tour']:
        try: d=json.load(open(S+f+'.poses.json'))
        except Exception: continue
        o=[]
        for s,p in d.items():
            q=proj(p,P)
            if q and 0<q[0]<3840 and 0<q[1]<2160: o.append((q[2],s,q))
        o.sort(reverse=True); print(f,len(o),' | '.join(f"{s}:{q[0]:.0f},{q[1]:.0f} {q[2]:.0f}px/m d{q[3]:.0f}" for _,s,q in o[:N]))
