import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
o=[rect('drone2',s,(37.05,195.38),-90,-2,23,72,108,22,1) for s in (334,340,344)]
cv2.imwrite(S+'mudd4k/a2.jpg',np.hstack(o))
im=img('drone2',340); c=cam('drone2',340); film.lens('drone2'); film.size(3840,2160); uv=v.project(np.array([[37.05,184.,88.]]),c)[0][0]; print(uv); x,y=int(uv[0]),int(uv[1]); cv2.imwrite(S+'mudd4k/a2b.jpg',im[max(0,y-450):y+550,max(0,x-500):x+1100])
