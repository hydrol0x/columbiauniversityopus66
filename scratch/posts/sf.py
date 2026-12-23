# single-frame positions of lamps from (u, v of cup top or globe centre, v of the foot or 0)
import numpy as np,post as p
v=p.v; f=v.focal(55.5)
def und(u,w):
    d=np.array([(u-320)/f,(w-180)/f]); q=d.copy()
    for _ in range(12): r2=(q**2).sum(); q=d/(1+v.K1*r2+v.K2*r2*r2)
    return q
def est(name,cam,yaw,vp,picks,H=4.68,eye=1.5,ivy=.25):
    """yaw in degrees of the optical axis; vp = v of the horizon; depth from the size of the post"""
    cam=np.array(cam,float); y=np.radians(yaw); fw=np.array([np.cos(y),np.sin(y)]); rt=np.array([np.sin(y),-np.cos(y)]); hz=und(320,vp)[1]
    for u,vt,vb in picks:
        a=und(u,vt); 
        if vb: b=und(u,vb); D=(H-ivy)/(b[1]-a[1]); 
        else: D=(H+.15-eye)/(hz-a[1])
        q=cam+fw*D+rt*D*a[0]; print(name,'u%d'%u,'axial %.1f'%D,'->',np.round(q,1))
if __name__=='__main__':
    P=p.P
    for s in (36,42,48,58,78): print(s,np.round(P[str(s)][:5],1))
    # yaw from the vanishing point of the walk (+X): u_vp
    yw=lambda u: np.degrees(np.arctan(und(u,190)[0]))
    est('62',(-76.3,-104.4),yw(293),193,[(71,62,240),(42,119,214),(514,106,208)])
    est('74',(-60.7,-104.9),yw(251),178,[(376,63,228)])
    est('54',(0,-105),yw((1070-742)*.867),190,[(612,92,219)])
    c=P['42']; est('42',c[:2],yw((810-742)*.867),200,[(186,127,227),(405,126,237)])
    c=P['36']; est('36',c[:2],yw(300*.867),212,[(31,152,227),(465,159,236)])
    c=P['48']; est('48',c[:2],c[3],190,[(50,61,235)])
    c=P['2152']; est('2152',c[:2],c[3],207,[(123,88,270),(457,101,257)]); est('2152g',c[:2],c[3],207,[(253,172,0),(432,167,0)],H=4.88)
    c=P['2162']; est('2162',(c[0],-116.6),8.3,217,[(225,32,301)]); est('2162g',(c[0],-116.6),8.3,217,[(150,130,0),(341,166,0)],H=4.88)
    est('2136g',(0,-116.6),180+np.degrees(np.arctan(und(185*.867,200)[0])),(2330-2095)*.867,[(277,100,0),(317,153,0),(429,170,0),(218,158,0),(624,145,0)],H=4.88)
    c=P['2120']; est('2120',c[:2],c[3],190,[(434,157,345)],H=4.88); est('2120g',c[:2],c[3],290,[(227,238,0),(83,230,0),(44,241,0)],H=4.88)
