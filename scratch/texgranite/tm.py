from gl import *
import time
m=campus(); c=(6,-62.9,44.75,82,-38,50); render(m,c,960,540); t=[]
for k in range(5): a=time.process_time(); render(m,c,960,540); t.append(time.process_time()-a)
print(OLD,np.round(sorted(t)[:3],2))
