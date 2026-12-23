import json,numpy as np,sys; from ba4 import R
from scipy.optimize import least_squares
C=json.load(open('ba.json'))
def pr(P,f):
    c=C[f]; q=(P-np.array(c[:3]))@R(*c[3:6]).T; xy=q[:2]/q[2]; r2=xy@xy; return xy*(1+r2*c[7]+r2*r2*c[8])*c[6]+[1920,1080]
OFF={'s1':(4.2,1180,1620,'A'),'s2':(3.5,2130,1580,'A'),'s3':(4.2,1230,1300,'C'),'s4':(4.2,2030,1300,'C')}
def px(k,u,v): s,x,y,f=OFF[k]; return f,np.array([x+u/s,y+v/s])
def tri(obs,**fix):
    o=[px(*q) for q in obs]; idx=[i for i in range(3) if 'xyz'[i] not in fix]; base=np.array([fix.get(k,v) for k,v in zip('xyz',(0,-202,41.))])
    def fn(p): P=base.copy(); P[idx]=p; return np.concatenate([pr(P,f)-u for f,u in o])
    r=least_squares(fn,base[idx]); P=base.copy(); P[idx]=r.x; return P,np.abs(r.fun).max()
def two(n,a,b,**k): P,e=tri([a,b],**k); print(f'{n:28s} x {P[0]:7.2f} y {P[1]:8.2f} z+.2 {P[2]+.2:6.2f}   err {e:.1f}px')
if __name__=='__main__':
    E=lambda n,a,c: two(n,('s1',*a),('s3',*c)); W=lambda n,a,c: two(n,('s2',*a),('s4',*c))
    E('E pier top front outer',(700,376),(968,692)); E('E pier top front inner',(1545,342),(1567,672)); E('E pier top back inner',(1598,231),(1598,620)); E('E pier base front outer',(712,850),(983,1037)); E('E terrace edge at pier',(1580,758),(1588,965)); E('E coping bottom inner',(1555,383),(1572,703))
    E('E step2 front end',(1478,803),(1522,1002)); E('E step3 front end',(1337,887),(1418,1047)); E('E step3 foot',(1337,908),(1420,1063)); E('E lion nose',(1135,590),(1270,845)); E('E lion top',(1135,455),(1275,752)); E('E lion bot',(1145,705),(1278,940)); E('E lion left',(1027,570),(1195,832)); E('E lion right',(1243,570),(1352,832))
    W('W pier top front inner',(490,340),(350,607)); W('W pier top front outer',(1205,315),(955,588)); W('W pier top back inner',(457,253),(340,556)); W('W pier top back outer',(1145,228),(930,537)); W('W pier base outer',(1222,725),(970,938)); W('W pier base at cheek',(610,742),(447,952)); W('W wall foot on ledge',(1230,607),(978,840))
    W('cheek back inner',(1228,612),(977,853)); W('cheek back outer',(1395,603),(1135,843)); W('cheek front inner',(1470,1030),(1095,1092)); W('cheek front outer',(1712,1018),(1293,1080)); W('cheek foot inner',(1458,1118),(1090,1165)); W('cheek foot outer',(1712,1110),(1298,1158))
    W('ramp W curb back in',(530,642),(370,862)); W('ramp W curb back out',(572,638),(418,860)); W('ramp W curb front in',(655,1150),(430,1188)); W('ramp W curb front out',(738,1145),(492,1182)); W('ramp E curb back E',(103,628),(22,862)); W('ramp E curb back W',(170,622),(78,857)); W('ramp E curb front E',(205,1165),(65,1198)); W('ramp E curb front W',(283,1160),(125,1195))
    W('W lion c',(858,515),(663,750)); W('W lion top',(855,410),(663,665)); W('W lion bot',(850,645),(663,870)); W('W lion l',(768,510),(585,745)); W('W lion r',(948,510),(742,745))
    W('rail E top',(187,455),(97,718)); W('rail E low top',(315,965),(147,1030)); W('rail E low foot',(307,1142),(150,1190)); W('rail W top',(457,442),(325,705)); W('rail W foot',(470,658),(335,882)); W('rail W low top',(617,960),(393,1020)); W('rail W low foot',(613,1138),(400,1183))
    W('apron edge',(205,1190),(65,1215)); W('bin top fl',(582,245),(445,545)); W('bin top bl',(573,180),(450,505)); W('bin top br',(780,168),(628,500))
