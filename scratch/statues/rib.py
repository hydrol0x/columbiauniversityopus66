from facetri import loc,tri,ray,np,C,Q
def onsurf(q):
    c,r=ray(*q); c1,c2=loc(c),loc(c+r); d=(c2-c1)/np.linalg.norm(c2-c1); t=(Q-c1)@d; e=np.linalg.norm(Q-c1-t[:,None]*d,axis=1); g=(e<.02)&(t>0); i=np.nonzero(g)[0][np.argsort(t[g])[:max(1,g.sum()//2)]]; return Q[i].mean(0).round(3) if g.any() else None
P=lambda X,Y:(13336,290+(X-760)/4,100+(Y-760)/4)
for nm,a in dict(ribtop=(1215,1130),ribtopR=(1390,1120),ribbot=(1235,1205),ribbotR=(1410,1195),fold1=(1215,1060),fold2=(1300,1085),fold3=(1400,1050),fold4=(1460,1010),spine=(1300,1000),hip=(1480,1050),maneback=(1215,1010),manelow=(1000,1230),elbow=(1190,1230),shoulder=(1140,1110),facerim=(970,960),facerim2=(945,1140)).items(): print(nm,onsurf(P(*a)))
P=lambda X,Y:(13096,300+(X-760)/4,90+Y/4)
print('13096'); 
for nm,a in dict(ribs0=(1410,480),ribs1=(1395,560),ribs2=(1420,630),ribe0=(1500,490),ribe1=(1500,600),foreheadmane=(1130,130),cheekmane=(1190,270),jawtuft=(1060,410),jawtuftb=(1030,440),mustart=(1090,300),beardlow=(1000,600),manelow=(1160,660)).items(): print(nm,onsurf(P(*a)))
