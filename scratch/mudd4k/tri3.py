import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
def tr(plane,obs):
    (x0,y0),yaw=plane; a=np.radians(yaw); A=np.zeros((3,3)); b=np.zeros(3); R=[]
    for f,s,u,z in obs:
        p=np.array(cam(f,s)[:3]); q=np.array([x0+u*np.cos(a),y0+u*np.sin(a),z]); r=(q-p)/np.linalg.norm(q-p); M=np.eye(3)-np.outer(r,r); A+=M; b+=M@p; R.append((p,r))
    X=np.linalg.solve(A,b); return np.round(X,3),[round(100*float(np.linalg.norm(np.cross(X-p,r)))) for p,r in R]
E1=((46.0,166.5),0.); PW=((52.0,167.0),-90.)
print('sensor',tr(E1,[('feb21',712,3.17,48.67),('feb21',720,3.43,48.66),('kid',1160,3.07,48.57),('kid',1180,3.5,48.62)]))
print('frame TL',tr(E1,[('feb21',712,1.38,48.87),('feb21',720,1.61,48.86),('kid',1160,1.29,48.75)]))
print('frame TR',tr(E1,[('feb21',712,5.08,48.85),('feb21',720,5.27,48.83),('kid',1180,5.28,48.80)]))
print('corner drum/entr z50.2',tr(E1,[('feb21',712,1.07,50.3),('feb21',720,1.28,50.3),('kid',1160,.98,50.2)]))
print('camera dome',tr(E1,[('feb21',712,5.24,48.53),('feb21',720,5.5,48.5),('kid',1160,5.2,48.4),('kid',1180,5.6,48.52)]))
print('fuse',tr(PW,[('feb21',708,.26,47.4),('feb21',712,.23,47.35),('feb21',720,.47,47.35),('kid',1160,.5,47.26),('kid',1180,.38,47.37)]))
print('poster1 TL',tr(PW,[('feb21',708,.65,48.5),('feb21',712,.65,48.48),('feb21',720,.88,48.45),('kid',1160,.93,48.38),('kid',1180,.75,48.5)]))
print('poster4 TR',tr(PW,[('feb21',708,5.44,48.5),('feb21',712,5.48,48.48),('kid',1160,5.75,48.42),('kid',1180,5.5,48.53)]))
print('pier corner',tr(PW,[('feb21',708,6.02,49.5),('feb21',712,6.1,49.5),('feb21',716,6.33,49.5),('kid',1160,6.3,49.5),('kid',1180,6.17,49.5)]))
