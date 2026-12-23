import cv2,numpy as np
i=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/texstone/kc/conc492.jpg'); k=i.shape[1]/2000; lin=lambda c:np.where(c<=10.3,c/255/12.92,((np.maximum(c,1)/255+.055)/1.055)**2.4)
g=lambda x,y,w,h:np.median(i[int(y*k):int((y+h)*k),int(x*k):int((x+w)*k)].reshape(-1,3),0)[::-1]
for n,(a,b) in {'body':((450,340,200,80),(1450,360,200,120)),'top':((450,235,200,30),(1450,275,200,30)),'foot':((560,470,100,40),(1560,510,100,60))}.items(): f,o=g(*a),g(*b); print(n,'film',f.astype(int),'ours',o.astype(int),'film/ours',(lin(f)/lin(o)).round(2))
