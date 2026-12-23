# roi.py tour u,v,w,h(film) u,v,w,h(ours)  -> linear means and ratio; coordinates 1920x1080
import sys,cv2,numpy as np
a=cv2.imread('h1/tour_%04d.jpg'%int(sys.argv[1])); f=lambda s,o:(lambda q:(((a[o+q[1]:o+q[1]+q[3],q[0]:q[0]+q[2],::-1]/255.)**2.2).mean((0,1))))([int(k) for k in s.split(',')])
for i in range(2,len(sys.argv),2): A=f(sys.argv[i],0);B=f(sys.argv[i+1],1080); print(np.round(A,3),np.round(B,3),'film/ours',np.round(A/B,2))
