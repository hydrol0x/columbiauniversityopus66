import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json')); z=np.load('/tmp/claude-0/s/948675706019/scratchpad/gw/z2176.npy')
N=dict(med=(130,142.5),dtop=(126.5,168),dbot=(125,215),win=(190.5,157.5),pl=(80,183.5),pr=(166,186),eave=(424,50),p2=(216,187),post2=(280.5,190),lamp2=(347,162))
for n,(a,b) in N.items():
    k=z[int(b)-2:int(b)+3,int(a)-2:int(a)+3]; d=float(np.median(k[k>0])); X=v.unproject(np.array([[a,b]],float),np.array([d]),P['2176'])[0]; print(n,np.round(X,2),round(d,2))
