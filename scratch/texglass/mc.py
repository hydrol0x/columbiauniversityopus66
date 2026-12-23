# mc.py LIST OUTDIR : many cut-outs film | ours at 4K with one engine. Lines: NAME VIEW U V W [H]  (uses tools/video_match.py and morningside, so slot sends it to the graphics machine)
import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F,cv2,numpy as np
L=[l.split() for l in open(sys.argv[1]) if l.strip() and l[0]!='#']; O=sys.argv[2]; os.makedirs(O,exist_ok=True); by={}
for l in L: by.setdefault(l[1],[]).append(l)
F.size(3840,2160); e=None
for q,ls in by.items():
    f,s=F.view(q); fi=F.film(f,s); F.size(3840,2160); e=e or F.v.Engine('/tmp/mc%d'%os.getpid(),tex=2048,frames=14); r=e.shot('s',F.cam(f,s),F.preset(f,s)).rgb
    cv2.imwrite(f'{O}/o_{f}_{int(s):04d}.jpg',cv2.resize(r,(1920,1080),interpolation=cv2.INTER_AREA),[1,90])
    for l in ls:
        U,V,w=map(int,l[2:5]); h=int(l[5]) if len(l)>5 else w*3//4; x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),max(0,2160-h)); cv2.imwrite(f'{O}/{l[0]}.jpg',np.hstack([fi[y:y+h,x:x+w],r[y:y+h,x:x+w]]),[1,93])
e.close()
