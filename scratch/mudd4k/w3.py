import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
o=[rect('tour',s,(37.05,195.38),-90,12.5,23,45.8,51.8,7,.5) for s in (636,638,644,646)]
cv2.imwrite(S+'mudd4k/w3a.jpg',np.vstack(o[:2])); cv2.imwrite(S+'mudd4k/w3b.jpg',np.vstack(o[2:]))
cv2.imwrite(S+'mudd4k/w3c.jpg',np.hstack([rect('tour',608,(37.05,195.38),-90,-.6,3,45.8,51.8,5,.5),rect('tour',640,(37.05,195.38),-90,5,9.8,45.8,51.8,5,.5)]))
