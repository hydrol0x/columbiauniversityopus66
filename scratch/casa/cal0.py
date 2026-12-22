import numpy as np, math, json
from scipy.optimize import least_squares
W,H=1853,2930
Yn,Ys,X=19.75,-10.4,149.15
L=[((370,730),(1610,1352)),((355,1503),(1675,1845)),((349,1989),(1725,2147)),((346.7,2128),(1737.5,2222))]
extraN=[(364,775),(358,1420),(355,1539),(344.5,2515)]; extraS=[(1668.5,1797)]
def R(yaw,pitch,roll):
    a,b,r=yaw,pitch,roll; f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); rt=np.array([math.sin(a),-math.cos(a),0]); up=np.cross(rt,f)
    return np.array([rt*math.cos(r)+up*math.sin(r), -(up*math.cos(r)-rt*math.sin(r)), f])
def proj(P,p):
    M=R(p[3],p[4],p[5]); q=(np.asarray(P)-p[:3])@M.T; return q[:,:2]/q[:,2:]*p[6]*1000+[W/2,H/2]
def res(v):
    p=v[:7]; z=v[7:]; r=[]
    for k,(a,b) in enumerate(L):
        uv=proj([[X,Yn,z[k]],[X,Ys,z[k]]],p); r+=list((uv-np.array([a,b])).ravel())
    # vertical edges: solve for z freely -> use distance to line
    for pts,y in ((extraN,Yn),(extraS,Ys)):
        a,b=proj([[X,y,42],[X,y,66]],p); d=(b-a)/np.linalg.norm(b-a)
        for q in pts: w=np.array(q)-a; r.append(w[0]*d[1]-w[1]*d[0])
    r.append((z[2]-47.1)*100)
    return np.array(r)
