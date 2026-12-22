import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S); import film as F,numpy as np,cv2; v=F.v
f,s=F.view('tour:216'); u=F.film(f,s); F.size(3840,2160); c=F.cam(f,s); print([round(x,3) for x in c])
def ray(U,V): d=np.array([(U-v.W/2)/v.focal(c[5]),(V-v.H/2)/v.focal(c[5]),1])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),d
P=dict(end=(585,868),p7=(563,855),p6=(458,722),p5=(382,622),p4=(350,582),p3=(296,512),p2=(248,455),p1=(233,447),foot5=(371,890),foot4=(340,832),foot3=(287,737),foot2=(245,655),foot1=(226,626))
for X in(-17.5,-17.0):
    print('plane x',X)
    for n,(a,b) in P.items():
        o,d=ray(1200+a*1400/1288,975+b*1400/1288); t=(X-o[0])/d[0]; q=o+t*d; print('  ',n,q.round(2).tolist(),'dist %.1f'%t)
cv2.imwrite(S+'/texmetal/g24.jpg',cv2.resize(u[1420:2160,1380:1920],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),[1,92])
