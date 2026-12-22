from pl import *
def tri(*obs):
    A=np.zeros((3,3)); b=np.zeros(3); L=[]
    for f,u,v in obs:
        c=np.array(C[f],float); d=ray(c,[(u/4,v/4)])[0]; d/=np.linalg.norm(d); M=np.eye(3)-np.outer(d,d); A+=M; b+=M@c[:3]; L.append((c[:3],M))
    p=np.linalg.solve(A,b); return np.round(p,2),[round(float(np.linalg.norm(M@(p-c))),2) for c,M in L]
XX=-186.0; YY=.55
if __name__=='__main__':
    print('N pier cap SE',tri(('2299',2134,529),('2316',654,870)))
    print('N pier cap NE',tri(('2299',2379,529),('2316',795,817)))
    print('N finial ctr',tri(('2299',2165,425),('2316',818,745),('2282',1496,663)))
    print('medallion N',tri(('2299',1893,573),('2316',645,905)))
    for n,u,v in [('L1 w head',703.7,540),('1st head',696,672),('1st sill',696,722),('keyst',686,752),('tymp top',686,768),('tymp bot',686,800),('ty l',660,800),('ty r',716,800),('gf bottom',686,900),('attic head',713,399),('attic arch bottom',760,379),('attic L4 l',977,400),('attic L4 r',1013,400),('wing2 l',872,560),('wing2 r',912,560),('lintel l',876,530),('lintel top',892,520),('sill2',892,626),('sill2l',858,627)]: print(n,at('2282',u,v,X=XX)-[0,YY,0])
    for n,u,v in [('arch l',1071,1075),('arch r',1183,1075),('arch top',1127,1006),('impost',1127,1069),('bar',1127,1124),('archiv top',1127,985),('orn top',1128,962),('orn bot',1128,976),('archiv l',1057,1075),('archiv r',1198,1075),('door l',1300,1200),('door r',1408,1200),('door bot',1354,1246),('bar',1354,1124),('arch bot',1127,1243),('win head',1127,852),('win bot',1127,929),('sill bot',1127,946),('wl',1101,900),('wr',1155,900),('surr l',1085,900),('surr r',1175,900),('pedi apex2',1362,790),('pedi end2',1396,814)]: print(n,at('2299',u,v,X=XX)-[0,YY,0])
