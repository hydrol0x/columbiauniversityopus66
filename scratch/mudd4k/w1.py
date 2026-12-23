import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
# west wall: seen from outside (from -x), right = -y: yaw=-90, u = 195.38 - y
o=[rect('tour',s,(37.05,195.38),-90,-1,23,45.8,53.8,14) for s in (600,608,634,636,638,640,644,646,648)]
cv2.imwrite(S+'mudd4k/w1a.jpg',np.vstack(o[:3])); cv2.imwrite(S+'mudd4k/w1b.jpg',np.vstack(o[3:6])); cv2.imwrite(S+'mudd4k/w1c.jpg',np.vstack(o[6:]))
