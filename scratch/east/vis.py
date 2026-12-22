import sys,os,json,re,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,os.getcwd()+'/tools'); import video_match as v
LENS=json.load(open(S+'refvid/lens.json')); v.W,v.H=3840,2160
B={}
for l in open(S+'buildings.txt'):
    m=re.search(r'^(\d+)\s+x (-?[\d.]+)\.\.(-?[\d.]+)\s+y (-?[\d.]+)\.\.(-?[\d.]+)\s+z (-?\d+\.?\d*)\.\.(-?\d+\.?\d*)',l)
    if m: B[m.group(1)]=[float(q) for q in m.groups()[1:]]
def vis(name,box,films=('drone1','drone2','tour','kid','feb21'),n=6,minfrac=.02):
    x0,x1,y0,y1,z0,z1=box; rows=[]
    pts=np.array([[x,y,z] for x in np.linspace(x0,x1,5) for y in np.linspace(y0,y1,5) for z in (z0+(z1-z0)*.6,z1)])
    for f in films:
        P=json.load(open(S+f'refvid/{f}.poses.json')); v.FOV,v.K1,v.K2=LENS[f]
        for s,c in P.items():
            uv,d=v.project(pts,c); d=np.array(d); uv=np.array(uv); k=(d>1)&(uv[:,0]>0)&(uv[:,0]<3840)&(uv[:,1]>0)&(uv[:,1]<2160)
            if k.mean()<.3: continue
            r=np.median(np.linalg.norm(pts[k]-np.array(c[:3]),axis=1)); rows.append((v.focal(c[5])/r*(k.mean()),f,s,k.mean(),v.focal(c[5])/r,r,uv[k].mean(0),c))
    rows.sort(key=lambda t:-t[0]); print('==',name); seen=[]
    for r in rows:
        if any(q[0]==r[1] and abs(q[1]-int(r[2]))<6 for q in seen): continue
        seen.append((r[1],int(r[2]))); print(f'  {r[1]}:{r[2]} vis {r[3]:.2f} {r[4]:.0f} px/m {r[5]:.0f} m at {r[6][0]:.0f} {r[6][1]:.0f} cam {[round(q) for q in r[7][:5]]}')
        if len(seen)>=n: break
if __name__=='__main__':
    for b in sys.argv[1:]: vis(b,B[b],('drone1','drone2'))
