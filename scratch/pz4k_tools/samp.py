"""samp.py DIR[,DIR] VIEW U,V,W,H ...   mean sRGB of patches: film, then each render"""
import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S)
import film,cv2,numpy as np
import sys as _s; _s.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/pz4k_tools'); import pzfix
f,s=film.view(sys.argv[2]); I=[film.film(f,s)]+[cv2.imread(f'{d}/{f}_{s}.jpg') for d in sys.argv[1].split(',')]
lin=lambda c:((c/255.)**2.2)
for q in sys.argv[3:]:
    u,v,w,h=map(int,q.split(',')); r=[i[v:v+h,u:u+w].reshape(-1,3)[:,::-1] for i in I]; m=[lin(x.astype(float)).mean(0)**(1/2.2)*255 for x in r]; print(q,' | '.join('%3d %3d %3d'%tuple(x) for x in m),'  film/ours lin',' '.join('%.2f'%t for t in lin(m[0])/lin(m[-1])))
