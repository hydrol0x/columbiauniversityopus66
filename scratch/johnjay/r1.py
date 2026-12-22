from pj import *
o=(117.23,-244.45);yaw=math=np.radians(179.8)
out=[]
for s in ('152','154','150','144'):
    r=rect(pic(s),P[s],o,yaw,64,38,90,16); 
    cv2.imwrite(f'rN_{s}.jpg',grid(r,16,90)); out.append(r)
