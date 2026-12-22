import sys,collections
x0,x1,y0,y1=map(float,sys.argv[1:5]); D=collections.defaultdict(list)
for l in open('/tmp/claude-0/s/948675706019/scratchpad/uppercampus/robot.csv'):
    x,y,z,h=l.split(',') ; x=float(x);y=float(y)
    if x0-1<x<x1+1 and y0-1<y<y1+1: D[(round(x/.6-.5),round(y/.6-.5))].append((float(z),int(h),x,y))
E=[]
for (i,j),v in D.items():
    for z,h,x,y in v:
        if not h: continue
        for d in ((1,0),(-1,0),(0,1),(0,-1)):
            for z2,h2,x2,y2 in D.get((i+d[0],j+d[1]),[]):
                if not h2 and z-z2>1.5: E.append((x,y,z,x2,y2,z2))
print(len(E)); 
for e in E[:int(sys.argv[5]) if len(sys.argv)>5 else 40]: print('from (%.1f %.1f %.2f) to (%.1f %.1f %.2f)'%e)
