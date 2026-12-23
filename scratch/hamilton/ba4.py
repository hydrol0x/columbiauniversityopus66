from ba import *
import ba,sys
F=F*float(sys.argv[1]); HW=float(sys.argv[2])
ba.HX,ba.HY=98.58,-144.95; ba.Y0=Y0=-136.80
for a in [(1420,'+x3','0','S',463.3,178),(1420,'+x2','0','S',420.7,165),(1420,'+x4','0','S',490,186.7),(1420,'+x6','0','S',544,204),(1420,'+x7','0','S',563.3,210.7),(1420,'+x9','0','S',611.7,225.7),(1420,'+x3','0','C',492.7,296),(1420,'+x4','0','C',520,300),(1420,'+x6','0','C',571.7,308.3),
 (1420,'-c1','col','cb',149,203),(1420,'+c2','col','cb',402.5,254),(1420,'-c1','col','ct',213.3,22.7),(1420,'+c1','col','ct',305,60),(1420,'+c2','col','ct',380,87.3),(1420,'+k','k','k',406,52.7),(1420,'+E','b','b',628.3,183.3),(1420,'+E','b','e',596.7,120),
 (1384,'-c2','col','cb',151.7,260.5),(1384,'-c1','col','cb',320,308),(1384,'+c1','col','cb',465,346),(1384,'-c2','col','ct',235,101.7),(1384,'-c1','col','ct',320,135),(1384,'+c1','col','ct',401.7,163.3),(1384,'+c2','col','ct',473.3,196.7),(1384,'-k','k','k',228.3,68.3),(1384,'-x2','0','S',138.3,143.3),(1384,'-x3','0','S',68.3,118.3),
 (1382,'-x2','0','C',76,151),(1382,'-c2','col','cb',200,128.3),(1382,'-c1','col','cb',356.7,155),(1382,'+c1','col','cb',503,178.3),(1382,'-d2','door','dt',230.7,218.3),(1382,'-d1','door','dt',324,230),(1382,'-d0','door','dt',420.7,243.3),(1382,'+d0','door','dt',500,248.3),(1382,'+d1','door','dt',568.3,255),
 (1412,'-c2','col','cb',115,83),(1412,'-c1','col','cb',208.3,94),(1412,'+c1','col','cb',296,99.3),(1412,'+c2','col','cb',370,106.7),(1412,'-d2','door','dt',134,128.3),(1412,'-d1','door','dt',179.3,131.7),(1412,'-d2','door','db',129,218.3),(1412,'-d1','door','db',174,217.5),(1412,'-d0','door','dt',230.7,135),(1412,'+d0','door','dt',274,136.7),(1412,'-d0','door','db',227.7,220),(1412,'+d1','door','dt',318.3,142.3),(1412,'+d2','door','dt',356,143.3),(1412,'+d1','door','db',315,219),(1412,'+d2','door','db',354,220),
 (1412,'+x2','0','C',410.7,120),(1412,'+x3','0','C',445,126),(1412,'+x4','0','C',477.3,127.7),(1412,'+x6','0','C',530,134.3),(1412,'+x2','0','S',406,21.7),(1412,'+x3','0','S',444.3,25),(1412,'+x4','0','S',470.7,29.3),(1412,'+x6','0','S',522.3,38.3),(1412,'+x7','0','S',536.7,40),(1412,'-x3','0','C',9,90),(1412,'-x2','0','C',60.7,94)]: o(*a)
