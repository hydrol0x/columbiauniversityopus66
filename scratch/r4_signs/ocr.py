# video_match: finds and reads text in the film frames.  ocr.py FILM STEP OUT.tsv
import sys,os; B='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,B+'r4_signs/py12')
import cv2,numpy as np,glob
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
def init():
    global det,rec,chars; import onnxruntime as o; so=o.SessionOptions(); so.intra_op_num_threads=1; so.inter_op_num_threads=1; so.log_severity_level=3
    M=B+'r4_signs/whl/rapidocr_onnxruntime/models/'; det=o.InferenceSession(M+'ch_PP-OCRv3_det_infer.onnx',so,providers=['CPUExecutionProvider']); rec=o.InferenceSession(M+'ch_PP-OCRv3_rec_infer.onnx',so,providers=['CPUExecutionProvider']); chars=['']+rec.get_modelmeta().custom_metadata_map['character'].splitlines()+[' ']
def one(p):
    im=cv2.imread(p); 
    if im is None: return []
    k=im.shape[1]/3840; out=[]; W=2560; s=cv2.resize(im,(W,1440),interpolation=cv2.INTER_AREA); x=(s.astype(np.float32)/255-[.485,.456,.406])/[.229,.224,.225]; x=x.astype(np.float32).transpose(2,0,1)[None]
    m=det.run(None,{det.get_inputs()[0].name:x})[0][0,0]; b=(m>.3).astype(np.uint8); cs,_=cv2.findContours(b,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
    for c in cs:
        if len(c)<4 or cv2.contourArea(c)<30: continue
        (cx,cy),(w,h),a=cv2.minAreaRect(c)
        if w<h: w,h,a=h,w,a-90
        if a<-90: a+=180
        if a>90: a-=180
        if min(w,h)<4: continue
        r=1.6*w*h/(2*(w+h)); w+=2*r; h+=2*r; f=im.shape[1]/W; bx=cv2.boxPoints(((cx*f,cy*f),(w*f,h*f),a)); d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); n=np.array([-d[1],d[0]]); C=np.array([cx,cy])*f; w2,h2=w*f/2,h*f/2
        src=np.float32([C-d*w2-n*h2,C+d*w2-n*h2,C+d*w2+n*h2,C-d*w2+n*h2]); hh=48; ww=int(min(1200,max(48,hh*w/h))); P=cv2.getPerspectiveTransform(src,np.float32([[0,0],[ww,0],[ww,hh],[0,hh]])); t=cv2.warpPerspective(im,P,(ww,hh),flags=cv2.INTER_AREA)
        y=((t.astype(np.float32)/255-.5)/.5).transpose(2,0,1)[None]; q=rec.run(None,{rec.get_inputs()[0].name:y})[0][0]; i=q.argmax(1); pr=q.max(1); st=''; ps=[]; last=0
        for j,g in enumerate(i):
            if g and g!=last: st+=chars[g] if g<len(chars) else '?'; ps.append(pr[j])
            last=g
        if len(st)>=2 and np.mean(ps)>.55: out.append((st,float(np.mean(ps)),C[0]/k*1,C[1]/k,w*f/k,h*f/k,a))
    return out
if __name__=='__main__':
    f,step,o=sys.argv[1],int(sys.argv[2]),sys.argv[3]; L=sorted(glob.glob(f'{B}refvid/{f}/f_*.jpg'))[::step]
    with ProcessPoolExecutor(14,initializer=init) as ex, open(o,'w') as F:
        for p,r in zip(L,ex.map(one,L,chunksize=4)):
            s=(int(os.path.basename(p)[2:6])-1)*2
            for q in r: F.write(f'{f}:{s}\t{q[0]}\t{q[1]:.2f}\t{q[2]:.0f},{q[3]:.0f}\t{q[4]:.0f}x{q[5]:.0f}\t{q[6]:.0f}\n')
