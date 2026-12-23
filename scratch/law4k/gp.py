import sys,numpy as np
sys.path.insert(0,'.'); import film as F; v=F.v
def gp(q,u,w,z=48.42):
    f,s=F.view(q); F.size(3840,2160); c=F.cam(f,s); o=np.array(c[:3]); P=v.unproject(np.array([[u*2,w*2]],float),np.array([50.]),c)[0]; d=P-o; t=(z-o[2])/d[2]; return (o+d*t)[:2].round(2)
k=.9684
for n,a,b in [('table',200,1392),('chairA',130,1380),('chairB',290,1415),('bed4 W corner foot',95,1345),('bed4 S corner',615,1375),('bed5 N corner',560,1475),('box',462,1350)]: print(n,gp('tour:1072',1000+a*k,500+(b-1077)*k))
# 1076 crop: x0 1000,y0 560, scale 920/950, row start 561
for n,a,b in [('bed3?N',10,690),('bed1 W',145,740),('bed1 S',300,792),('bed1 E',690,775),('bed4 N',590,893),('bed4 S',860,975)]: print('1076',n,gp('tour:1076',1000+a*k,560+(b-561)*k))
k2=880/950
for n,a,b in [('bed3 W',42,220),('bed3 S',185,270),('bed3 E',560,240),('bed2 N',400,355),('bed2 S',950,550)]: print('1084',n,gp('tour:1084',1040+a*k2,540+b*k2))