H+= [(1412,566.7,43.3),(1412,571.7,110)]
P.update({'E':32,'zb':57,'ze':71.8,'yb':-137.4})
P0=dict(P); fr[:]=[1382,1384,1404,1406,1408,1412,1420]
cam0={1404:(86.5,-160,42,81.4,9.7,0),1406:(86,-160,42,85,22,0),1408:(86.3,-159.3,41.8,87,17,0),1382:(81,-143.5,42.5,66,22,5),1384:(81,-143,42.5,60,38,10),1412:(87,-155,42,84,5,0),1420:(83,-148,42.5,62,28,5)}
ba.fr=fr; ba.names=list(P); ba.x0=[P[n] for n in P]
for f in fr: ba.x0+=list(cam0[f])
BAD=[(1420,'+x4','C'),(1420,'+x6','C'),(1420,'+x7','S'),(1408,'-x4','C'),(1406,'-x2','S'),(1406,'-x4','C'),(1408,'-x6','C'),(1420,'+x9','S')]
O[:]=[a for a in O if (a[0],a[1],a[3]) not in BAD and not (a[0]==1420 and a[1][1:] in ('E','x3','x6','x4')) and not (a[0]==1384 and a[1]=='-k')]
NM={n:i for i,n in enumerate(P)}; n0=len(P)
_f=np.array([fr.index(a[0]) for a in O]); _s=np.array([1. if a[1][0]=='+' else -1. for a in O]); _x=np.array([NM[a[1][1:]] for a in O]); _y=np.array([-1 if a[2]=='0' else NM['y'+a[2]] for a in O]); _z=np.array([NM['z'+a[3]] for a in O]); _uv=np.array([[a[4],a[5]] for a in O]); _w=np.array([a[6] for a in O])
def res(x):
    x=np.asarray(x); X=x[NM['xc']]+_s*x[_x]; Y=np.where(_y<0,Y0,x[_y]); Pn=np.stack([X,Y,x[_z]],1); C=x[n0:].reshape(-1,6); B=np.stack([basis(*c[3:]) for c in C]); d=np.einsum('nij,nj->ni',B[_f],Pn-C[_f,:3]); uv=F*d[:,:2]/d[:,2:]+[320,180]; r=((uv-_uv)*_w[:,None]).ravel(); h=[]
    for f,u,v in H:
        k=fr.index(f); a,b=[(lambda e:(F*e[0]/e[2]+320,F*e[1]/e[2]+180))(B[k]@(np.array([ba.HX,ba.HY,zz])-C[k,:3])) for zz in (50,62)]; t=(v-a[1])/(b[1]-a[1]); h.append((a[0]+t*(b[0]-a[0])-u)*HW)
    return np.concatenate([r,h,[(x[NM['k']]-8.2)/.05,(x[NM['yk']]+139.68)/.05,(x[NM['xc']]-86.03)/.04],C[:,5]/2])
def unpack(x): return dict(zip(P,x)),{f:x[n0+6*i:n0+6*i+6] for i,f in enumerate(fr)}
def res2(x):
    r=res(x); q,cams=unpack(x); return np.concatenate([r,[(q['ydoor']+138.6)/.4,(q['E']-32.5)/.05,(q['yb']+138.2)/.05,(q['ze']-67.95)/.05,(q['zk']-60.6)/.05,(q['zdb']-41.15)/.03,(q['c2']-3*q['c1'])/.03]])
if __name__=='__main__':
    import json; J0=json.load(open('ba.json')); J0['q'].update(E=32.5,yb=-138.2,ze=67.95,zk=60.6,k=8.2,yk=-139.68,xc=86.03,zdb=41.15); x=[J0['q'][n] for n in P]
    for f in fr: x+=list(J0['cams'][str(f)])
    for fs in (8,1.5): s=least_squares(res2,x,loss='soft_l1',f_scale=fs,x_scale='jac',max_nfev=60); x=s.x
    q,cams=unpack(s.x); r=res(s.x); J=s.jac; cov=np.linalg.pinv(J.T@J); sd=np.sqrt(np.diag(cov))
    print('cost',s.cost,'rms',np.sqrt((r**2).mean()))
    for i,(k,v) in enumerate(q.items()): print(k,'%.2f±%.2f'%(v,sd[i]),end='  ')
    print()
    for f,c in cams.items(): print(f,np.round(c,2))
    i=0
    for ob in O:
        e=np.hypot(r[i],r[i+1]); i+=2
        if e>2: print(ob,'%.1f'%e, np.round(r[i-2:i],1))
    print('H',np.round(r[i:i+len(H)],1))
    import json; F_=F; q['F']=F; json.dump({'q':q,'cams':{str(k):list(v) for k,v in cams.items()}},open('ba.json','w'))
