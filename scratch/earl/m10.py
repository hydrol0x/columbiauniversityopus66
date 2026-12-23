from ph3 import *
p=np.load('ph3.npy'); c=Cam(p)
for yc in (-5.6,-5.3,-5.0,-4.84):
    print('cheek S face y',yc)
    for n,u,v in (('platform W top',2935,2680),('B1 corner top',3138,2645),('lamp plinth',3143,2632),('B2 corner top',3292,2728),('B3 corner top',3467,2820),('B3 corner bot',3467,2975)):
        q=c.on(1,yc,u,v); print('  %-16s x %.2f z %.2f'%(n,q[0],q[2]))
    x1,x2,x3=[c.on(1,yc,u,2700)[0] for u in (3138,3292,3467)]
    print('  E faces: B1 inner y %.2f  B2 inner y %.2f B3 inner y %.2f'%(c.on(0,x1,3257,2668)[1],c.on(0,x2,3418,2750)[1],c.on(0,x3,3598,2845)[1]), 'z tops',[round(c.on(0,x,u,v)[2],2) for x,u,v in ((x1,3200,2643),(x2,3400,2728),(x3,3598,2820))])
    # right cheek inner faces : first step corner
    print('  N cheek: B1 E face from y %.2f to %.2f ; B2 %.2f ; '%(c.on(0,x1,3917,2670)[1],c.on(0,x1,4020,2670)[1],c.on(0,x2,4112,2750)[1]))
    vs=[2661,2674,2686,2698,2709,2721,2732,2744,2756,2768,2780,2797]
