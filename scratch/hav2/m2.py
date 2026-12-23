from meas import *
from ort import ort
C='/tmp/claude-0/s/948675706019/scratchpad/hav2/c/'
ort('tour:502','x',-98.45,102,136,40,76,18,2.,out=C+'ce502.jpg')
ort('tour:528','x',-54.78,100,124,40,72,14,2.,out=C+'we528.jpg')
ort('drone1:182','x',-54.78,100,124,40,72,14,2.,out=C+'we182.jpg')
ort('drone1:176','x',-54.78,100,124,40,72,14,2.,out=C+'we176.jpg')
for q in ['tour:502','tour:506','tour:528','drone1:176','drone1:182','drone2:108']: print(q,[round(x,3) for x in cam(q)])
