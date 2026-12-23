import sys,json,os,cv2,numpy as np
sys.path.insert(0,'tools'); import video_match as V
K=json.load(open(os.environ['POSES']))
u=lambda s:V.undistort(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)),V.FOV,V.K1)
def strip(s,xy,z0,z1,th=3):
    im=cv2.cvtColor(u(s),cv2.COLOR_BGR2GRAY).astype(np.float32); zs=np.arange(z0,z1,.02); acc=[]
    for x,y in xy: q,_=V.project(np.array([[x,y,z] for z in zs]),K[s]); q=q.astype(np.float32); acc.append(cv2.remap(im,q[None,:,0],q[None,:,1],cv2.INTER_CUBIC)[0])
    a=np.median(acc,0); b=cv2.GaussianBlur(a[None],(41,1),0)[0]; d=b-a; return [round(float(zs[i]),2) for i in range(9,len(zs)-9) if d[i]==d[i-9:i+10].max() and d[i]>th]
