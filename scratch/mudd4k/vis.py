import sys,os,json,numpy as np
sys.argv=[sys.argv[0]]+sys.argv[1:]
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.path.insert(0,os.getcwd()+'/tools')
import film; v=film.v
G=np.array([[x,y,z] for x in np.linspace(37,112,8) for y in (173.4,195.4) for z in (33,46,60,75,86)]); 
for f in ['drone1','drone2','feb21','kid']:
    P=film.poses(f); film.lens(f); film.size(3840,2160); out=[]
    for s in sorted(P,key=int):
        c=P[s]; uv,d=v.project(G,c); m=(d>1)&(uv[:,0]>0)&(uv[:,0]<3840)&(uv[:,1]>0)&(uv[:,1]<2160)
        if m.sum()<4: continue
        r=np.linalg.norm(np.array([75,184,60])-np.array(c[:3])); 
        if r>400 and f in('kid','feb21'): continue
        out.append(f'{s}[{m.sum()} {v.focal(c[5])/r:.0f}px/m x{c[0]:.0f} y{c[1]:.0f} z{c[2]:.0f}]')
    print(f,len(out)); print('  '.join(out)[:6000])
