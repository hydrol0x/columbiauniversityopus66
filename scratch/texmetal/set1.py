import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/texmetal'); import mini,numpy as np,cv2,os
out=sys.argv[1]; pick=sys.argv[2].split(',') if len(sys.argv)>2 else ['alma','lion','jeff','cand','urn','lionc']; tex=int(os.environ.get('TEX',1024)); fr=int(os.environ.get('FR',4)); Q=mini.quad; K=int(os.environ.get('SZ',560))
floor=('q',Q('M_GRANITE',(0,0,-.01),(4,0,0),(0,4,0),(255,255,255)),None)
SC=dict(alma=([('m','alma_mater',[0,0,0,0,1])],(0,-6.6,1.6,90,6,36)),lion=([('m','scholars_lion',[0,0,0,90,1])],(.6,-3.6,1.7,98,-3,46)),lionc=([('m','scholars_lion',[0,0,0,90,1])],(-1.0,-1.6,1.9,90,-2,40)),jeff=([('m','jefferson',[0,0,0,0,1])],(0,-4.6,1.8,90,17,34)),cand=([('m','candelabra',[0,0,0,0,1])],(0,-3.6,1.0,90,8,50)),urn=([('m','low_urn',[0,0,0,0,1])],(0,-3.4,1.4,90,-4,42)),almac=([('m','alma_mater',[0,0,0,0,1])],(.7,-2.3,2.6,105,-10,40)))
SC.update(fence=([('m','fence_panel',[-1.2,0,0,0,1]),('m','fence_panel',[1.2,0,0,0,1])],(-.9,-1.5,1.35,62,-14,44)),fencec=([('m','fence_panel',[0,0,0,0,1])],(-.2,-.55,1.25,75,-12,44)),lampp=([('m','campus_lamp',[0,0,0,0,1])],(0,-1.1,1.0,90,-8,46)),trash=([('m','trash_campus',[0,0,0,0,1])],(0,-1.4,1.3,90,-32,42)),gate=([('m','iron_gate_leaf',[0,0,0,0,1])],(.3,-1.6,1.6,100,0,50)),bench=([('m','campus_bench',[0,0,0,0,1])],(-.9,-1.9,1.3,62,-24,46)))
R=[]
for k in pick:
    p,c=SC[k]; parts=[(a,mini.model(n),x) for a,n,x in p]+[floor]; im=mini.render(parts,c,K,int(K*1.15),fr,tex,1.6).copy(); cv2.putText(im,k,(8,20),0,.6,(0,0,255),1); R.append(im)
n=3 if len(R)>4 else len(R)
while len(R)%n: R.append(np.zeros_like(R[0]))
cv2.imwrite(out,np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,93])
