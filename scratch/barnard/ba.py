import sys,numpy as np,json
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a29814c83781ba031/tools')
from scipy.optimize import least_squares
import math
W,H=640,360; K1,K2=-.08,.01; F=H/2/math.tan(math.radians(55.5)/2)
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def proj(P,c):
    global F
    FC=F*(c[6] if len(c)>6 else 1)
    q=(np.asarray(P)-c[:3])@basis(*c[3:6]).T; xy=q[:,:2]/np.maximum(q[:,2:],1e-3); r2=(xy**2).sum(-1,keepdims=True); return xy*(1+K1*r2+K2*r2*r2)*FC+[W/2,H/2]
def ray(c,uv):   # frame pixels -> world direction
    d=(np.asarray(uv,float)-[W/2,H/2])/(F*(c[6] if len(c)>6 else 1)); q=d.copy()
    for _ in range(12): r2=(q**2).sum(-1,keepdims=True); q=d/(1+K1*r2+K2*r2*r2)
    v=np.concatenate([q,np.ones((len(q),1))],1); return v@basis(*c[3:6])
# observations: frame -> {name:(u,v)} in SR pixels (x4); None in v or u to ignore
O={}
O['2282']={'CL':(607,332),'CR':(1921,324),
 'hL1':(713,399),'hL4':(994.6,396),'hC1':(1126,396),'hC2':(1259,396),'hR2':(1621,397),
 'gL1':(703.7,540),'gL3':(892.5,540),'gL4':(990,540),'sL1':(699,624),
 'bt':(746,470),'bb':(746,497),'PL':(1009,453),
 'pC1':(1123,None),'pC2':(1256.5,541),'pC3':(1392,541),'qC2':(1257,622),
 'eC2':(1252,674),'eC3':(1392,674),'fC2':(1252,726),'fC3':(1392,724),
 'aC1':(1121,767),'aC3':(1392,767),'iC3':(1392,807),'dd':(1254,840),
 'GRt':(1512,705),'VL':(634.6,391),'VL2':(607,735),'VR':(1896,370),'VR2':(1902,470),'IL':(669,391),'K1':(1048,600),'K2':(1186.5,600),'K3':(1326,600),'K4':(1464.6,600)}
O['2299']={'CL':(435,395),'CR':(2294,346),
 'hL2':(691.5,466),'hL3':(822.5,462),'hL4':(960,456),'hC1':(1150,451),'hC3':(1541,440.5),'hR1':(1743,438),'hR2':(1884,434),'hR3':(2022,434),
 'bt':(870,555),'bb':(870,602),'bt2':(2007,532),'bb2':(2007,574),'PL':(952,500),'PR':(1752,477),
 'eC1':(1127,852),'eC2':(1361,846),'eC3':(1573,844),'fC1':(1127,946),'fC2':(1358,942),'fC3':(1573,942),
 'aC1':(1127,1006),'aC3':(1581,1002),'iC1':(1127,1069),'iC3':(1581,1069),'dd':(1354,1124),'VR':(2265,421),'VR2':(2291,525),'IR':(2215,411),'IR2':(2240,525),'K2':(1236,950),'K3':(1471,950)}
O['2316']={'CR':(2506,185),'hR4':(2331,357),'hR3':(2152,414),'hR2':(1981,461),'hC3':(1614,569),'hC2':(1431,624),'hC1':(1272,672),'hL4':(1131,715),'hL3':(1038,744),'hL2':(953,770),'hL1':(875,791),
 'gR4':(2430,586),'gR2':(2041.5,680),'bt':(2226,513),'bb':(2226,556),'PR':(1771,575),'K4':(1747,852),'K3':(1525,872),'K2':(1330,872),'aC1':(1267,1197),'VR':(2486,284),'VR2':(2552,402),'IR':(2430,330)}
# structure: y = Yc + offset
def build(s):
    Xk,k1,k2,ow,ip,Yc,Xw,Xc,Xp,b1,b0,oc,zc,zh,zg,zs,zbt,zbb,zp,oP,zpt,zq,ze,zf,za,zi,zd,Xg,yg,zgt=s
    c={'C1':-b1,'C2':0,'C3':b1}; 
    P={'CL':(Xc,Yc-oc,zc),'CR':(Xc,Yc+oc,zc),'PL':(Xp,Yc-oP,zp),'PR':(Xp,Yc+oP,zp)}
    off={'L4':-2*b1,'L3':-2*b1-b0,'L2':-2*b1-2*b0,'L1':-2*b1-3*b0,'C1':-b1,'C2':0,'C3':b1,'R1':2*b1,'R2':2*b1+b0,'R3':2*b1+2*b0,'R4':2*b1+3*b0}
    for k,o in off.items():
        for p,z in (('h',zh),('g',zg),('s',zs),('p',zpt),('q',zq),('e',ze),('f',zf),('a',za),('i',zi)): P[p+k]=(Xw,Yc+o,z)
    P['VL']=P['VL2']=(Xw,Yc-ow,'v'); P['VR']=P['VR2']=(Xw,Yc+ow,'v'); P['IL']=(Xw,Yc-ow+ip,'v'); P['IR']=P['IR2']=(Xw,Yc+ow-ip,'v'); P['K1']=(Xk,Yc-k2,'v'); P['K2']=(Xk,Yc-k1,'v'); P['K3']=(Xk,Yc+k1,'v'); P['K4']=(Xk,Yc+k2,'v'); P['dd']=(Xw,Yc,zd); P['bt']=P['bt2']=(Xw,None,zbt); P['bb']=P['bb2']=(Xw,None,zbb); P['GRt']=(Xg,yg,zgt); return P
