import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
V=[('tour',584),('tour',588),('kid',1160),('kid',1182),('feb21',720),('feb21',712)]
def grid(o,u0,z1,mm):
    # expected windows
    for k in range(5):
        x=74.67+3.357*(k-10.5)-37.05
        for z in (51.45,55.15,58.85,62.5): 
            a=int((x-.64-u0)*1000/mm); b=int((x+.64-u0)*1000/mm); c=int((z1-z)*1000/mm); d=int((z1-z-1.85)*1000/mm); cv2.rectangle(o,(a,d),(b,c),(255,0,255),1)
    return o
o=[grid(rect(f,s,(37.05,173.42),0,-.5,19,50.5,58,12.5),-.5,58,12.5) for f,s in V]
cv2.imwrite(S+'mudd4k/s1.jpg',np.vstack([np.hstack(o[k:k+2]) for k in (0,2,4)]))
