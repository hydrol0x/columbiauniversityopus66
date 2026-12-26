import cv2,glob,numpy as np,os
import subprocess
m=subprocess.run("find /work/rel/face -name '*sface*.onnx' -o -name '*yunet*.onnx' | grep -v plan_tmp",shell=True,capture_output=True,text=True).stdout.split(); y=[q for q in m if 'yunet' in q][0]; s=[q for q in m if 'sface' in q][0]
det=cv2.FaceDetectorYN.create(y,'',(320,320),.5); rec=cv2.FaceRecognizerSF.create(s,'')
def feat(a):
    k=640/max(a.shape[:2]); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); det.setInputSize((a.shape[1],a.shape[0])); f=det.detect(a)[1]
    if f is None: return None
    f=max(f,key=lambda q:q[2]*q[3]); v=rec.feature(rec.alignCrop(a,f)).ravel(); return v/np.linalg.norm(v)
P={}
for d in ('../test','../held'):
    for f in sorted(glob.glob(d+'/[th][0-9][0-9]_*.jpg')): v=feat(cv2.imread(f)); P[os.path.basename(f)[:3]]=v
P={k:v for k,v in P.items() if v is not None}; K=list(P); print(len(K),'photographs')
for d,t,crop in (('o1','front',None),('o1','half',None),('o2','sun',None),('o2','far',(265,455))):
    R=[]
    for f in sorted(glob.glob('%s/*_%s.png'%(d,t))):
        n=os.path.basename(f)[:3]; a=cv2.imread(f); a=a[crop[0]+20:crop[1]+20,crop[0]:crop[1]] if crop else a; v=feat(a)
        if v is None: R.append((n,'no face found')); continue
        c=sorted(((float(v@P[k]),k) for k in K),reverse=True); me=float(v@P[n]); R.append((n,'%.2f'%me,'place %d'%([k for _,k in c].index(n)+1)))
    print(t,'first',sum(r[-1]=='place 1' for r in R),'of',len(R),'mean %.2f'%np.mean([float(r[1]) for r in R if r[1][0]!='n']),R)
