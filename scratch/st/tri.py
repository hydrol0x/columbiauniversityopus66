import json,numpy as np,sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/st'); from ped import v; from scipy.optimize import least_squares
S='/tmp/claude-0/s/948675706019/scratchpad/st/'; J=json.load(open(S+'apose.json')); M=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/poses_mine.json')); J['tour256']=M['256']; J['tour240']=M['240']
O=np.array((-.15,-52.645-1.40*.664,45.249+(.68+1.24)*.664))
def pr(X,n):
    x,y,z,yaw,pit,fov,rol=J[n]; rol=-rol; X=np.asarray(X)+O-(x,y,z); a,b,r=np.radians((yaw,pit,rol)); f=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)]); R=np.array([np.sin(a),-np.cos(a),0]); U=np.cross(R,f); cr,sr=np.cos(r),np.sin(r); R,U=R*cr+U*sr,U*cr-R*sr; q=X@f; F=v.focal(fov)*6; return np.array((1920+F*(X@R)/q,1080-F*(X@U)/q)).T
def tri(o): r=least_squares(lambda X:np.concatenate([pr(X,n)-np.array(u) for n,u in o.items()]),(0,.8,1.5)); return r.x,[tuple(np.round(pr(r.x,n)-np.array(u)).astype(int)) for n,u in o.items()]
A,B,C,E='tour234','tour266','kid206','tour256'
L=dict(sceptre_top={A:(2672,768),B:(2015,862),E:(1433,33)},sceptre_hand={A:(2668,885),B:(2032,940),C:(1512,222),E:(1440,205)},open_tip={A:(3012,1003),C:(2460,232),E:(2183,270)},chin={A:(2742,1013),B:(2195,955),C:(1948,445),E:(1773,397)},nose={B:(2176,895),C:(1945,375),E:(1773,345)},hair_top={A:(2742,922),C:(1945,292),E:(1773,267)},
 slabR_out_top={B:(2250,1012),C:(2310,572),E:(2050,535)},slabR_out_bot={B:(2240,1128),C:(2300,758),E:(2037,680)},slabL_out_top={A:(2632,1085),C:(1580,590),E:(1498,508)},slabL_out_bot={A:(2650,1198),C:(1600,765),E:(1512,650)},lampL={A:(2757,1172),C:(1530,690),E:(1472,605)},bowlL={A:(2765,1222),C:(1530,765),E:(1472,675)},lampR={B:(2165,1085),C:(2370,650),E:(2083,625)},bowlR={B:(2160,1138),C:(2375,745),E:(2083,692)},
 thr_top_back={A:(2592,1300)},bookL={A:(2745,1160),C:(1707,640),E:(1613,590)},bookR={B:(2000,1130),C:(2190,640),E:(1950,610)})
if __name__=='__main__':
    for k,o in L.items():
        if len(o)>1: X,e=tri(o); print('%-14s'%k,np.round(X,3),e)
    # on the throne's side planes x = +-W the pixels give y and z
    def plane(n,u,x): r=least_squares(lambda q:pr((x,q[0],q[1]),n)-np.array(u),(1,1)); return np.round(r.x,3)
    for nm,n,x,pts in (('west side',A,-.80,dict(topback=(2592,1300),bodyback_hi=(2607,1360),bodyback_lo=(2608,1480),base_back=(2555,1545),plate=(2555,1553))),('east side',B,.80,dict(topback=(2312,1187),bodyback_hi=(2317,1250),bodyback_lo=(2325,1365),base_back=(2365,1385),top_front=(2130,1165),leg_front=(2095,1300)))):
        for k,u in pts.items(): print(nm,k,plane(n,u,x))
    for k,n,u in (('ring back',A,(2566,1100)),('ring top',A,(2610,1030)),('ring low',A,(2600,1190)),('ring back',B,(2320,1060)),('ring top',B,(2285,975)),('ring low',B,(2310,1098)),('knee',A,(3075,1230)),('knee',B,(1985,1160)),('stool',A,(3195,1500)),('stool',B,(1880,1356))): print(k,n,'at x=0',plane(n,u,0.),'at x=-.35',plane(n,u,-.35),'at .35',plane(n,u,.35))
