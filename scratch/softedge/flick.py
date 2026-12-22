"""flick.py: how much the picture changes while walking slowly, with and without borders and litter (video_match, morningside, xvfb-run)"""
import sys,os,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
V=[('walk',-60,-106.5,43.4,5,-10,.02,0),('lawn',-41.4,-107.5,43.3,-40,-18,.015,-.013),('low',-33,57,48,60,-15,.01,.017),('butler',0,-205,41.5,-90,-8,0,-.02),('street',-128,-60,42.5,90,-8,0,.02),('riverside',-319,-363,20,90,-8,0,.02)]
F.v.FOV,F.v.K1,F.v.K2=55.5,0,0; F.size(1280,720)
for nm,env in (('with',{}),('no edges',{'NOEDGES':'1'}),('no litter',{'NOLITTER':'1','NOEDGES':'1'})):
    for k in('NOEDGES','NOLITTER'): os.environ.pop(k,None)
    os.environ.update(env); e=F.v.Engine('/tmp/flick%d'%os.getpid(),tex=1024,frames=4); o=[]
    for n,x,y,z,yaw,p,dx,dy in V:
        I=[e.shot('s',[x+dx*k,y+dy*k,z,yaw,p,55.5,0],'overcast').rgb.astype(np.float32).mean(2) for k in range(5)]
        J=[abs(I[k-1]-2*I[k]+I[k+1])/2 for k in range(1,4)]; o.append('%s %.2f/%.1f'%(n,np.mean(J),np.percentile(J,99.5)))
    e.close(); print('%-10s'%nm,'  '.join(o),flush=True)
