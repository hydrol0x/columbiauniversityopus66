import sys,collections
x0,x1,y0,y1=map(float,sys.argv[1:5]); D=collections.defaultdict(list)
for l in open('/tmp/claude-0/s/948675706019/scratchpad/uppercampus/robot.csv'):
    x,y,z,h=l.split(',') ; x=float(x);y=float(y)
    if x0-.1<x<x1+.1 and y0-.1<y<y1+.1: D[(round(x/.6-.5),round(y/.6-.5))].append((float(z),int(h)))
I=sorted({k[0] for k in D}); J=sorted({k[1] for k in D},reverse=True)
I=range(I[0],I[-1]+1)
print('      '+''.join('%3d'%round((i+.5)*.6) for i in I))
for j in range(J[0],J[-1]-1,-1):
    s=''
    for i in I:
        v=D.get((i,j))
        if not v: s+='  .'; continue
        z,h=max(v); s+=' '+('%2d'%(z-30) if h else '**')
    print('%6.1f'%((j+.5)*.6)+s)
