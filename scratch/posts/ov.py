# ov.py OUT SEC ... : posts of the model drawn on the frame. env DUMP, KINDS (regex), SC
import sys,os,re,json,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
W0='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c/'; P=json.load(open(W0+'poses_mine.json')); P.update(json.load(open('/tmp/claude-0/s/948675706019/scratchpad/posts/fix.json')) if os.path.exists('/tmp/claude-0/s/948675706019/scratchpad/posts/fix.json') else {})
D=[l.split() for l in open(os.environ.get('DUMP','/tmp/claude-0/s/948675706019/scratchpad/posts/dump0.txt'))]
K=re.compile(os.environ.get('KINDS','lamp|flagpole|blue_light|notice|uc_|bollard|bike|phone')); H=dict(campus_lamp=4.2,campus_lamp_b=4.2,campus_lamp_c=4.2,bike_post=.92,phone_box=1.3,phone_pole=2.5,camera_pole=3.45,map_stand=2.05,access_post=1.76,arrow_stand=1.5,cone_sign=1.56,campus_lamp_bronze=3.41,plaza_lamp=3.75,chain_bollard=.68,door_post=1.06,flagpole=24,blue_light_phone=2.6,chain_post=1.0,nyc_lamp=9,bike_rack=.86,notice_board=2.1)
COL=dict(campus_lamp=(0,255,255),campus_lamp_bronze=(0,255,0),flagpole=(255,0,255),blue_light_phone=(255,120,0))
def draw(s,sc=3):
    im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)); im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC); cam=P[str(s)]
    for d in D:
        if d[0]=='LIGHT' or not K.search(d[0]): continue
        x,y,z,yaw,k=map(float,d[1:6]); h=H.get(d[0],1.)*k; q=np.array([[x,y,z+h*t] for t in (0,.25,.5,.75,1)]); uv,zz=v.project(q,cam,v.K1)
        if zz.min()<.5 or zz[0]>float(os.environ.get('FAR',90)): continue
        uv=(uv*sc).astype(int)
        if not(-50<uv[0][0]<640*sc+50): continue
        c=COL.get(d[0],(200,200,255)); [cv2.line(im,tuple(a+[6,0]),tuple(b+[6,0]),c,1,cv2.LINE_AA) for a,b in zip(uv,uv[1:])]; cv2.circle(im,tuple(uv[0]),3,c,1); cv2.line(im,tuple(uv[4]-[6,0]),tuple(uv[4]+[6,0]),c,1); cv2.putText(im,'%.0f,%.0f'%(x,y),tuple(uv[4]+[-18,-4]),0,.36,c,1,cv2.LINE_AA)
    cv2.putText(im,str(s),(8,30),0,.9,(0,0,255),2); return im
if __name__=='__main__':
    sc=float(os.environ.get('SC',1.5)); n=int(os.environ.get('N',2)); I=[draw(s,sc) for s in sys.argv[2:] if s in P]
    while len(I)%n: I.append(np.zeros_like(I[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,90])
