from g import *
for f in ['tour','kid','drone1','drone2','feb21','oct23']:
    P=F.poses(f); F.lens(f); F.size(3840,2160)
    for s,c in sorted(P.items(),key=lambda t:int(t[0])):
        for nm,p,n in [('N',(-108,199.5,80),(0,1)),('W',(-117.9,170,80),(-1,0)),('Nbase',(-108,199.5,42),(0,1)),('Wbase',(-117.9,170,42),(-1,0))]:
            if (c[0]-p[0])*n[0]+(c[1]-p[1])*n[1]<5: continue
            uv,d=v.project(np.array([p]),c)
            if d[0]>1 and -300<uv[0][0]<4140 and -300<uv[0][1]<2460: print(f,s,nm,'d%.0f'%d[0],np.round(uv[0]),np.round(c[:3]))
