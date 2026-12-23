import sys,json,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd'); import fit as F, numpy as np
V=F.V; F.ZW=10; P=[];U=[]
def a(x,y,z,u,v): P.append((x,y,z)); U.append((u/2.4,v/2.4))
K=json.load(open(os.environ['POSES']))
yN=195.38
a(46.99,yN,46.85,1340,632); a(45.27,yN,46.85,1470,688); a(46.99,yN-.1,49.42,1350,235); a(45.27,yN-.1,49.42,1455,180); a(50.29,yN,46.24,1187,592); a(48.69,yN,46.24,1230,610); a(112.28,yN,46.2,940,478); a(112.28,yN+.62,50.2,935,437); a(53.45,yN,46.85,1113,545); a(52.25,yN,46.85,1135,557)
c,r=F.fit(P,U,[40,198,47.82,3,0,55.5,0]); print('616',np.round(c,2),np.sqrt((r**2).mean()).round(1),K['616']); print(np.round(r,1).tolist()); K['616']=np.round(c,3).tolist()
P.clear(); U.clear(); yS=160.69
a(-9.07,yS,47.25,290,615); a(-7.97,yS,47.25,345,593); a(-9.07,161.8,47.25,177,610); a(-5.5,yS,47.25,430,560); a(-4.4,yS,47.25,462,547); a(-1.94,yS,47.25,508,532); a(-.84,yS,47.25,527,525); a(20.49,160.65,47.9,642,460); a(-9.07,yS,53.05,290,-10)
c,r=F.fit(P,U,[-13.5,156.8,48.8,-2,1,55.5,0]); print('552',np.round(c,2),np.sqrt((r**2).mean()).round(1),K['552']); print(np.round(r,1).tolist()); K['552']=np.round(c,3).tolist()
json.dump(K,open(os.environ['POSES'],'w'),indent=0)
