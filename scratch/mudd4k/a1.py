import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
for f,s in (('drone2',62),('drone2',64),('drone1',164),('drone2',60),('drone2',340)):
    try: print(f,s,np.round(cam(f,s),2),img(f,s).shape)
    except Exception as e: print(f,s,e)
o=[rect('drone2',62,(37.05,173.42),0,45,76,77,92,18,1),rect('drone1',164,(37.05,173.42),0,45,76,77,92,18,1)]
cv2.imwrite(S+'mudd4k/a1.jpg',np.vstack(o))
im=img('drone2',62); h,w=im.shape[:2]; print(w,h); cv2.imwrite(S+'mudd4k/a1b.jpg',cv2.resize(im[int(h*.30):int(h*.60),int(w*.48):int(w*.92)],None,fx=1.2,fy=1.2))
