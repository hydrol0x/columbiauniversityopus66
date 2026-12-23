from gfit2 import *
XMd=-86.42; KN['0']=[((XMd+BAY[2],YD+.1,54.7),88,28),((XMd+BAY[3],YD+.1,54.7),125,60)]
SG.update({'0':(.5,1.0),'4':(.12,.3),'6':(.12,.3),'8':(.12,.3)})
q0=np.load('gfit2.npy'); C0=[q0[16+6*i:22+6*i] for i in range(7)]
nm=['xl','yN','yS','zl','pxN','pyN','pxS','pyS','r','zcap','o','zurn','stx','sty','ztop','zft','pr','xe','eN','eS','ze']; p0=[-116.5,-101.5,-108.1,45,-116.4,-96,-116.4,-113.4,.7,46.5,.25,48.5,-117.8,-113.4,45.5,42.4,.5,-114.5,-102.2,-107.4,40.3]
def L(a,b): return (a,b)   # line in image: (u,v),(u,v)
E4=dict(l=L((367.5,100),(367,180)),n=L((394.5,90),(394,110)),r=L((424,90),(423.5,110)))
E8=dict(l=L((81,130),(73,180)),n=L((118,130),(115,160)),r=L((143,130),(141.5,140)))
E6=dict(l=L((251,240),(248,280)),n=L((278.5,230),(277.5,250)),r=L((302,240),(301.7,250)))
E0=dict(n=L((44.5,85),(36,180)),r=L((81,85),(74,140)))
def lin(l,v): (a,b),(c,d)=l; return a+(c-a)*(v-b)/(d-b)
def res3(q,full=False):
    p=dict(zip(nm,q)); c={f:q[len(nm)+6*i:len(nm)+6*i+6] for i,f in enumerate(fr)}; r=[]; lab=[]
    def ob(n,s,X,u,w,k=1):
        a=pj(c[s],X); e=[(a[0]-u)*k if u is not None else 0,(a[1]-w)*k if w is not None else 0]; r.extend(e); lab.append((n,s,round(float(e[0]),1),round(float(e[1]),1)))
    for s,k,u,w in (('0','S',451.5,106),('0','N',226.5,106),('4','S',248,106),('6','S',122.5,233),('2172','S',*R(280,8)),('2172','N',336,90)): ob('lamp'+k,s,(p['xl'],p['y'+k],p['zl']),u,w)
    P=lambda k,a,b,z:(p['px'+k]+a*p['r'],p['py'+k]+b*p['r'],z)
    for s,E in (('4',E4),('6',E6),('8',E8)):
        for e,(a,b) in dict(l=(1,1),n=(-1,1),r=(-1,-1)).items():
            uv=pj(c[s],P('S',a,b,44.8)); r.append((uv[0]-lin(E[e],uv[1]))*1.5); lab.append(('edge '+e,s,round(float(r[-1]/1.5),1)))
    for e,(a,b) in dict(n=(-1,-1),r=(1,-1)).items(): uv=pj(c['0'],P('N',a,b,44.8)); r.append((uv[0]-lin(E0[e],uv[1]))*1.5); lab.append(('edge '+e,'0',round(float(r[-1]/1.5),1)))
    k=1+p['o']/p['r']
    ob('cap n','4',P('S',-k,k,p['zcap']),394,71); ob('cap r','4',P('S',-k,-k,p['zcap']),427,81); ob('cap n','8',P('S',-k,k,p['zcap']),116,100); ob('cap r','8',P('S',-k,-k,p['zcap']),151,123); ob('cap n','6',P('S',-k,k,p['zcap']),280,221); ob('cap r','6',P('S',-k,-k,p['zcap']),307,233); ob('cap n','0',P('N',-k,-k,p['zcap']),49,46); ob('cap r','0',P('N',k,-k,p['zcap']),90,80)
    for s,K,u,w in (('4','S',391,31),('8','S',124,64),('6','S',280.5,187),('0','N',55,8)): ob('rim',s,(p['px'+K],p['py'+K],p['zurn']),u,w)
    dy=p['sty']-p['pyS']
    for s,u,a,b in (('4',415,111,207),('8',136,147,None),('6',296,258,None)):
        X=(p['stx'],p['sty']); ob('head',s,(*X,p['ztop']),u,a); 
        if b: ob('feet',s,(*X,p['zft']),None,b)
    ob('head','0',(p['stx']+p['pxN']-p['pxS'],p['pyN']-dy,p['ztop']),9,77); ob('feet','0',(p['stx']+p['pxN']-p['pxS'],p['pyN']-dy,p['zft']),None,205)
    ob('ped n','4',(p['stx']-p['pr'],p['sty']+p['pr'],40.19),413,269); ob('ped r','4',(p['stx']-p['pr'],p['sty']-p['pr'],40.19),443,269)
    ob('leaf','0',(p['xe'],p['eN'],p['ze']),260,263.5); ob('leaf','0',(p['xe'],p['eS'],p['ze']),414.5,262.5); ob('leaf','4',(p['xe'],p['eS'],p['ze']),205,260); ob('leaf','2172',(p['xe'],p['eS'],p['ze']),425,253.5)
    ob('N base','0',(p['pxN']-p['r']-.1,p['pyN']-p['r']-.1,40.2),47.5,272.5); ob('pier N','0',(p['xl']-.5,p['yN'],40.2),220,277,.7); ob('pier S','0',(p['xl']-.5,p['yS'],40.2),460,278,.7); ob('pier S','4',(p['xl']-.5,p['yS'],40.2),248,273,.7)
    for f in KN:
        for X,u,w in KN[f]: ob('K',f,X,u,w)
    ob('far','0',(122,-104.8,42.6),336,212); 
    for i,f in enumerate(fr):
        sp,sa=SG[f]; d=c[f]-(np.array([*__import__('gfit').P[f][:5],__import__('gfit').P[f][6]]) if f in '0468' else C0[i]); r+=list(d[:3]/sp)+list(d[3:]/sa)
        if f in('2172','2174','2176'): r.append((c[f][2]-zw(c[f][0])-1.6)*8); r.append(c[f][5]*.7)
    r+=[(p['pxN']-p['pxS'])*4,(p['pxS']-p['xl'])*1.,(p['sty']-p['pyS'])*3,(p['ze']-zw(p['xe'])-.12)*10]
    return lab if full else np.array(r,float)
if __name__=='__main__':
    q=np.r_[p0,np.concatenate(C0)]
    for f0 in (30,8,2):
        a=least_squares(res3,q,loss='soft_l1',f_scale=f0,max_nfev=3000,x_scale='jac'); q=a.x
    cov=np.linalg.pinv(a.jac.T@a.jac); print('cost',a.cost)
    for n,b,e in zip(nm,q,np.sqrt(np.diag(cov))): print(f'{n} {b:.2f} +-{e:.2f}',end='  ')
    print()
    for i,f in enumerate(fr): print(f,np.round(q[len(nm)+6*i:len(nm)+6*i+6],2))
    for l in res3(q,True): print(*l,sep=' ',end=' | ')
    np.save('gfit3.npy',q)
