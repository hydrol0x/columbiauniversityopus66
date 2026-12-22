"""osolve.py OUT.jpg "FILM SEC X Y YAW PITCH [FOV]" ...  free lens the first time; keeps cameras in ocams.json {film:sec:[x y z yaw pitch fov roll k]}"""
import sys,os,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=os.getcwd(); sys.path.insert(0,R+'/tools'); os.environ.setdefault('ELOFTR',S+'match/eloftr_outdoor_opt.onnx')
import video_match as v
v.R=R; JF=S+'westside/ocams.json'; D=json.load(open(JF)) if os.path.exists(JF) else {}
def pic(f,s):
    q=f'{S}westside/fr/{f}_{s:04d}.jpg'
    return cv2.imread(q)
if __name__=='__main__':
    eng=v.Engine('/tmp/os%d'%os.getpid(),tex=512,frames=2); rows=[]; free=int(os.environ.get('FREE','1'))
    for q in sys.argv[2:]:
        a=q.split(); f,s=a[0],int(a[1]); img=pic(f,s); key=f'{f}:{s}'
        if len(a)>2:
            fov=float(a[6]) if len(a)>6 else 62; v.K2=0.; best=None
            for F in ([fov] if len(a)>6 else [50,62]):
                r=v.solve(eng,img,[float(a[2]),float(a[3]),1.7,float(a[4]),float(a[5]),F],k=float(os.environ.get('K','0')),free_fov=free,rounds=6,name='s')
                if best is None or r['inl']>best['inl']: best=r
            r=best; cam=r['cam']; k=r.get('k',0.); g=r['view'].ground
            print(f"{key} {'ok' if r['ok'] else 'NO'} {r['inl']}/{r['n']} med {r['res']:.2f}px  x {cam[0]:.2f} y {cam[1]:.2f} z {cam[2]:.2f} (eye {cam[2]-g:.2f}) yaw {cam[3]:.1f} pitch {cam[4]:.1f} fov {cam[5]:.2f} roll {cam[6]:.1f} k {k:.4f}",flush=True)
            if r['ok']: D[key]=[round(float(c),3) for c in cam]+[round(float(k),4)]; json.dump(D,open(JF,'w'),indent=0)
        else: cam=np.array(D[key][:7]); k=D[key][7]
        w=eng.shot('s',cam); u=v.undistort(img,cam[5],k); rows.append(np.hstack([u,v.overlay(u,w),w.rgb]))
    cv2.imwrite(sys.argv[1],np.vstack(rows)); eng.close()
