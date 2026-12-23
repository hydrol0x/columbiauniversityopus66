# med.py VIEW DIR label fx fy ox oy r ... : median colours of a film patch and of ours
import cv2,sys,numpy as np
O='/tmp/claude-0/s/948675706019/scratchpad/plaza/'; v=sys.argv[1].replace(':','_'); f=cv2.imread(O+'film/'+v+'.jpg'); o=cv2.imread(O+sys.argv[2]+'/'+v+'.jpg'); a=sys.argv[3:]
def lin(c): c=np.array(c)/255.; return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
for i in range(0,len(a),6):
    n=a[i]; fx,fy,ox,oy,r=map(int,a[i+1:i+6]); m=lambda I,x,y:np.median(I[max(0,y-r):y+r,max(0,x-r):x+r].reshape(-1,3),0)[::-1]
    A=m(f,fx,fy); B=m(o,ox,oy); print('%-14s film %s ours %s  film/ours linear %s'%(n,A.astype(int),B.astype(int),np.round(lin(A)/np.maximum(lin(B),1e-4),2)))
