import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
A=np.load('riverside/raw/pts.npy',mmap_mode='r');H=np.load('riverside/raw/hag.npy')
osm=json.load(open('raw/osm.json'))['elements']
L=[(e,ll2loc(e['lon'],e['lat'])) for e in osm if e['type']=='node' and e.get('tags',{}).get('highway')=='street_lamp']
X=np.array(A[:,0]);Y=np.array(A[:,1]);C=np.array(A[:,3])
for e,(x,y) in L:
    if not(-640<x<-300 and -700<y<700): continue
    m=(np.hypot(X-x,Y-y)<3)&(H>1.3)&(C!=7)
    p=np.stack([X[m]-x,Y[m]-y,H[m]],1)
    t={k:v for k,v in e['tags'].items() if k in('lamp_mount','lamp_model:it','support','lamp_type','height')}
    print(f'({x:.1f},{y:.1f})',t,len(p),'h:',np.round(np.sort(p[:,2])[:12],1).tolist(),np.round(np.sort(p[:,2])[-3:],1).tolist())
