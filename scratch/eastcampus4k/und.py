import sys,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F
for q in sys.argv[1:]:
    f,s=F.view(q); cv2.imwrite(f'und/{f}{s}.jpg',F.film(f,s),[1,96])
