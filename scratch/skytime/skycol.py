# (video_match) skycol.py [WEATHER]: the cloudy sky of the tour film against ours at the same date and clock, as displayed (OKLCH). Run through $SLOT from the work tree.
import sys,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, os
w=sys.argv[1] if len(sys.argv)>1 else 'overcast'; secs=[v for v in (100,128,170,210,250) if str(v) in F.poses('tour')]
def lab(c):
    c=c[:,::-1]/255.; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); M=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]); N=np.array([[.2104542553,.793617785,-.0040720468],[1.9779984951,-2.428592205,.4505937099],[.0259040371,.7827717662,-.808675766]]); return np.cbrt(c@M.T)@N.T
def lch(q): return q[0],np.hypot(q[1],q[2]),np.degrees(np.arctan2(q[2],q[1]))%360
A=[];B=[]; F.lens('tour')
for s in secs:
    f=cv2.resize(F.film('tour',str(s)),(960,540),interpolation=cv2.INTER_AREA); t=15.25+s/3600.; os.environ['PRESET']='overcast' if w=='old' else 'at:1227-%02d%02d:%s'%(int(t),int(t%1*60),w); os.environ['T']='1'; F.lens('tour'); o=F.shot('tour',str(s),960,540,512,12); o=cv2.resize(np.asarray(o.rgb if hasattr(o,'rgb') else o),(960,540))
    m=(f[:,:,0]>110)&(o[:,:,0]>110)&(np.abs(f.astype(int).max(2)-f.min(2))<60)&(np.abs(o.astype(int).max(2)-o.min(2))<70)&(f.max(2)<240)&(o.max(2)<240)&(cv2.blur(np.abs(cv2.Laplacian(f,cv2.CV_32F)).sum(2),(9,9))<14); m[250:]=False; m=cv2.erode(m.astype(np.uint8),np.ones((9,9)))>0
    if m.sum()<1500: print(s,'too little sky'); continue
    a,b=np.median(lab(f[m]),0),np.median(lab(o[m]),0); A.append(a);B.append(b); print('tour:%d  film L %.3f C %.3f h %3.0f   ours L %.3f C %.3f h %3.0f'%(s,*lch(a),*lch(b)),flush=True)
print('all       film L %.3f C %.3f h %3.0f   ours L %.3f C %.3f h %3.0f'%(*lch(np.median(A,0)),*lch(np.median(B,0))))
