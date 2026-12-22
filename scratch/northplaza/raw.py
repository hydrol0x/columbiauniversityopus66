# undistorted 4K film frames into k4/ (no render)
import sys,os,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F; F.lens('tour')
for s in sys.argv[1:]:
    p=f'k4/tour_{s}_film.jpg'
    if not os.path.exists(p): cv2.imwrite(p,F.film('tour',s),[1,93]); print(p)
