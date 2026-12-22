from pj import *
for s in ('144','152','154'):
    cam=P[s]; pts=np.array([(55.08,-244.24,z) for z in (40,47.2,85.26)]+[(117.2,-244.45,85.26)],float); uv,z=vm.project(pts,cam,vm.K1); print(s,uv.round(1).tolist())
    i=pic(s); 
    for u in uv: cv2.circle(i,tuple(int(v) for v in u),2,(0,0,255),-1)
    cv2.imwrite(f'p_{s}.jpg',cv2.resize(i,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)[200:760,:900])
