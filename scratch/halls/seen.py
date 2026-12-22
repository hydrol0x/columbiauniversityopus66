import sys,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, video_match as v
F.size(3840,2160); T={'lernerE':(-62,-218,55),'lernerW':(-108,-216,72),'hamilton':(86,-129,75),'hartley':(108,-166,70),'wallach':(108,-216,70),'johnjay':(80,-250,90),'carman':(-85,-251,87)}
for f in ('drone1','drone2'):
    F.lens(f); P=F.poses(f)
    for n,p in T.items():
        r=[]
        for s,c in P.items():
            uv,d=v.project(np.array([p],float),c); u,w=uv[0]
            if d[0]>1 and 100<u<3740 and 100<w<2060: D=np.linalg.norm(np.array(p)-np.array(c[:3])); r.append((v.focal(c[5])/D,s,int(u),int(w),round(c[2]),round(float(c[4]))))
        r.sort(reverse=True); print(f,n,[(f'{a:.0f}',*b) for a,*b in r[:9]])
