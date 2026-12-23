# ring circles drawn over the crops: python3 rv.py az el cx cy cz R [offset per turn]
import sys; a=[float(t) for t in sys.argv[1:]]; sys.argv=['x']
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/sf.py').read())
V={v_['q']:v_ for v_ in Vw}; az,el=np.radians(a[:2]); C=np.array(a[2:5]); R=a[5]; pitch=a[6] if len(a)>6 else 0
np_=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)]); r_=nz(np.cross([0,0,1.],np_)); up=np.cross(np_,r_); D2=.612*2**.5; t=np.radians(np.arange(-60,301,4))
def pr(v_,P): q=(np.atleast_2d(P)-v_['p'])@v_['B'].T; return np.stack([((q[:,0]/q[:,2]*v_['f']+1920)*v_['s']+v_['tx'])*4,((q[:,1]/q[:,2]*v_['f']+1080)*v_['s']+v_['ty'])*4],-1)
L=[]
for q in ('drone2:388','drone2:394','tour:372','tour:382','kid:1284','drone2:396'):
    i=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/uris4k/w_%s.png'%q.replace(':',''))
    for (rr,o),c in zip(((R+D2,0),(R-D2,0),(R,D2),(R,-D2)),((0,255,0),(0,200,255),(60,60,255),(255,120,0))):
        P=C+rr*(np.cos(t)[:,None]*r_+np.sin(t)[:,None]*up)+np_*(o-pitch*(np.pi/2-t)[:,None]/(2*np.pi)*-1*-1); p=pr(V[q],P).astype(int)
        for k in range(len(p)-1): cv2.line(i,tuple(map(int,p[k])),tuple(map(int,p[k+1])),c,2)
        cv2.circle(i,tuple(map(int,p[15])),6,c,-1)
    for c4 in (Ec,Wc): p=pr(V[q],c4).astype(np.int32); cv2.polylines(i,[p],1,(255,0,255),2)
    L.append(cv2.resize(i[60:560,100:900],None,fx=.8,fy=.8))
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/uris4k/v1.jpg',np.vstack([np.hstack(L[k:k+3]) for k in (0,3)]))
