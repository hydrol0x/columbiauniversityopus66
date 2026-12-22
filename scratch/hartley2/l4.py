import numpy as np
A=np.load('pts.npy'); x,y,z=A[:,0],A[:,1],A[:,2]
P=lambda q,p=(5,25,50,75,95): np.round(np.percentile(q,p),2) if len(q) else None
print('ridge H x profile y -164.5..-167 (between dormers?)')
for d,b in ((0,'H'),(-50.42,'W')):
    for y0,y1 in ((-160.4,-158.8),(-172.8,-171.4)):
        print(b,y0,[ (round(xx,1),float(np.median(z[(x>=xx)&(x<xx+.4)&(y>y0+d)&(y<y1+d)&(z>66)])) if ((x>=xx)&(x<xx+.4)&(y>y0+d)&(y<y1+d)&(z>66)).any() else None) for xx in np.arange(104,119,.4)])
    # wing S profile along y at x 100..102.5 (no dormers at west tip?)
    print(b,'wing S y-profile x112.5-114',[(round(yy,1),round(float(np.median(z[(y>=yy+d)&(y<yy+.4+d)&(x>112.4)&(x<113.4)&(z>66)])),2)) for yy in np.arange(-188.6,-180,.4) if ((y>=yy+d)&(y<yy+.4+d)&(x>112.4)&(x<113.4)&(z>66)).any()])
    print(b,'wing S x-profile y -182..-180',[(round(xx,1),round(float(np.median(z[(x>=xx)&(x<xx+.4)&(y>-181.6+d)&(y<-180.4+d)&(z>66)])),2)) for xx in np.arange(97,105,.4) if ((x>=xx)&(x<xx+.4)&(y>-181.6+d)&(y<-180.4+d)&(z>66)).any()])
# east eave rim
for xx in np.arange(116,119,.2):
    s=(x>=xx)&(x<xx+.2)&(y<-146)&(y>-186)&(z>64); print('E',round(xx,1),s.sum(),P(z[s],(10,50,90)))
