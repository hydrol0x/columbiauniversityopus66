# camera of feb21 248 from points of the bronze measured in the other views (positions only)
import sys,json; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/st'); import tri; from tri import *
P=dict(sceptre=((-.84,.892,3.031),(1364,708)),lampL=((-.71,.833,1.600),(1396,1486)),bowlL=((-.71,.86,1.436),(1390,1596)),lampR=((.727,.86,1.606),(2314,1462)),bowlR=((.727,.86,1.434),(2316,1582)),chin=((-.004,1.444,2.385),(1852,1150)),hair=((-.005,1.401,2.726),(1856,974)),tip=((1.032,1.02,2.545),(2436,960)),sRt=((.714,1.31,1.985),(2260,1332)),sRb=((.672,1.31,1.60),(2262,1548)),sLt=((-.738,1.31,2.003),(1442,1330)),sLb=((-.69,1.31,1.63),(1460,1536)),pL=((-.820,.755,1.275),(1310,1672)),pR=((.835,.755,1.275),(2400,1652)))
import video_match as v; 
def f(q,full=0):
    J['f248']=[q[0]+O[0],q[1]+O[1],q[2]+O[2],q[3],q[4],37.5+q[6],-q[5]]; e=np.array([pr(a,'f248')-np.array(b) for a,b in P.values()]); return e if full else np.r_[e.ravel(),q[6]*30,(q[4]-23.27)*3]
r=least_squares(f,(0.05,-3.8,.25,89.5,23.3,-1.2,0.),loss='soft_l1',f_scale=8,x_scale='jac'); e=f(r.x,1); print(np.round(r.x,3)); [print(k,np.round(a).astype(int)) for k,a in zip(P,e)]; A_=json.load(open(S+'apose.json')); A_['feb21248']=[round(float(a),4) for a in J['f248']]; json.dump(A_,open(S+'apose.json','w')); print(A_['feb21248'])
