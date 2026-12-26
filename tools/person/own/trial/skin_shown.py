import sys,struct,cv2,numpy as np,glob
sys.path.insert(0,'/work/face/plan')
import headfile_old_form as H
F='/work/face/'
M=H.mean('/work/face/plan/face.bin'); v=M['r'][0]['v']; p=v['p']; uv=v['uv']/65535.; piv=M['pivot']; print('pivots',piv)
ez=piv[:,2].mean(); face=v['x'][:,0]==0
ch=face&(np.abs(np.abs(p[:,1])-.036)<.010)&(np.abs(p[:,2]-(ez-.036))<.009)&(p[:,0]>piv[0,0]-.01); fo=face&(np.abs(p[:,1])<.018)&(np.abs(p[:,2]-(ez+.042))<.009)&(p[:,0]>piv[0,0]-.01); print('corners',ch.sum(),fo.sum())
lin=lambda c:np.where(np.asarray(c)/255.<.04045,np.asarray(c)/255./12.92,((np.asarray(c)/255.+.055)/1.055)**2.4)
det=cv2.FaceDetectorYN.create(glob.glob(F+'lab/dl/sf/*yunet*')[0],'',(320,320),.3)
def cheek(a):
    if max(a.shape[:2])<400: a=cv2.resize(a,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
    if max(a.shape[:2])>1000: s=1000/max(a.shape[:2]); a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    det.setInputSize((a.shape[1],a.shape[0])); f=det.detect(a)[1]
    if f is None: return None
    f=max(f,key=lambda q:q[2]*q[3]); e1,e2,n,m1,m2=[f[4+2*i:6+2*i] for i in range(5)]; w=np.linalg.norm(e2-e1); r=max(1,int(w*.13)); o=[]
    for c in ((e1+m1)/2+(e1-e2)*.05,(e2+m2)/2+(e2-e1)*.05,(e1+e2)/2-(np.array([0,1])*w*.45)): x,y=int(c[0]),int(c[1]); o.append(a[max(0,y-r):y+r+1,max(0,x-r):x+r+1].reshape(-1,3))
    return np.median(np.concatenate(o)[:,::-1],0)
R={}
for f in sorted((glob.glob(F+'plan/heads/*.head')+glob.glob('/work/face/plan/heads2/*.head'))):
    b=open(f,'rb').read(); n=struct.unpack_from('<H',b,6)[0]; t=f[-8:-5]
    for k in range(n):
        if b[8+k*12:12+k*12]==b'COLR': o,l=struct.unpack_from('<II',b,12+k*12); im=cv2.imdecode(np.frombuffer(b[o:o+l],'u1'),1)[...,::-1]
        if b[8+k*12:12+k*12]==b'TONE': o,l=struct.unpack_from('<II',b,12+k*12); tone=np.array(list(b[o:o+3]))
    q=np.concatenate([uv[ch],uv[ch],uv[fo]]); c=np.median(im[(q[:,1]*1024).astype(int).clip(0,1023),(q[:,0]*1024).astype(int).clip(0,1023)],0); ph=cheek(cv2.imread(glob.glob(F+'test/'+t+'_*.jpg')[0])); R[t]=(ph,c,tone)
    print(t,'photo',ph,'skin picture there',c,'TONE',tone,'| light: skin picture / photo %.2f, TONE / photo %.2f'%(lin(c).mean()/lin(ph).mean(),lin(tone).mean()/lin(ph).mean()))
    for g in sys.argv[1:]:
        for s in glob.glob(g%t):
            a=cv2.imread(s); h,w=a.shape[:2]
            if 'hd' in s or 'sunback' in s: a=a[int(h*.3):int(h*.56),int(w*.43):int(w*.57)]
            x=cheek(a)
            if x is not None: print('    ',s[-22:],x,'shown / photo %.2f, shown / skin picture %.2f'%(lin(x).mean()/lin(ph).mean(),lin(x).mean()/lin(c).mean()))
