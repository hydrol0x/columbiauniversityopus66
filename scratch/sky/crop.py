# crop.py PRESET YAW PITCH: 960x540 view of a 4096 panorama, only the needed part computed
from gal import *; import os,subprocess
p,y,pt=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); ev={'golden':-.35,'clear':-.25,'dusk':-.85,'summer':-.4,'overcast':0}[p]
d,uv=dirs([0,0,0,y,pt,55.5,0],1280,720); u=(np.arctan2(d[...,1],d[...,0])/(2*np.pi)+.5); vv=np.sqrt(np.maximum(np.arcsin(np.clip(d[...,2],0,1))/(np.pi/2),0)); o0=y/360+.5; u=(u-o0+.5)%1-.5+o0; w=(u.min()-.003,u.max()+.003,vv.min()-.003,vv.max()+.003)
if w[0]<0 or w[1]>1: w=(0,1,w[2],w[3])
subprocess.run(['./tool',p,'4096','crop.pak'],env={**os.environ,'SKYCROP':' '.join('%f'%q for q in w)}); px,_=sky2('crop.pak'); o=oldsky(p); l=np.log2(np.maximum(o[100:400]@[.2126,.7152,.0722],1e-4)).mean(); E_=2**(-l+ev) if p!='overcast' else 2**.6; im=post(lookup(px,d),E_,p,uv); im[d[...,2]<0]=30; cv2.imwrite(f'crop_{p}.jpg',im.round().astype(np.uint8)[:,:,::-1])
