import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
# parapet inner faces: north one seen from the south: plane y=198.6 facing south; west one x=30.62 facing east
o=[]
for s in (616,634,632,630,608):
    try: o.append(rect('tour',s,(30.0,198.62),0,0,16,45.9,47.6,8,.5))
    except Exception as e: print(s,e)
cv2.imwrite(S+'mudd4k/q1.jpg',np.vstack(o))
im=img('tour',634); cv2.imwrite(S+'mudd4k/q1b.jpg',cv2.resize(im,None,fx=.5,fy=.5)); im=img('tour',616); cv2.imwrite(S+'mudd4k/q1c.jpg',cv2.resize(im,None,fx=.5,fy=.5))
