# aerial with the vehicles of a VEHDUMP drawn on it: python3 ov.py out.jpg dump x0 y0 x1 y1 pxperm
import sys,subprocess,cv2,numpy as np,os
V=os.path.dirname(os.path.abspath(__file__)); o,d,x0,y0,x1,y1,s=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:8])
subprocess.run(['python3','oc.py',os.path.abspath(o),*sys.argv[3:8]],check=True,capture_output=True,cwd=V+'/..'); im=cv2.imread(o)
H={'car_sedan':(2.45,.93),'car_suv':(2.32,.93),'car_hatch':(2.15,.9),'car_taxi':(2.32,.93),'van_delivery':(2.95,1.03),'van_shuttle':(3,1.03),'bus_mta':(6.15,1.29),'car_suvl':(2.65,1.02),'truck_box':(3.75,1.15),'food_truck':(3.45,1.12),'truck_kitchen':(3.75,1.15)}
n=0
for l in open(d):
    k,x,y,a,e=l.split(); x,y,a,e=float(x),float(y),float(a),int(e)
    if not(x0<x<x1 and y0<y<y1): continue
    n+=1; hl,hw=H[k]; f=np.array([np.sin(a),-np.cos(a)]); r=np.array([-f[1],f[0]]); c=np.array([x,y]); q=[c+f*hl,c+f*hl*.6+r*hw,c-f*hl+r*hw,c-f*hl-r*hw,c+f*hl*.6-r*hw]; q=np.array([[(p[0]-x0)*s,(y1-p[1])*s] for p in q],np.int32)
    cv2.polylines(im,[q],True,(60,60,255) if e&1==0 else (0,255,255) if not e&12 else (255,120,255) if e&4 else (255,255,0),2 if s>7 else 1,cv2.LINE_AA)
cv2.imwrite(o,im,[1,90]); print(n,im.shape)
