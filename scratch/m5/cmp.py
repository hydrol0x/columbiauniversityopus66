import sys,os,cv2,numpy as np
D=sys.argv[1]; views=sys.argv[2].split(','); modes=sys.argv[3].split(',')
L=lambda n:cv2.imread(f'{D}/{n}.png').astype(np.float32)
def ssim(a,b):
    a=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); b=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY); g=lambda x:cv2.GaussianBlur(x,(0,0),1.5); ma,mb=g(a),g(b); va,vb,c=g(a*a)-ma*ma,g(b*b)-mb*mb,g(a*b)-ma*mb
    return float((((2*ma*mb+6.5)*(2*c+58.5))/((ma*ma+mb*mb+6.5)*(va+vb+58.5))).mean())
def sharp(a): a=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); return float(np.abs(a-cv2.GaussianBlur(a,(0,0),1)).mean())
for v in views:
    if not os.path.exists(f'{D}/{v}_ref.png'): continue
    r=L(v+'_ref'); print(f'{v:8s} ref sharp {sharp(r):.2f}')
    for m in modes:
        for k in ('full','half','six'):
            f=f'{v}_{k}_{m}'
            if os.path.exists(f'{D}/{f}.png'): a=L(f); print(f'   {k} {m:5s} rmse {np.sqrt(((a-r)**2).mean()):5.2f}  ssim {ssim(a,r):.4f}  sharp {sharp(a):.2f}')
