from gfit import *
KN['2172']=[k for k in KN['2172'] if k[1]!=472.5]
R=lambda u,w: tuple(und(u,w))
KN['2174']=[(door(0,44.75),*R(414.7,141.3)),(door(0,43.16),*R(413.3,161.3)),(door(0,42.33,-2.25),*R(384.7,176.7)),(door(0,42.33,2.05),*R(443.3,176.7)),((XM+BAY[1],YD,44.26),*R(352.7,146.7)),((XM+BAY[3],YD,44.26),*R(473.3,148.7)),((XM+BAY[4],YD-.4,44.26),*R(531.3,151.3))]
z4=None
cams={s:np.array([*P[s][:5],P[s][6]]) for s in ('0','4','6','8','2172','2176')}; cams['2174']=np.array([-115.5,-110.8,41.8,68,0,0.]); cams['2176']=np.array([-113.6,-108.95,41.83,35.95,2.7,-.43])
SG={'0':(.5,.25),'4':(.15,.4),'6':(.15,.4),'8':(.15,.4),'2176':(.3,.5),'2172':(9,99),'2174':(9,99)}      # how far a camera may move (m, degrees)
fr=list(cams); names=['C','xl','dl','zl','xu','du','zu','xs','ds','zs','xe','de','ze0','ze1','xp','dp']; p0=[-104.8,-118.,3.,44.9,-118.6,7.,46.5,-119.8,7.,44.8,-115.6,2.6,40.3,44.4,-119.,7.]
OB=[('l',-1,'0',451.5,106),('l',1,'0',226.5,106),('l',-1,'4',248,106),('l',-1,'6',122.5,233),('l',-1,'2172',*R(280,8)),('l',1,'2172',336,90),('l',1,'2174',*R(188.7,52)),
    ('u',1,'0',55,20),('u',-1,'4',391,37.5),('u',-1,'6',280,190),('u',-1,'8',122.5,65),('u',1,'2172',361,47),('u',1,'2174',*R(228,40)),
    ('s',1,'0',9,82.5),('s',-1,'4',415,116),('s',-1,'6',296,264),('s',-1,'8',136,152.5),
    ('e',1,'0',260,263.5),('e',-1,'0',414.5,262.5),('e',-1,'4',205,260),('e',-1,'2172',425,253.5),('e',-1,'2174',*R(310,314.7)),('f',-1,'2172',425,40),('f',-1,'4',205,148),
    ('p',-1,'2172',60,150)]
def pt(p,k,s):
    q=dict(zip(names,p)); C=q['C']
    return {'l':(q['xl'],C+s*q['dl'],q['zl']),'u':(q['xu'],C+s*q['du'],q['zu']),'s':(q['xs'],C+s*q['ds'],q['zs']),'e':(q['xe'],C+s*q['de'],q['ze0']),'f':(q['xe'],C+s*q['de'],q['ze1']),'p':(q['xp'],C+s*q['dp'],41.8)}[k]
def res(q,full=False):
    p=q[:len(p0)]; c={f:q[len(p0)+6*i:len(p0)+6*i+6] for i,f in enumerate(fr)}; r=[]; lab=[]
    for k,s,f,u,w in OB: a=pj(c[f],pt(p,k,s)); r+=[a[0]-u,(a[1]-w) if k!='p' else 0]; lab.append((k,s,f,round(a[0]-u,1),round(a[1]-w,1)))
    for f in KN:
        for X,u,w in KN[f]: a=pj(c[f],X); r+=[a[0]-u,a[1]-w]; lab.append(('K',f,u,round(a[0]-u,1),round(a[1]-w,1)))
    for f in fr:
        sp,sa=SG[f]; d=c[f]-cams[f]; r+=list(d[:3]/sp)+list(d[3:]/sa)
        if f in('2172','2174','2176'): r.append((c[f][2]-zw(c[f][0])-1.6)*8); r.append(c[f][5]*.7)
    r+=[(p[12]-zw(p[10])-.12)*10,(p[4]-p[14]+.75)*0.5,(p[5]-p[15]-.6)*.5,(p[0]+104.8)*2,(p[5]-p[8])*4]
    return lab if full else np.array(r)
if __name__=='__main__':
    q=np.r_[p0,np.concatenate([cams[f] for f in fr])]; best=None
    for f0 in (20,6,2):
        a=least_squares(res,q,loss='soft_l1',f_scale=f0,max_nfev=2000,x_scale='jac'); q=a.x
    print('cost',a.cost); J=a.jac; cov=np.linalg.pinv(J.T@J)
    for n,b,e in zip(names,q,np.sqrt(np.diag(cov))): print(f'{n} {b:.2f} +-{e:.2f}',end='  ')
    print()
    for i,f in enumerate(fr): print(f,np.round(q[len(p0)+6*i:len(p0)+6*i+6],2),'moved',np.round(q[len(p0)+6*i:len(p0)+6*i+3]-cams[f][:3],2))
    for l in res(q,True): print(l)
    np.save('/tmp/claude-0/s/948675706019/scratchpad/gfit2.npy',q)
