import sys,json; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/seasons'); import pcam,numpy as np; vm=pcam.vm
T=json.load(open('assets/world/features.json'))['trees']; PC=json.load(open(pcam.PF))
for n in sys.argv[1:]:
    c=PC[n]['cam'] if n in PC else [float(v) for v in n.split(',')]; print('photo',n,np.round(c,1).tolist()); R=[]
    for t in T:
        uv,z=vm.project(np.array([[t[0],t[1],t[4]]]),c); 
        if 2<z[0]<170 and -60<uv[0][0]<700: R.append((uv[0][0]/640,uv[0][1]/360,z[0],t))
    for r in sorted(R): print('  x %.2f base %.2f  %5.0f m  '%r[:3],r[3][:4])
