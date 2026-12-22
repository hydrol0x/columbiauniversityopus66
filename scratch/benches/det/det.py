# finds benches (COCO class 13) in the film frames; runs on the morningside machine.  det.py FILM STEP OUT
import sys,os,glob,json,cv2,numpy as np,onnxruntime as ort,concurrent.futures as cf,time
D=os.path.dirname(os.path.abspath(__file__)); S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'; p='/tmp/bench_rtdetr.onnx'
if not os.path.exists(p) or os.path.getsize(p)<170e6: open(p,'wb').write(b''.join(open(f,'rb').read() for f in sorted(glob.glob(D+'/part_*'))))
o=ort.SessionOptions(); o.intra_op_num_threads=4; o.log_severity_level=3
try: s=ort.InferenceSession(p,o,providers=[('CUDAExecutionProvider',{'gpu_mem_limit':int(1.1e9),'arena_extend_strategy':'kSameAsRequested'})])
except Exception as e: print('cpu',e); s=ort.InferenceSession(p,o,providers=['CPUExecutionProvider'])
print(s.get_providers(),[ (i.name,i.shape) for i in s.get_inputs()],[(i.name,i.shape) for i in s.get_outputs()],flush=True)
f,step,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; F=sorted(glob.glob(f'{S}{f}/f_*.jpg'))[::step]
def load(q):
    i=cv2.imread(q); h,w=i.shape[:2]; k=3840/w; i=i if w==3840 else cv2.resize(i,(3840,2160)); h=2160
    T=[(0,0,3840,2160)]+[(x,y,1400,1400) for y in (760,) for x in (0,1220,2440)]
    B=np.stack([cv2.cvtColor(cv2.resize(i[y:y+b,x:x+a],(640,640),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).transpose(2,0,1).astype(np.float32)/255 for x,y,a,b in T]); return q,T,B
R=[]; t0=time.time()
with cf.ThreadPoolExecutor(5) as ex:
    for n,(q,T,B) in enumerate(x for k in range(0,len(F),20) for x in ex.map(load,F[k:k+20])):
        r=s.run(None,{s.get_inputs()[0].name:B}); L,X=[a for a in r if a.shape[-1]!=4][0],[a for a in r if a.shape[-1]==4][0]; pr=1/(1+np.exp(-L)); sec=(int(q[-8:-4])-1)*2; got=[]
        for t,(x,y,a,b) in enumerate(T):
            for c in np.nonzero(pr[t,:,13]>.3)[0]: cx,cy,w,h=X[t,c]; got.append([float(pr[t,c,13]),x+(cx-w/2)*a,y+(cy-h/2)*b,x+(cx+w/2)*a,y+(cy+h/2)*b])
        got.sort(key=lambda g:-g[0]); keep=[]
        for g in got:
            def io(u,v): i=max(0,min(u[3],v[3])-max(u[1],v[1]))*max(0,min(u[4],v[4])-max(u[2],v[2])); return i/min((u[3]-u[1])*(u[4]-u[2]),(v[3]-v[1])*(v[4]-v[2]))
            if all(io(g,k)<.6 for k in keep): keep.append(g)
        R.append([sec,[[round(float(v),3) for v in g] for g in keep]])
        if n%100==0: print(f,n,len(F),round(time.time()-t0),flush=True)
json.dump(R,open(out,'w')); print('done',f,sum(len(r[1]) for r in R))
