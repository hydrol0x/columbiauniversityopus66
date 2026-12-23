exec(open('phfit2.py').read().split("s0=[-171")[0])
pb=c
def pd(u,w): return ((560+u/8)*1.92,(590+w/8)*1.92)
zc=75.54
Lp=[((-102.65,94.70,zc),a(428,158)),((-102.65,90.60,zc),a(604,156)),((-102.65,81.80,zc),a(1028,145)),((-102.65,76.47,zc),a(1270,148)),((-72.10,81.80,zc),a(752,80)),((-72.10,76.47,zc),a(935,80)),((-72.10,94.70,zc),a(289,88)),((-72.10,90.60,zc),a(420,88)),
((-113.2,129.35,77.70),pd(798,325)),((-113.2,107.15,77.70),pb(1418,331)),((-117.85,134.05,75.68),pd(108,645)),((-117.85,102.4,75.68),pb(1638,460)),((-112.45,107.35,80.92),pb(1397,184)),((-112.45,129.35,80.92),pb(362,199)),((-111.3,89.60,73.62),a(727,283)),((-111.3,82.9,73.62),a(1058,280))]
PL=np.array([k[0] for k in Lp],float); UL=np.array([k[1] for k in Lp],float)
def res(s,full=False):
    ax,pi,dzH,hw=s[8:12]; dz=s[12]; xp=-117.83; r=[pr(PL,cc(s),s[7])-UL,pr(P+np.array([0,0,dzH]),cc(s),s[7])-U]
    for (b,t),(u0,u1,w1,w0) in W.items():
        y=ax-(b-4)*pi; A=np.array([(xp,y+hw,HZ[t]+dz),(xp,y-hw,HZ[t]+dz),(xp,y+hw,SZ[t]+dz),(xp,y-hw,SZ[t]+dz)]); r.append(pr(A,cc(s),s[7])-np.array([c(u0,w1),c(u1,w1),c(u0,w0),c(u1,w0)]))
    return r if full else np.concatenate([k.ravel() for k in r])/5
for s0 in ([-171.8,104.6,80.3,.313,.234,.07,6.73,-.025,118.25,3.23,0,.72,0],[-199.8,108.05,83.4,-.04,-.074,.0637,4.61,.056,118.36,3.246,0,.707,.3]):
    s=least_squares(res,s0,loss='soft_l1'); print('cam',[round(float(k),3) for k in cc(s.x)],'k',round(s.x[7],4),'axis pitch dzH hw dz',s.x[8:13].round(3),'cost',round(s.cost,1))
for r in res(s.x,True): print(r.round(0).astype(int).tolist())
import pickle; pickle.dump((cc(s.x),float(s.x[7])),open('ph2.pkl','wb'))
