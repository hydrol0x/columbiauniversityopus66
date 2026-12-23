# overlay plans on film frames: ov.py OUT VIEW U V W [scale]
import sys; sys.argv0=sys.argv; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad')
import json,cv2,numpy as np
a=sys.argv[1:]; sys.argv=['film.py']
import importlib.util
src=open('/tmp/claude-0/s/948675706019/scratchpad/film.py').read().split("\nif __name__")[0]
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0317480ab8ea0e40/tools')
import os; os.chdir('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0317480ab8ea0e40')
g={}
i=src.find('\na=sys.argv'); exec(src if i<0 else src[:i],g)
film,cam,view,v=g['film'],g['cam'],g['view'],g['v']
f,s=view(a[1]); im=film(f,s); c=cam(f,s); v.W,v.H=3840,2160
XC,YC=-86.5,.4
def plan(d):
    pts=[(d['E'],-d['A'])]; 
    pts=[(d['W'],-d['A']),(-d['X1'],-d['A'])]+([(-d['X1'],-d['Y3']),(-d['X3'],-d['Y3'])] if 'Y3' in d else [])+[(-d['X2'],-d['B']),(-d['PV'],-d['B']),(-d['PV'],-d['BP']),(d['PV'],-d['BP']),(d['PV'],-d['B']),(d['X2'],-d['B'])]+([(d['X3'],-d['Y3']),(d['X1'],-d['Y3'])] if 'Y3' in d else [])+[(d['X1'],-d['A']),(d['E'],-d['A'])]
    return pts+[(x,-y) for x,y in pts[::-1]]
old=dict(W=-12.57,A=6.36,X1=9.03,X2=7.04,B=8.35,PV=5.15,BP=8.6,E=17.82); new=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/earl2/bb.json'))['dims']
def draw(d,z,col):
    P=np.array([[x+XC,y+YC,z] for x,y in plan(d)]); uv,zz=v.project(P,c)
    for k in range(len(P)):
        j=(k+1)%len(P)
        if zz[k]>.5 and zz[j]>.5: cv2.line(im,tuple(int(q*16) for q in uv[k]),tuple(int(q*16) for q in uv[j]),col,1,cv2.LINE_AA,4)
def verts(d,z0,z1,col):
    P=np.array([[x+XC,y+YC,z] for x,y in plan(d) for z in (z0,z1)]); uv,zz=v.project(P,c)
    for k in range(0,len(P),2):
        if zz[k]>.5 and zz[k+1]>.5: cv2.line(im,tuple(int(q*16) for q in uv[k]),tuple(int(q*16) for q in uv[k+1]),col,1,cv2.LINE_AA,4)
if len(a)<=5 or a[5]!='none':
  for d,col in ((old,(0,255,255)),(new,(255,255,0))): draw(d,58.57,col); draw(d,49.06,col); verts(d,49.8,58.0,col)
u,w,W=map(int,a[2:5]); H=W*9//16; x0=max(0,min(3840-W,u-W//2)); y0=max(0,min(2160-H,w-H//2)); cr=im[y0:y0+H,x0:x0+W]; cr=cv2.resize(cr,(1800,int(1800*H/W)),interpolation=cv2.INTER_CUBIC); cv2.imwrite(a[0],cr,[1,88])
