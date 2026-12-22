import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
for s in (636,640,600): 
    a,b=(6.4,15.6) if s==636 else (5,14.2) if s==640 else (-.4,8.8)
    cv2.imwrite(S+f'mudd4k/w2_{s}.jpg',rect('tour',s,(37.05,195.38),-90,a,b,45.9,53.6,5,.5))
