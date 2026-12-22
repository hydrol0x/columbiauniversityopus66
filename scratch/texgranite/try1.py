from gl import *
m=campus(); a=[]
for c in ((8,-65.6,45.1,90,-22,55),(-17,-62.4,45.0,6,-16,55),(6,-62.6,44.5,80,-45,50),(1.5,-59.6,46.0,100,-30,55)): a.append(show(render(m,c,800,450)[0]))
cv2.imwrite('t1.jpg',np.vstack([np.hstack(a[:2]),np.hstack(a[2:])]))
