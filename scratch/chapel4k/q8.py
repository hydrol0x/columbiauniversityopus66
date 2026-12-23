import sys; from fit import *
# floor points in tour:898 (view pixels of 1817 wide picture)
k=3840/1817
for n,x,y in [('sign foot',990,850),('board foot L',18,898),('board foot R',150,890),('board base mid',85,890)]:
    p=on('tour:898',(x*k,y*k),2,46.51); print(n,np.round(p,2))
