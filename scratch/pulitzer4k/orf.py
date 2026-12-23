"""orf.py OUT VIEW FACE C A0 A1 Z0 Z1 MM : film only, square on"""
import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S); sys.path.insert(0,S+'/pz4k_tools')
import film,cv2
import sys as _s; _s.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/pz4k_tools'); import pzfix
from ortho import ortho,grid
o,q,face=sys.argv[1:4]; C,a0,a1,z0,z1,mm=map(float,sys.argv[4:10]); f,s=film.view(q); c=film.cam(f,s); print('cam',[round(float(v),2) for v in c][:6]); i=grid(ortho(film.film(f,s),c,face,C,a0,a1,z0,z1,mm),face,a0,a1,z0,z1,mm); print(i.shape); cv2.imwrite(o,i,[1,92])
