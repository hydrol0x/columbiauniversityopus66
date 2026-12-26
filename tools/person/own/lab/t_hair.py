from hair import *
R=[]
for n in sys.argv[1].split():
    s=pickle.load(open(L+'w/p_%s.pkl'%n,'rb')) if os.path.exists(L+'w/p_%s.pkl'%n) else begin(n)
    if not hasattr(s,'nod'): colour(s,log=lambda *a:0); head(s); pickle.dump(s,open(L+'w/p_%s.pkl'%n,'wb'))
    s.M,s.eye=cam_e(s,0); o=shell(s); im=s.im.copy(); N=len(im)
    if hasattr(o,'P'):
        n_=grid_normals(o.P); u=project(s.M,o.P,N); v=s.eye-o.P; f=(v*n_).sum(-1)>0
        for j in range(u.shape[0]):
            for i in range(u.shape[1]-1):
                if f[j,i] and f[j,i+1]: cv2.line(im,tuple(np.round(u[j,i,:2]).astype(int).tolist()),tuple(np.round(u[j,i+1,:2]).astype(int).tolist()),(0,255,0),1)
                if j and f[j,i] and f[j-1,i]: cv2.line(im,tuple(np.round(u[j,i,:2]).astype(int).tolist()),tuple(np.round(u[j-1,i,:2]).astype(int).tolist()),(0,255,0),1)
    R.append(np.vstack([cv2.resize(im,(480,480),interpolation=cv2.INTER_AREA),cv2.resize(cv2.applyColorMap((np.clip(o.H,0,1)*255).astype(np.uint8),cv2.COLORMAP_BONE),(480,480))]))
cv2.imwrite(L+'v.jpg',np.hstack(R)[...,::-1])
