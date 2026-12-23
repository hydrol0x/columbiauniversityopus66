#!/bin/bash
cd /tmp/claude-0/s/948675706019/scratchpad/st; R=/tmp/claude-0/s/948675706019/scratchpad/refvid/alumni
python3 rs.py al 1280 720 $(python3 - <<'P'
import math
XC,Y,Z=-.15,-52.25,46.90; R='/tmp/claude-0/s/948675706019/scratchpad/refvid/alumni/'
def L(n,p,a,f,im): v=[b-c for b,c in zip(a,p)]; print('%s=%.3f,%.3f,%.3f,%.2f,%.2f,%.1f@%s%s'%(n,XC+p[0],Y+p[1],Z+p[2],math.degrees(math.atan2(v[1],v[0])),math.degrees(math.atan2(v[2],math.hypot(v[0],v[1]))),f,R,im))
L('a121',(.02,-1.95,1.18),(.02,0,1.62),58,'f_0121.jpg'); L('a119',(.22,-1.05,1.75),(0,0,2.0),27,'f_0119.jpg'); L('a110',(-1.05,-1.30,1.28),(.12,0,1.68),50,'f_0110.jpg'); L('a117',(0,-3.6,.95),(0,0,.72),21,'f_0117.jpg'); L('a113',(0,2.0,2.05),(0,0,1.8),54,'f_0113.jpg'); L('a122',(0,12,2.6),(0,0,1.2),14,'f_0122.jpg')
P
) 256
