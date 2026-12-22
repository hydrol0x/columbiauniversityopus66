import sys,os,json,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
P=json.load(open(S+'refvid/tour.poses.json')); v.FOV,v.K1,v.K2=55.5,-.08,.01
X0,X1,Y0,Y1,ST=-120,122,-90,82,.5
def gridz():
    f=S+'upground/gz.npy'
    if os.path.exists(f): return np.load(f)
    g=np.load(S+'furnald/gnd.npy'); g=g[(g[:,0]>X0)&(g[:,0]<X1)&(g[:,1]>Y0)&(g[:,1]<Y1)]
    w,h=int((X1-X0)/ST),int((Y1-Y0)/ST); i=((g[:,0]-X0)/ST).astype(int); j=((g[:,1]-Y0)/ST).astype(int); k=j*w+i; o=np.lexsort((g[:,2],k)); k,z=k[o],g[o,2]
    Z=np.full(w*h,np.nan); u,a,n=np.unique(k,return_index=True,return_counts=True)
    for q,s,c in zip(u,a,n): Z[q]=z[s+c//2]
    Z=Z.reshape(h,w)
    from scipy.ndimage import distance_transform_edt as D
    bad=~np.isfinite(Z); ii=D(bad,return_distances=False,return_indices=True); Z=Z[ii[0],ii[1]]; Z=cv2.medianBlur(Z.astype(np.float32),3); np.save(f,Z); return Z
def zat(x,y,Z=None):
    Z=gridz() if Z is None else Z; return cv2.remap(Z.astype(np.float32),((np.asarray(x)-X0)/ST-.5).astype(np.float32),((np.asarray(y)-Y0)/ST-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def img(s):
    i=cv2.imread(f'{S}refvid/tour/f_{int(s)//2+1:04d}.jpg'); v.W,v.H=3840,2160; return i if i.shape[1]==3840 else cv2.resize(i,(3840,2160),interpolation=cv2.INTER_CUBIC)
def und(i): v.W,v.H=3840,2160; return v.undistort(i,v.FOV,v.K1)
def grid(out,im,x0,y0,ppm,step=5):
    h,w=im.shape[:2]; x1,y1=x0+w/ppm,y0+h/ppm
    for g in np.arange(np.ceil(x0/step)*step,x1,step): a=int((g-x0)*ppm); cv2.line(im,(a,0),(a,h),(255,255,255) if g%10==0 else (150,150,150),1); cv2.putText(im,f'{g:g}',(a+2,14),0,.5,(0,255,0),1,cv2.LINE_AA)
    for g in np.arange(np.ceil(y0/step)*step,y1,step): a=int((y1-g)*ppm); cv2.line(im,(0,a),(w,a),(255,255,255) if g%10==0 else (150,150,150),1); cv2.putText(im,f'{g:g}',(2,a-3),0,.5,(0,255,0),1,cv2.LINE_AA)
    cv2.imwrite(out,im,[1,90])
