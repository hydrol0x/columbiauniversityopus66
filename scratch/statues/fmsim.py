import sys,json; sys.argv=['x']; exec(open('simjob.py').read().split("if __name__")[0])
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json'))['684']; C=cams(S+'fm_sfm/0'); n0=min(C,key=lambda n:abs(n-20529)); R=v.basis(P[3],P[4],P[6]).T@C[n0][0]; rec=pycolmap.Reconstruction(S+'fm_sfm/0'); X=np.array([p.xyz for p in rec.points3D.values()]); d=np.median((X-C[n0][1])@C[n0][0][2]); s=17./d; print('n0',n0,'median depth',d)
ns=[min(C,key=lambda n:abs(n-q)) for q in (20490,20529,20600,20680)]; run('fm',ns,dict(s=s,R=R,t=np.array(P[:3])-s*R@C[n0][1]),rounds=3)
