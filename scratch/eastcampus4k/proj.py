import json,math,numpy as np,cv2,sys
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/refvid/tour.poses.json'))
FF=lambda f:1080/math.tan(math.radians(f)/2)
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def px(c,X): q=(np.atleast_2d(np.array(X,float))-c[:3])@basis(*c[3:5],c[6]).T; return q[:,:2]/q[:,2:]*FF(c[5])+[1920,1080]
PT=dict(NW=(265.9,47.15,104.45),SW=(265.9,-23.1,104.45),HS=(232.85,-23.1,64.87),HSb=(232.85,-23.1,56.4),TW=(230.55,-15.25,66.9),LN=(232.85,44.6,63.55))
if __name__=='__main__':
    for s in sys.argv[1:]:
        im=cv2.imread(f'und/tour{s}.jpg'); T=[]
        for n,X in PT.items():
            u,w=px(P[s],X)[0]
            if not(60<u<3780 and 60<w<2100): continue
            x,y=int(u)-90,int(w)-90; c=im[max(0,y):y+180,max(0,x):x+180]; c=cv2.resize(c,(720,720),interpolation=cv2.INTER_CUBIC); cv2.line(c,(360,340),(360,380),(0,255,255),1); cv2.line(c,(340,360),(380,360),(0,255,255),1)
            for k in range(0,180,20): cv2.putText(c,str(max(0,x)+k),(k*4,712),0,.4,(0,0,255),1); cv2.line(c,(k*4,700),(k*4,690),(0,0,255),1); cv2.putText(c,str(max(0,y)+k),(0,k*4+4),0,.4,(0,0,255),1)
            cv2.putText(c,f'{s} {n}',(300,20),0,.6,(0,0,255),2); T.append(c)
        cv2.imwrite(f'l/k{s}.jpg',np.hstack(T)); print(s,len(T))
