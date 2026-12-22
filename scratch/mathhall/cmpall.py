"""cmpall.py TAG [names...]: renders the standard comparison views and writes cmp_TAG_<name>.jpg (reference | render)"""
import sys,os,cv2,numpy as np
NOCITY=False
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d68a25ee73d9825'; sys.path.insert(0,R+'/tools'); os.chdir(R)
import video_match as V
M='/tmp/claude-0/s/948675706019/scratchpad/mathhall/'; tag=sys.argv[1]; want=sys.argv[2:]
def vid(f,fov): return lambda: V.undistort(cv2.imread(M+'v/'+f),fov,V.K1)
def old(p,cx,cy,x0,y0,x1,y1): return lambda: (cv2.imread(p),cx,cy,x0,y0,x1,y1)
F07=2*np.degrees(np.arctan(527/3082.36))
VW={ # name: camera, size, reference
 'w07':([-247.5,95.64,51.0,-23.39,-.68,F07,.09],(976,794),('p',M+'../refs/mathematics/loc_3c07942_from_west_1907.tif',2048,1857,1400,1330,2500,2060,527)),
 'e03':([-52.89,71.68,47.75,205.57,0,58.85,0],(972,1044),('p',M+'loc/4a11094u.tif',2771,2764,600,430,4400,3150,2364)),
 'v2344':([-163.94,38.93,42.52,-32.37,13.15,49.2,-.98],(960,540),('v','a_011.png')),
 'v412':([-35.27,37.12,47.09,196.19,8.6,55.5,-.66],(960,540),('v','l_025.png')),
 'v2309':([-161.62,9.41,43.05,6.62,9.45,51.25,-1.73],(960,540),('v','b_015.png')),
 'v2260':([-124.08,-18.94,43.02,79.78,2.8,39.67,-.08],(960,540),('v','c_050.png')),
 'xn':([-104,76.5,58,262,2,85,0],(960,540),None),
 'xs':([-116,-6,56,82,5,62,0],(960,540),None),
 'xdn':([-95.5,42.8,47.2,205,2,60,0],(960,540),None),
 'xdoor':([-88.5,38.0,47.2,165,14,62,0],(960,540),None),
 'xatt':([-92,45,65.5,150,2,50,0],(960,540),None),
 'xw':([-131,50.5,43.1,-40,32,68,0],(960,540),None),
 'xsw':([-150,-2,76,42,-10,52,0],(960,540),None),
 'xne':([-68,84,58,214,8,60,0],(960,540),None),
 'xwd':([-124.5,41.5,43.1,-2,20,75,0],(960,540),None),
 'xarch':([-91.5,38.5,60,172,8,50,0],(960,540),None),
}
_po=V.subprocess.Popen; V.subprocess.Popen=lambda a,**k: _po(a+(['--city','1'] if 'morningside' in ' '.join(a) and NOCITY else []),**k)
if os.environ.get('OLDROOT'): V.R=os.environ['OLDROOT']; os.chdir(V.R)
w0=want or list(VW); cur=None; eng=None
for n in w0:
    base=n.split('+')[0]; cam,(w,h),ref=VW[base]; NOCITY=base[0] in 'wex'
    if (w,h,NOCITY)!=cur:
        if eng: eng.close()
        V.W,V.H=w,h; eng=V.Engine(M+'shots',tex=int(os.environ.get('TEX','512')),frames=int(os.environ.get('FR','2'))); cur=(w,h,NOCITY)
    pre='overcast'; v=eng.shot(n,cam,pre); r=v.rgb; cv2.imwrite(M+f'raw_{tag}_{n}.png',r)
    if ref is None: cv2.imwrite(M+f'cmp_{tag}_{n}.jpg',r,[1,92]); print(n,'ground',v.ground,flush=True); continue
    if ref[0]=='v':
        V.W,V.H=640,360; a=V.undistort(cv2.imread(M+'v/'+ref[1]),cam[5],V.K1); V.W,V.H=w,h; a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC); 
    else:
        _,p,cx,cy,x0,y0,x1,y1,hh=ref; s=h/2/hh; im=cv2.imread(p); a=cv2.resize(im[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_AREA); X=int(round(w/2+(x0-cx)*s)); Y=int(round(h/2+(y0-cy)*s)); sx,sy=max(0,-X),max(0,-Y); a=a[sy:,sx:]; X,Y=max(0,X),max(0,Y); hh_,ww_=min(a.shape[0],h-Y),min(a.shape[1],w-X); a=a[:hh_,:ww_]; r=r[Y:Y+hh_,X:X+ww_]
    cv2.imwrite(M+f'cmp_{tag}_{n}.jpg',np.hstack([a,r]),[1,92])
    if ref[0]=='v' and hasattr(V,'score'): V.W,V.H=640,360; sm=lambda i: cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA); c_,e_,_,_=V.score(sm(a),sm(r)); V.W,V.H=w,h; print('   score colour %.1f structure %.3f'%(c_,e_))
    print(n,a.shape,r.shape,'ground',v.ground,flush=True)
eng.close()
