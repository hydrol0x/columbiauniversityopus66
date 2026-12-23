import sys; sys.argv=['x','zz']; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/seasons')
import leafcol as L,cv2,numpy as np,json
S=L.S; J=json.load(open(S+'ownphotos/list.json'))
for nm,m in (('photo',cv2.imread(S+'ownphotos/img/'+J[36][1])),('ours',cv2.imread(S+'seasons/cam/p36.jpg'))):
    m=cv2.resize(m,(1600,int(m.shape[0]*1600/m.shape[1])),interpolation=cv2.INTER_AREA); h,w=m.shape[:2]; print(nm,h,w)
    x0,y0,x1,y1=(20,30,50,42) if nm=='photo' else (20,30,50,42)
    s=L.lin(m[int(h*y0/100):int(h*y1/100),int(w*x0/100):int(w*x1/100)][...,::-1].reshape(-1,3).astype(float)); k=s.sum(1); ref=s[k>np.percentile(k,85)].mean(0); print('stone',ref.round(3))
    L.show(m,(30,50,52,72) if nm=='photo' else (33,50,47,66),ref,'cherries'); L.show(m,(60,35,85,60) if nm=='photo' else (62,35,85,65),ref,'dark')
