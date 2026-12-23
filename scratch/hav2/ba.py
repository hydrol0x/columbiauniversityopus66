from kidfit import *
o4=lambda u,w:(2100+u,w); o8=lambda u,w:(1000+u*1.006,300+w*1.006)
pt={ # unknown points: name:(744,748)
'absw':((1118,408),(1035,848)),'abse':((1240,305),(1150,780)),'abne':((1455,298),(1308,830)),
'lbsw':((775,640),(605,1100)),'corSE':((1195,10),(1122,492)),'corSW':((703,492),(575,925)),
'lampR':((1070,806),(1035,1277)),'lampL':((750,926),(580,1443)),'lampRtip':((1068,632),(1030,1064)),'tabSEtopR':((1172,265),(1090,690)),
'colR_neckL':((1181,447),(1102,908)),'colR_neckR':((1372,400),(1238,905)),'colL_neckL':((812,682),(666,1150)),'colL_neckR':((908,663),(768,1140)),
'letH':((872,525),(762,975)),'letR':((1052,365),(965,820)),'tab_botL':((800,592),(680,1060)),
'balSW':((775,325),(652,770)),
}
K1=p744+[((-86.255-7.545,76.05,53.8+5.7),(0,0))][:0]; K2=p748
names=list(pt); n=len(names)
def pr(P,c,f,kk):
    q=(P-c[:3])@v.basis(c[3]*10,c[4]*10,c[5]*10).T; z=q[:,2]; xy=q[:,:2]/np.maximum(z,1e-3)[:,None]; r2=(xy**2).sum(-1,keepdims=True); return xy*(1+kk*r2)*v.focal(f*10)+[1920,1080]
C=json.load(open('mycams.json')); c1,c2=C['kid:744'],C['kid:748']
def pack(c): a=c['cam']; return [a[0],a[1],a[2],a[3]/10,a[4]/10,a[6]/10]
x0=np.array(pack(c1)+pack(c2)+[5.2,-.15,5.8,-.15]+[-85.,72.5,53.]*n)
P1=np.array([p[0] for p in K1]);U1=np.array([p[1] for p in K1]);P2=np.array([p[0] for p in K2]);U2=np.array([p[1] for p in K2])
V1=np.array([o4(*pt[k][0]) for k in names]);V2=np.array([o8(*pt[k][1]) for k in names])
def res(x):
    a,b=x[:6],x[6:12]; X=x[16:].reshape(-1,3); r=[pr(P1,a,x[12],x[13])-U1,pr(P2,b,x[14],x[15])-U2,pr(X,a,x[12],x[13])-V1,pr(X,b,x[14],x[15])-V2]
    return np.concatenate([(q/6).ravel() for q in r]+[[ (x[12]-x[14])*20,(x[13]-x[15])*40]])
s=least_squares(res,x0,loss='soft_l1',x_scale='jac',max_nfev=3000); x=s.x
print('cost',s.cost,'cams',x[:16].round(3)); print((pr(P1,x[:6],x[12],x[13])-U1).round(0).tolist()); print((pr(P2,x[6:12],x[14],x[15])-U2).round(0).tolist())
X=x[16:].reshape(-1,3); e1=pr(X,x[:6],x[12],x[13])-V1; e2=pr(X,x[6:12],x[14],x[15])-V2
for i,k in enumerate(names): print('%-10s x-XC %6.2f  y-CEN %6.2f  z %6.2f'%(k,X[i,0]+86.255,X[i,1]-76.14,X[i,2]),e1[i].round(0),e2[i].round(0))
np.save('ba.npy',x)
