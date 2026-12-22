import sys,os,cv2,numpy as np,math; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path[:0]=[S,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a12f263c90ebab3c6/tools']
sys.argv=['film.py']+sys.argv[1:]; import film as F; v=F.v
def views(p,n=5,rmax=26,films=('tour',)):
    out=[]
    for f in films:
        for s,c in F.poses(f).items():
            if c is None: continue
            F.lens(f); F.size(3840,2160); uv,d=v.project(np.array([p]),c); d=float(d[0]); u,w=uv[0]
            if d<2 or d>rmax or not(200<u<3640 and 100<w<2060): continue
            out.append((d,math.degrees(math.atan2(c[1]-p[1],c[0]-p[0])),f,s,u,w,c))
    out.sort(key=lambda t:t[0]); got=[]
    for o in out:
        if all(abs((o[1]-g[1]+180)%360-180)>28 for g in got): got.append(o)
        if len(got)==n: break
    return got
if __name__=='__main__':
    T=[tuple(map(float,l.split()[1:3])) for l in open(S+'texbarkr/planes.txt')]; rows=[]
    for x,y in T:
        row=[]
        for d,az,f,s,u,w,c in views((x,y,50.3)):
            i=F.film(f,s); k=v.focal(c[5])/d; h=int(2.9*k); q=cv2.copyMakeBorder(i,h,h,h,h,cv2.BORDER_CONSTANT); q=q[int(w):int(w)+2*h,int(u)+h//2:int(u)+h//2+h]; q=cv2.resize(q,(260,520),interpolation=cv2.INTER_AREA); cv2.putText(q,f'{s} az{az:.0f} {d:.0f}m',(4,16),0,.5,(0,255,255),1); row.append(q)
        while len(row)<5: row.append(np.zeros((520,260,3),np.uint8))
        r=np.hstack(row); cv2.putText(r,f'{x} {y}',(4,40),0,.6,(0,0,255),2); rows.append(r)
    for k in range(0,len(rows),4):
        R=rows[k:k+4]; R+= [R[0]*0]*(4-len(R)) if len(R)<4 else []; cv2.imwrite(S+f'texbarkr/tr{k//4}.jpg',np.vstack([np.hstack(R[:2]),np.hstack(R[2:])]))
