from gl import *
import unwrap as U
w=Mesh(); w.tint=(255,)*3; w.quad((-2,-5,0),(14,-5,0),(14,0,0),(-2,0,0),'M_CONCRETE'); w.tint=(250,226,208); w.quad((-2,0,0),(14,0,0),(14,0,2.94),(-2,0,2.94),'M_GRANITE',ex=(128,0,255,98)); w.tint=(236,214,198); w.quad((-2,-.05,2.94),(14,-.05,2.94),(14,-.05,3.2),(-2,-.05,3.2),'M_GRANITE'); w.quad((-2,-.05,3.2),(14,-.05,3.2),(14,.7,3.2),(-2,.7,3.2),'M_GRANITE')
w.tint=(235,232,226); w.quad((14,-5,0),(14,0,0),(14,0,1.2),(14,-5,1.2),'M_GRANITE')
a=[show(render(w,c,800,450)[0]) for c in ((4,-6,1.6,80,3,55),(5,-2.2,1.6,70,-2,55))]
f=[cv2.resize(U.frame(s)[y0:y1,x0:x1],(800,450),interpolation=cv2.INTER_CUBIC) for s,(x0,y0,x1,y1) in ((254,(440,190,640,302)),(264,(80,140,400,320)))]
cv2.imwrite('t6.jpg',np.vstack([np.hstack(a),np.hstack(f)]))
