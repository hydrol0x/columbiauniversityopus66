import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S)
import film, cv2, os
# raws.py OUTDIR VIEW,U,V,W[,H] ...
o=sys.argv[1]; os.makedirs(o,exist_ok=True); c={}
for a in sys.argv[2:]:
    p=a.split(','); f,s=film.view(p[0]); U,V,W=map(int,p[1:4]); H=int(p[4]) if len(p)>4 else W*9//16
    if (f,s) not in c: c={(f,s):film.film(f,s)}
    i=c[(f,s)]; x=max(0,min(3840-W,U-W//2)); y=max(0,min(2160-H,V-H//2)); cv2.imwrite(f'{o}/{f}_{s}_{U}_{V}.jpg',i[y:y+H,x:x+W],[1,93])
