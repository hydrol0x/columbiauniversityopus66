import numpy as np, json, sys
from scipy.optimize import least_squares
# camera: x,y,z,yaw(deg),pitch,roll,f,v0 ; u0 fixed
W={'A':(5149,4061),'B':(5034,4010)}
def proj(c,P,im):
    x,y,z,yaw,pit,rol,f,v0=c; a,b,r=np.radians([yaw,pit,rol]); fw=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)]); rt=np.array([np.sin(a),-np.cos(a),0]); up=np.cross(rt,fw)
    d=np.asarray(P,float)-[x,y,z]; X,Y,Z=d@rt,d@up,d@fw; u=X/Z*f; v=-Y/Z*f; cr,sr=np.cos(r),np.sin(r); return np.stack([cr*u-sr*v+W[im][0]/2,sr*u+cr*v+v0],-1),Z
def back(c,im,uv,plane,val):
    """pixel to plane 'x'/'y' = val"""
    x,y,z,yaw,pit,rol,f,v0=c; a,b,r=np.radians([yaw,pit,rol]); fw=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)]); rt=np.array([np.sin(a),-np.cos(a),0]); up=np.cross(rt,fw)
    q=np.asarray(uv,float)-[W[im][0]/2,v0]; cr,sr=np.cos(r),np.sin(r); u=cr*q[...,0]+sr*q[...,1]; v=-sr*q[...,0]+cr*q[...,1]; d=u[...,None]/f*rt-v[...,None]/f*up+fw; k={'x':0,'y':1,'z':2}[plane]; t=(val-np.array([x,y,z])[k])/d[...,k]; return np.array([x,y,z])+d*t[...,None]
G0=dict(xW=100.6,xC=100.12,xE=117.8,yS=17.25,yN=63.45,y1=27.8,y2=52.9,o=.75,zb=62.8,zp=47.0,xP=105.97,yP1=35.44,yP2=45.23,zP=72.38,xh=108.05,yh1=28.45,yh2=52.2,zmid=64.,zt=68.02,ze=67.37,zc=74.35)
PR=dict(xP=(105.97,.08),yP1=(35.44,.06),yP2=(45.23,.06),zP=(72.38,.04),xh=(108.05,.1),yh1=(28.45,.05),yh2=(52.2,.05),zt=(68.02,.05),ze=(67.37,.05),zc=(74.36,.04))
def cons(g):
    X=[]
    def a(im,P,uv,s=3): X.append((im,P,uv,s))
    N=None
    # A
    a('A',(g['xW'],g['yN'],g['zb']),(1027.5,1577)); a('A',(g['xW'],g['yS'],g['zb']),(4128,1568)); a('A',(g['xW'],g['yN'],g['zp']),(1031,2650)); a('A',(g['xW'],g['yS'],g['zp']),(4136,2641))
    a('A',(g['xC'],g['y2'],g['zb']),(1723,1567)); a('A',(g['xC'],g['y1'],g['zb']),(3428,1563))
    a('A',(g['xh'],g['yh2'],74),(1848,N)); a('A',(g['xh'],g['yh1'],74),(3297,N)); a('A',(g['xP'],g['yP2'],g['zP']),(2257,1080)); a('A',(g['xP'],g['yP1'],g['zP']),(2888,1079))
    a('A',(g['xW']-g['o'],g['yN']+g['o'],67.4),(961,N)); a('A',(g['xW']-g['o'],g['yS']-g['o'],67.4),(4189,N))
    a('A',(g['xW'],g['yN'],g['zmid']),(1026.5,1400)); a('A',(g['xW'],g['yS'],g['zmid']),(4127,1392))
    w=g['xW']-g['o']; c=g['xC']-g['o']; ym=(g['yS']+g['yN'])/2
    a('A',(c,ym+.0,g['zt']),(N,1223)); a('A',(w,60.3,g['zt']),(N,1234)); a('A',(w,20.4,g['zt']),(N,1227)); a('A',(c,ym,g['ze']),(N,1273)); a('A',(w,60.3,g['ze']),(N,1284)); a('A',(w,20.4,g['ze']),(N,1278))
    a('A',(g['xh']+.1,g['yh2'],g['zc']),(N,1002)); a('A',(g['xh']+.1,g['yh1'],g['zc']),(N,997))
    # B
    a('B',(g['xW'],g['yS'],g['zb']),(3152,1418)); a('B',(g['xE'],g['yS'],g['zb']),(4209,1504)); a('B',(g['xC'],g['y1'],g['zb']),(2841,1600)); a('B',(g['xW'],g['y1'],g['zb']),(2877,1601)); a('B',(g['xW'],g['yN'],g['zb']),(2353,1945),4)
    a('B',(g['xW'],g['yS'],g['zp']),(3160,2590)); a('B',(g['xE'],g['yS'],g['zp']),(4241,2588)); a('B',(g['xC'],g['y1'],g['zp']),(2842,2594)); a('B',(g['xW'],g['y1'],g['zp']),(2875,2594))
    return X
def lid(g):
    # lidar edges of the eaves: value, sigma
    o=g['o']; return [(g['yN']+o-64.25)/.08,(g['yS']-o-16.45)/.08,(g['xE']+o-118.55)/.1,(g['xW']-o-99.9)/.1,(g['xC']-o-99.35)/.1]
K=list(G0); 
def unpack(p): g=dict(zip(K,p[:len(K)])); return g,p[len(K):len(K)+8],p[len(K)+8:]
def res(p,lidar=True):
    g,a,b=unpack(p); r=[(g[k]-v)/s for k,(v,s) in PR.items()]+(lid(g) if lidar else [])
    for im,P,uv,s in cons(g):
        q,_=proj(a if im=='A' else b,P,im); 
        if uv[0] is not None: r.append((q[0]-uv[0])/s)
        if uv[1] is not None: r.append((q[1]-uv[1])/s)
    r+=[(a[2]-47.0)/.4,(a[4])/1.,(b[4])/2.,a[5]/1.,b[5]/1.]; return np.array(r)
if __name__=='__main__':
    best=None
    for f in (4000,4800):
      for d in (58,68):
        p0=np.r_[[G0[k] for k in K],[100-d,43,49.5,0,0,0,f,2450],[72,-22,48.5,57,0,0,f,2500]]
        for sc in (30,1):
            r=least_squares(res,p0,loss='soft_l1',f_scale=sc,x_scale='jac',max_nfev=400); p0=r.x
        if best is None or r.cost<best.cost: best=r
        print(f,d,round(r.cost,2))
    g,a,b=unpack(best.x); print({k:round(v,3) for k,v in g.items()}); print('A',a.round(3)); print('B',b.round(3)); 
    J=best.jac; cov=np.linalg.pinv(J.T@J); print('sd',{k:round(float(np.sqrt(cov[i,i])),3) for i,k in enumerate(K)},np.sqrt(np.diag(cov))[len(K):].round(2))
    for im,P,uv,s in cons(g): q,_=proj(a if im=='A' else b,P,im); print(im,np.round(P,2),uv,(q-[uv[0] if uv[0] else q[0],uv[1] if uv[1] else q[1]]).round(1))
    print('lidar',np.round(lid(g),2)); json.dump(dict(g=g,A=a.tolist(),B=b.tolist()),open('bun.json','w'))
