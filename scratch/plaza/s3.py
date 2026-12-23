exec(open('/tmp/claude-0/s/948675706019/scratchpad/plaza/solve.py').read().split("Zf=46.75")[0])
Zf=46.75
def build(q): # h,x1,x2,x3,yc,xd,hd,yb,yd,xj
    h,x1,x2,x3,yc,xd,hd,yb,yd,xj=q
    return [((x2+h,yc+h,Zf),2382,1632),((x2-h,yc+h,Zf),2752,1580),((x2+h,yc-h,Zf),2100,1555),((x1+h,yc+h,Zf),3205,1528),((x1-h,yc+h,Zf),3402,1500),((x1+h,yc-h,Zf),2825,1488),((x3-h,yc+h,Zf),1312,1737),
     ((xd+hd,yd,46.87),1365,1520),((xd-hd,yd,46.87),1822,1493),((xj,yb+.1,Zf),2822,1482)]
P0=np.array([.86,79.85,83.76,88.75,-69.72,86.3,.88,-72.55,-73.0,80.45]); SG=np.array([.06,.1,.1,.1,.08,.1,.1,.12,.2,.25])
def res(p,full=False):
    c=np.concatenate([p[:5],[p[-1]],[p[5]]]); r=[]
    for w,U,V in build(p[6:-1]): u=proj(c,w); r+=[(u[0]-U)/5,(u[1]-V)/5]
    # points on the front edge of the floor: y=-68.87
    for U,V in ((2000,1677),(2800,1590),(1500,1752)): d=ray(c,U,V); q=c[:3]+d*(Zf-c[2])/d[2]; r.append((q[1]+68.87)/.04)
    d=ray(c,3430,1507); q=c[:3]+d*(Zf-c[2])/d[2]; r+=[(q[0]-78.75)/.08,(q[1]+68.87)/.06]
    r+=list((p[6:-1]-P0)/SG); r.append((p[-1]-55.5)/1.0); return np.array(r)
p0=np.concatenate([c0[:5],[c0[6]],P0,[55.5]]); s=least_squares(res,p0,loss='soft_l1',x_scale=np.r_[[1,1,1,5,5,5],np.ones(10)*.1,1.]); p=s.x
print('cam',np.round(p[:6],2),'fov',round(p[-1],2)); print('h,x1,x2,x3,yc,xd,hd,yb,yd,xj',np.round(p[6:-1],3)); r=res(p); print('px',np.round(r[:20]*5,1)); print('edge',np.round(r[20:25],2))
c=np.concatenate([p[:5],[p[-1]],[p[5]]])
def onplane(ax,val,U,V): d=ray(c,U,V); i='xyz'.index(ax); return c[:3]+d*(val-c[i])/d[i]
h,x1,x2,x3,yc,xd,hd,yb,yd,xj=p[6:-1]
for n,U,V in (('ped top',2382,1251),('band top',2382,1330),('band bottom',2382,1348),('line2',2382,1396),('course',2382,1552)): print(n,np.round(onplane('y',yc+h,U,V),3))
for n,U,V in (('W opening head, face',2640,360),('W lintel top at jamb',2815,195),('W tablet foot',2640,295),('W jamb inner',2757,1100),('W jamb outer',2835,1100)): print(n,np.round(onplane('y',yb+.1,U,V),3))
