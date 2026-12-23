from place import *
W=[l.split() for l in open(B+'where0.txt') if ' yaw ' in l]; C=[]
for w in W:
    n,x,y,z,yaw=w[0],float(w[1]),float(w[2]),float(w[3]),float(w[5])
    if abs(x)<120 and -240<y<200 and n in('stone_bench','fu_bench','se_bench'): C.append((x,y,yaw%180,'S2',n))
print(len(FR),'frames')
D=[]
for c in C:
    r=fit(c[:3],c[3],dimfree=False); 
    if r is None: print(c,'-- not seen'); continue
    print('%-12s %7.2f %7.2f %4.0f -> %7.2f %7.2f  moved %.2f  n %d rms %.2f  z %.2f'%(c[4],*c[:3],r['x'],r['y'],math.hypot(r['x']-c[0],r['y']-c[1]),r['n'],r['rms'],r['z']))
