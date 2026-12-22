import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
P=film.poses('tour'); print([k for k in range(600,640,2) if str(k) in P])
def grid(o,u0,z1,mm):
    for k in range(22):
        x=112.28-(74.67+3.357*(k-10.5))
        a=int((x-.64-u0)*1000/mm); b=int((x+.64-u0)*1000/mm)
        for z in (51.45,): c=int((z1-z)*1000/mm); d=int((z1-z-1.85)*1000/mm); cv2.rectangle(o,(a,d),(b,c),(255,0,255),1)
    return o
o=[]
for s in (610,612,614,616,618,620,622,634):
    if str(s) not in P: continue
    c=cam('tour',s); print(s,np.round(c,2)); o.append(grid(rect('tour',s,(112.28,195.38),180,50,76,45.6,54,14),50,54,14))
cv2.imwrite(S+'mudd4k/n1.jpg',np.vstack(o[:4])); cv2.imwrite(S+'mudd4k/n1b.jpg',np.vstack(o[4:]) if len(o)>4 else o[0])
