# ov.py OUT VIEW x y w h scale : film cut-out with the rings of prof.json drawn on it
import sys,json,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/fountain'); import fit as t
F='/tmp/claude-0/s/948675706019/scratchpad/fountain/'; o,q=sys.argv[1:3]; x,y,w,h=map(int,sys.argv[3:7]); k=float(sys.argv[7]); cam=json.load(open(F+'cams.json'))[q]; c=t.C[t.V[q][0]] if q in t.V else t.C['E' if 'oct' in q else 'W']
im=cv2.imread(F+'u_'+q.replace(':','_')+'.jpg')[y:y+h,x:x+w]; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
P=json.load(open(F+'prof.json')); a=np.linspace(0,2*np.pi,361); 
def dr(X,col): uv=((t.proj(X,cam)-[x,y])*k); cv2.polylines(im,[np.round(uv*8).astype(np.int32)],False,col,1,cv2.LINE_AA,3)
for r,z in P['rings']: dr(np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.full(361,t.Z0+z)],1),(255,255,0))
for th in P.get('joints',[]): p=np.array(P['basin']); dr(np.stack([c[0]+p[:,0]*np.cos(th),c[1]+p[:,0]*np.sin(th),t.Z0+p[:,1]],1),(0,255,0))
cv2.imwrite(o,im,[1,93])
