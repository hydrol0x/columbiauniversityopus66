from pnp import *
def vp(lines):
    A=[]
    for l in lines:
        p=(und(l)-[320,180])/F0; c=p.mean(0); u,s,v=np.linalg.svd(p-c); n=v[1]; A.append([*n,-n@c])
    A=np.array(A); u,s,v=np.linalg.svd(A[:,:]); h=v[2]; x=h[:2]/h[2]; return x*F0+[320,180], (A@np.r_[x,1])*F0
if __name__=='__main__':
    L=[[(0,233),(140,209.6),(268,188.4)],[(0,275),(128,235.6),(268,201)],[(60,302),(172,258),(268,216)],[(52,9),(143,50),(200,80),(235,94)],[(202,16),(249,53)],[(30,188),(168,181),(200,177.6),(249,176.4)]]
    p,r=vp(L); print(p,r)
    q=(p-[320,180])/F0; print('yaw offset deg',np.degrees(np.arctan(q[0])),'pitch',np.degrees(np.arctan(q[1])))