names='Xk,k1,k2,ow,ip,Yc,Xw,Xc,Xp,b1,b0,oc,zc,zh,zg,zs,zbt,zbb,zp,oP,zpt,zq,ze,zf,za,zi,zd,Xg,yg,zgt'.split(',')
s0=[-184,2.45,7.3,23.6,1.4,.45,-185.9,-184.9,-183,4.9,3.5,24.6,63.2,60.7,55.4,52.2,58,57,58.6,9.1,55.4,52.4,50.6,48.4,47,45.5,44.5,-164.5,8,46]
prior={'Yc':(.5,.1),'Xc':(-185.0,.1),'oc':(24.3,.2),'zc':(63.2,.15),'zp':(58.6,.12),'Xp':(-183.0,.12),'oP':(9.15,.15),'Xw':(-185.9,.3),'Xg':(-165,1),'yg':(8,5),'zgt':(45,5)}
cams={'2282':[-141,2,42.9,180,6,0,1],'2299':[-155,2,42.3,180,11,0,1],'2316':[-160,17,42.4,219,17,3,1]}
KN={'crest':(-164.45,.46,48.6),'capNse':(-163.6,5.0,46.75),'capNne':(-163.6,6.38,46.75),'capSse':(-163.6,-5.53,46.75),'capSne':(-163.6,-4.15,46.75),'capNnw':(-165.25,6.38,46.75),'medN':(-164.45,None,None)}
O['2299'].update({'crest':(1326,340),'capNse':(2134,529),'capNne':(2379,529),'capSse':(333,587),'capSne':(544,565)})
O['2316'].update({'capNse':(654,870),'capNne':(795,817),'capNnw':(960,882)})
O['2282'].update({'capNse':(1456,705),'capNne':(1512+22,705)})
FF=float(__import__('os').environ.get('FFAC','1'))
def resid(x,full=False):
    s=x[:len(names)]; P=build(s); r=[]; det=[]
    for i,(f,o) in enumerate(O.items()):
        c=x[len(names)+7*i:len(names)+7*i+7]
        for k,(u,v) in o.items():
            p=P[k] if k in P else KN[k]
            if p[2]=='v':
                zs=np.linspace(60,40,21); q=proj(np.array([(p[0],p[1],z) for z in zs]),c)*4; uu=np.interp(v,q[:,1],q[:,0]); e=[uu-u,0]
            elif p[1] is None:   # horizontal line: point on it at pixel u
                best=None; ys=np.linspace(-25,27,53); q=proj(np.array([(p[0],y,p[2]) for y in ys]),c)*4; vv=np.interp(u,q[:,0],q[:,1]); e=[0,vv-v]
            else:
                q=proj(np.array([p]),c)[0]*4; e=[q[0]-u if u is not None else 0,q[1]-v if v is not None else 0]
            w=.35 if k=='CR' and f=='2282' else 1
            r+=[w*e[0]/3,w*e[1]/3]; det.append((f,k,round(e[0],1),round(e[1],1)))
        r+=[(c[2]-GZ[f]-1.62)/.08,c[5]/1.5,(c[6]-FF)/.03]
    for k,(m,sg) in prior.items(): r.append((s[names.index(k)]-m)/sg)
    return (np.array(r),det) if full else np.array(r)
GZ={'2316':41.55,'2282':41.60,'2299':41.44}
if __name__=='__main__':
    x0=np.array(s0+sum(cams.values(),[]),float); q=least_squares(resid,x0,loss='soft_l1',x_scale=np.maximum(np.abs(x0)*.01,.1)); r,d=resid(q.x,True)
    for n,v in zip(names,q.x): print(n,round(v,2),end='  ')
    print(); [print(f,np.round(q.x[len(names)+7*i:len(names)+7*i+7],3)) for i,f in enumerate(O)]
    print([t for t in d if abs(t[2])>4 or abs(t[3])>4]); print('cost',q.cost)
    J=q.jac; C=np.linalg.pinv(J.T@J); sd=np.sqrt(np.diag(C)); print({n:round(v,2) for n,v in zip(names,sd)})
    json.dump({f:list(map(float,q.x[len(names)+7*i:len(names)+7*i+7])) for i,f in enumerate(O)},open('cams.json','w'))
