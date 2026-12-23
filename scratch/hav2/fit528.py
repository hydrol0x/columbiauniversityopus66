import sys; sys.argv=['x']; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hav2')
from rf import *
from scipy.optimize import least_squares
L=np.load('/tmp/claude-0/s/948675706019/scratchpad/hav2/lid.npy')
def fit(q,full,vert,fov=False):
    c0=np.array(cam(q),float); setl(q); rad=abs(c0[3])<7
    P=np.array([p[0] for p in full],float); U=np.array([p[1] for p in full],float)
    def res(a):
        c=c0.copy(); c[:5]=a[:5]; c[6]=a[5]
        if fov: c[5]=a[6]
        uv,_=v.project(P,list(c)); r=list(((uv-U)/3).ravel())
        for (x,y,z),u in vert: uu,_=v.project(np.array([[x,y,z]]),list(c)); r.append((uu[0][0]-u)/3)
        return np.array(r)
    s=least_squares(res,[*c0[:5],c0[6]]+([c0[5]] if fov else []),loss='soft_l1'); c=c0.copy(); c[:5]=s.x[:5]; c[6]=s.x[5]
    if fov: c[5]=s.x[6]
    print(q,'moved',(c-c0).round(3),'res px',(res(s.x)*3).round(0)); return list(map(float,c))
if __name__=='__main__':
    m=(L[:,0]>-55.3)&(L[:,0]<-54.95)&(L[:,2]>68.6)&(L[:,2]<68.9)&(L[:,1]<104); print('rim S end y',np.sort(L[m][:,1])[:6].round(2))
    m=(L[:,0]>-54.6)&(L[:,0]<-54.0)&(L[:,2]>67.6)&(L[:,2]<68.1)&(L[:,1]<104)&(L[:,1]>99); print('roll S end y',np.sort(L[m][:,1])[:8].round(2))
    ys=float(np.sort(L[(L[:,0]>-55.3)&(L[:,0]<-54.95)&(L[:,2]>68.6)&(L[:,2]<68.9)&(L[:,1]<104)&(L[:,1]>99)][:,1])[0])
    full=[((-55.0,122.95,68.78),(1266,192)),((-77.3,122.95,68.78),(1954,760)),((-55.0,ys,68.78),(450,553))]
    vert=[((-54.78,123.0,60),None)]
    vert=[((-54.78,123.03,55),1158),((-54.78,123.03,49),1122),((-54.74,98.64,60),332),((-77.5,123.03,66.8),1957)]
    c=fit('tour:528',full,vert); OV['tour:528']=c; print(c)
    print('corner under roll',X('tour:528',-54.78,(1259,279)),'roll S',X('tour:528',-54.78,(406,600)))
    for z in (47.5,53,59,66,67.5): print(z,proj('tour:528',[(-54.78,123.03,z)])[0])
