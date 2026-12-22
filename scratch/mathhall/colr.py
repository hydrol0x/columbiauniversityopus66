import sys,os,cv2,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d68a25ee73d9825'; sys.path.insert(0,R+'/tools'); os.environ.setdefault('OMP_NUM_THREADS','1')
import video_match as V, re
M='/tmp/claude-0/s/948675706019/scratchpad/mathhall/'
src=open(R+'/src/world.h').read(); i=src.index('enum Mat'); names=[t.split('=')[0].strip()[2:] for t in re.sub(r'//.*','',src[i:src.index('};',i)]).split('{')[1].replace('\n',' ').split(',') if t.strip().startswith('M_') and '=' not in t or t.strip().startswith('M_')]
print(len(names))
CAM={'v2344':([-163.94,38.93,42.52,-32.37,13.15,49.2,-.98],'a_011.png'),'v412':([-35.27,37.12,47.09,196.19,8.6,55.5,-.66],'l_025.png')}
def lin(a): a=a/255.; return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
for n,(cam,f) in CAM.items():
    v=V.read(M+'shots/'+n); r=v.rgb; h,w=r.shape[:2]; V.W,V.H=640,360; a=V.undistort(cv2.imread(M+'v/'+f),cam[5],V.K1); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); V.W,V.H=w,h
    y,x=np.mgrid[0:h,0:w]; P=V.unproject(np.stack([x.ravel()+.5,y.ravel()+.5],1),v.z.ravel(),cam).reshape(h,w,3)
    m=(P[...,0]>-118.6)&(P[...,0]<-97.5)&(P[...,1]>17)&(P[...,1]<64.2)&(P[...,2]>41)
    for q in np.unique(v.id[...,0][m]):
        k=m&(v.id[...,0]==q); k=cv2.erode(k.astype(np.uint8),np.ones((3,3)))>0
        if k.sum()<150: continue
        A=np.median(lin(a[k][:,::-1].astype(float)),0); B=np.median(lin(r[k][:,::-1].astype(float)),0); nm=names[q] if q<len(names) else q; print(n,nm,k.sum(),'video',np.round(A,3),'render',np.round(B,3),'ratio',np.round(A/B,2), 'srgb v',np.median(a[k][:,::-1],0),'r',np.median(r[k][:,::-1],0))
