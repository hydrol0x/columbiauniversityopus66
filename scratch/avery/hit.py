import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import types; sys.modules.setdefault('onnxruntime', types.ModuleType('onnxruntime')); import video_match as v
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/avery/poses_fx.json'))
# hit(sec,u,v,'x',55.5) -> point where the undistorted pixel meets that plane; u,v are undistorted pixels
def hit(s,u,w,ax,val):
    cam=P[str(s)]; f=v.focal(cam[5]); d=np.array([(u-320)/f,(w-180)/f,1])@v.basis(cam[3],cam[4],cam[6]); i='xyz'.index(ax); t=(val-cam[i])/d[i]; return np.array(cam[:3])+d*t
def proj(s,p): q,z=v.project(np.array([p],float),P[str(s)]); return q[0],z[0]
if __name__=='__main__':
    for a in sys.argv[1:]:
        q=a.split(); r=hit(int(q[0]),float(q[1]),float(q[2]),q[3],float(q[4])); print(a,'->',np.round(r,2),'from centre %.2f'%((r[1]-40.3) if q[3]=='x' else (r[0]-64.05)),' '.join(q[5:]))
def M(z): return 47.5+(z-47.4)*1.02
