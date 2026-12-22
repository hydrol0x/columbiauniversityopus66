"""plan.py OUT x0 y0 x1 y1 ppm : aerial with this work tree's ground surfaces outlined"""
import sys,os,json,struct,numpy as np,cv2
os.chdir('/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv; import subprocess
subprocess.run(['python3','oc.py','sgrounds/r/_pl.jpg',*a[2:7]],stdout=subprocess.DEVNULL); im=cv2.imread('sgrounds/r/_pl.jpg'); x0,y0,x1,y1,p=map(float,a[2:7])
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae980815f71cc2e63/'; sys.argv=['x']; sys.path.insert(0,W+'tools'); os.chdir(W); import campus_layout as CL
C=dict(brick=(60,60,255),lawn=(60,255,60),ivy=(0,160,0),mulch=(20,90,160),palestone=(255,255,255),granite=(255,255,0),limestone=(255,200,120),hex=(200,120,255))
import inspect
L=getattr(CL,'LAYERS',None) or getattr(CL,'SURFACES',None) or getattr(CL,'S',None)
print([k for k in dir(CL) if not k.startswith('_')][:200] if L is None else type(L))
