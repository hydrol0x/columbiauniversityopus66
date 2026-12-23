# film crops of the Curl, brightness lifted, with grid in mask coordinates
import sys; sys.argv=['x']
from ob import *
import pickle
Mk=pickle.load(open(D+'masks.pkl','rb')); G={}
for q,(M,m,c) in Mk.items():
    M2=M*2; o=cv2.warpAffine(img(q),M2,(1008,720),flags=cv2.INTER_AREA if M[0,0]<.5 else cv2.INTER_LINEAR); G[q]=o
    mm=cv2.resize(m,(1008,720),interpolation=0)>0; v_=o.astype(np.float32); lo,hi=np.percentile(v_[mm],[1,99]); s=np.clip((v_-lo)/(hi-lo),0,1)**.7*255; s=np.where(mm[...,None],s,v_*.5+60).astype(np.uint8)
    for k in range(0,504,50): cv2.putText(s,str(k),(2*k,10),0,.35,(0,255,255),1); cv2.line(s,(2*k,0),(2*k,719),(0,120,120),1)
    for k in range(0,360,50): cv2.putText(s,str(k),(0,2*k+10),0,.35,(0,255,255),1); cv2.line(s,(0,2*k),(1007,2*k),(0,120,120),1)
    cv2.putText(s,q,(300,700),0,.8,(0,255,255),2); cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/uris4k/w_%s.png'%q.replace(':',''),s)
