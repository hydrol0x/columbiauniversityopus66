import json,sys; from cam import *
Q=[((282.75,-90.1,59.66),(379,97)),((282.75,-66.0,59.66),(1069,520)),((248.1,-90.1,72.88),(125,402)),((283.45,-90.75,58.40),(357,116)),((283.45,-65.3,58.40),(1101,556)),((270.4,-90.75,58.4),(209,466)),((231.9,-90.1,72.88),(97,560))]
P=np.array([q[0] for q in Q]); U=np.array([q[1] for q in Q],float)
def proj(X,x):
    X=np.atleast_2d(np.array(X,float)); q=(X-x[:3])@v.basis(x[3],x[4],x[5]).T; return q[:,:2]/q[:,2:]*x[6]+[640,x[7]]
def ray(x,u,w): d=np.array([(u-640)/x[6],(w-x[7])/x[6],1])@v.basis(x[3],x[4],x[5]); return d
if __name__=='__main__':
    best=None
    for yaw in (110,130,150):
        for f in (700,1000):
            r=least_squares(lambda x:np.r_[(proj(P,x)-U).ravel(),x[4]*3,x[5]*5,(x[2]-42.3)*20],[297,-105,42.6,yaw,0,0,f,900],loss='soft_l1',f_scale=5,x_scale=[1,1,1,.5,.5,.5,20,20])
            if best is None or r.cost<best.cost: best=r
    x=best.x; print(best.cost,np.round(x,2)); print(np.round(proj(P,x)-U,1).tolist()); json.dump(x.tolist(),open('pp.json','w'))
    im=cv2.imread('ph/pres_1280.jpg')
    def rect(ax,val,a0,a1,z0,z1,mm):
        n=int(abs(a1-a0)*1000/mm); h=int((z1-z0)*1000/mm); G=np.stack(np.meshgrid(np.linspace(a0,a1,n),np.linspace(z1,z0,h)),-1).reshape(-1,2); X=np.zeros((len(G),3)); X[:,'xy'.index(ax)]=val; X[:,1-'xy'.index(ax)]=G[:,0]; X[:,2]=G[:,1]
        m=proj(X,x).reshape(h,n,2).astype(np.float32); return cv2.remap(im,m[...,0],m[...,1],cv2.INTER_CUBIC)
    from strip import grid
    cv2.imwrite('pE.jpg',grid(rect('x',282.75,-91,-65,40.5,60.5,16),-91,-65,40.5,60.5,16),[1,92]); cv2.imwrite('pS.jpg',grid(rect('y',-90.1,270,284,40.5,60.5,16),270,284,40.5,60.5,16),[1,92])
    cv2.imwrite('pW.jpg',grid(rect('x',248.1,-91,-55,44,74,24),-91,-55,44,74,24),[1,92])
