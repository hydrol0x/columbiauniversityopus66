import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
from scipy.optimize import least_squares
SE='/tmp/claude-0/s/948675706019/scratchpad/southeast'; P=json.load(open(SE+'/poses.json'))
def D3(s,px):
    f=np.load(f'{SE}/pn/r{s}.npz'); z=f['z']; cam=f['cam']; px=np.array(px,float); d=np.array([np.median(z[max(0,int(b)-1):int(b)+2,max(0,int(a)-1):int(a)+2]) for a,b in px]); return v.unproject(px,d,cam)
def solve(s,film,rend,gz,k=2.4,kr=2.0,extra=(),eye=1.62,fs=2.0):
    uv=np.array(film,float).reshape(-1,2)/k; X=D3(s,np.array(rend,float)/kr) if len(rend) else np.zeros((0,3))
    for e in extra: uv=np.vstack([uv,[e[0]/k,e[1]/k]]); X=np.vstack([X,e[2:5]])
    c0=np.array(P[s],float)
    def res(q):
        cam=[q[0],q[1],q[2],q[3],q[4],55.5,q[5]]; p,z=v.project(X,cam,v.K1); r=(p-uv); return np.concatenate([np.clip(r,-200,200).ravel(),[(q[2]-gz-eye)*25,q[5]*1.2]])
    r=least_squares(res,[*c0[:5],c0[6]],loss='soft_l1',f_scale=fs); q=r.x; e=res(q)[:-2].reshape(-1,2)
    print(s,'was',np.round(c0,2),'now',np.round(q,2)); print('   err',' '.join('%.1f,%.1f'%tuple(a) for a in e)); P[s]=[*map(float,q[:5]),55.5,float(q[5])]; return X
if __name__=='__main__':
    solve('1396',[(175,292),(509,487),(553,487),(579,487),(510,392),(553,402),(580,408),(322,330),(485,250)],[(127,218),(416,397),(454,400),(477,401),(419,316),(456,328),(480,334),(264,262),(370,190)],39.6)
    solve('1444',[(1165,82),(1172,152),(272,376),(327,400),(212,378),(397,411),(437,421),(459,425),(433,487),(458,489),(1270,290)],[(970,60),(968,125),(214,316),(265,333),(166,315),(324,343),(361,350),(380,353),(357,407),(378,409),(1062,240)],39.45)
    solve('1580',[(955,45),(950,320),(600,266),(658,268),(717,270),(784,273),(838,275),(892,278),(657,410),(602,93),(661,96),(717,100),(785,107),(838,111),(893,115)],[(812,30),(797,265),(500,221),(549,223),(598,224),(651,227),(698,229),(744,231),(545,338),(501,74),(551,78),(599,81),(652,86),(699,88),(744,92)],39.42)
    solve('1594',[(329,125),(457,155),(554,182),(639,205),(444,364),(551,374),(638,384),(172,388)],[(260,83),(375,115),(461,138),(534,159),(370,293),(456,302),(531,310),(109.5,312.5)],39.45)
    solve('1536',[(187,190),(110,245),(95,312),(88,395)],[(146,155),(62,194),(52,261),(41,327)],39.4)
    json.dump(P,open(SE+'/poses.json','w'))
