import cv2,numpy as np,sys
src=open('/tmp/claude-0/s/948675706019/scratchpad/m5/cmp.py').read().split('for v in views')[0].replace("D=sys.argv[1]; views=sys.argv[2].split(','); modes=sys.argv[3].split(',')","D='/tmp/claude-0/s/948675706019/scratchpad/m5/R'"); exec(src); import os; L=lambda n:cv2.imread(D+'/'+n+('.png' if os.path.exists(D+'/'+n+'.png') else '.jpg')).astype(np.float32)
h=lambda a:cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
for v in ('cwalk','lawn','paul'):
    r=L(v+'_ref'); print(v,'ref sharp %.2f, half size %.2f'%(sharp(r),sharp(h(r))))
    for m in ('rest','walk','turn'):
        for k in ('full','half'):
            a=L(f'{v}_{k}_{m}'); print('  %-5s%-5s full size: ssim %.4f sharp %.2f | half size: rmse %.2f ssim %.4f sharp %.2f'%(m,k,ssim(a,r),sharp(a),np.sqrt(((h(a)-h(r))**2).mean()),ssim(h(a),h(r)),sharp(h(a))))
