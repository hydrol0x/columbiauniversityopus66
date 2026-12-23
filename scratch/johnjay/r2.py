from pj import *
K=json.load(open('poses_ba.json')); o=(117.23,-244.45);yaw=np.radians(179.8)
for s,sec,a,z0,z1,ppm in (('152b',152,0,38,88,24),('1528',1528,0,38,66,24),('1532',1532,0,44,84,24)):
    r=rect(pic(sec),K[s],o,yaw,64,z0,z1,ppm); cv2.imwrite(f'R_{sec}.jpg',grid((((r/255.)**.7)*255).astype(np.uint8),ppm,z1,2))
