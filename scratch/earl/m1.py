from ph3 import *
p=np.load('ph3.npy'); c=Cam(p)
us=[3021,3254.5,3522,3741]
def f(q,yc=None):
    x,yc,a,b=q; return [c.proj([(x,y,55)])[0,0]-u for y,u in zip((yc-a,yc-b,yc+b,yc+a),us)]
s=least_squares(f,[-67,.4,4.8,1.8]); print('cols',s.x,s.fun)
for u in (3885,3877): print('NE corner y at x=-66.18',c.on(0,-66.18,u,1674))
for u,v in ((2970,1600),(2974,1605),(3445,1407),(3445,1435),(3885,1674)): print(u,v,c.on(0,-66.18,u,v))
x=s.x[0]
print('col widths', [(c.on(0,x,a,1860)[1],c.on(0,x,b,1860)[1]) for a,b in ((2976,3066),(3211,3298),(3480,3565),(3700,3782))])
print('floor z, col base v2650',[c.on(0,x+.45,u,v)[2] for u,v in ((3021,2657),(3254,2660),(3522,2665),(3741,2668))])
