# near.py X0 Y0 X1 Y1 Z: frames of the other films that look at a box (no occlusion test)
import sys,json,os,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'tools'); import video_match as v; v.W,v.H=3840,2160
L=json.load(open(S+'refvid/lens.json')); x0,y0,x1,y1,z=map(float,sys.argv[1:6]); C=np.array([(x,y,z) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1),((x0+x1)/2,y0),((x0+x1)/2,y1),(x0,(y0+y1)/2),(x1,(y0+y1)/2))])
for f in ('kid','feb21','oct23','drone1','drone2','alumni'):
    p=S+f'refvid/{f}.poses.json'
    if not os.path.exists(p): continue
    P=json.load(open(p)); v.FOV,v.K1,v.K2=L.get(f,[55.5,-.08,.01]); rows=[]
    for k,c in P.items():
        uv,d=v.project(C,c); ok=(d>1)&(uv[:,0]>100)&(uv[:,0]<3740)&(uv[:,1]>50)&(uv[:,1]<2110)
        if ok.sum()>=2: r=np.linalg.norm(C-np.array(c[:3]),axis=1)[ok].min(); rows.append((round(float(r)),f'{f}:{k}',int(ok.sum()),np.round(c[:3],0).astype(int).tolist()))
    rows.sort(); print(f,len(rows)); [print('  ',*r) for r in rows[:int(sys.argv[6]) if len(sys.argv)>6 else 12]]
