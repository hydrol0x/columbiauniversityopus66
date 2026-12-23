# mea.py n ... : Lab of crowns, photo | ours (last pair render p<n>.jpg)
import sys,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/seasons'); import pcam
B={'41':{'elm':(12,40,38,62),'red maple':(56,30,88,62)},'44':{'elm':(63,40,71,62),'red maple':(40,42,55,60),'olive elms':(22,42,36,60)},
'58':{'red L':(17,55,32,78),'red R':(60,58,73,78)},'64':{'crimson':(29,50,33,58),'russet oak':(93,28,99,44)},'67':{'jmaple':(30,10,75,62)},
'43':{'elm':(4,8,45,55)},'36':{'orange':(33,55,64,75)},'15':{'jmaple':(48,35,66,52),'tree R':(75,12,99,45)},'14':{'pink':(5,30,30,52),'pears':(65,34,74,50),'jmaple':(88,15,99,45),'lawn':(10,80,70,95)}}
def lab(m): m=m.astype(np.float32)/255; return cv2.cvtColor(m,cv2.COLOR_BGR2Lab).reshape(-1,3)
for a in sys.argv[1:]:
    p=pcam.photo(int(a),960,540); o=cv2.imread(f'{pcam.D}/p{a}.jpg')
    for n,(x0,y0,x1,y1) in B[a].items():
        r=[]
        for m in (p,o):
            c=lab(m[int(5.4*y0):int(5.4*y1),int(9.6*x0):int(9.6*x1)]); C=np.hypot(c[:,1].mean(),c[:,2].mean()); q=np.percentile(c[:,0],[10,50,90]); r.append('L %2.0f (%2.0f %2.0f %2.0f) C %2.0f h %3.0f sa %2.0f sb %2.0f'%(c[:,0].mean(),*q,C,np.degrees(np.arctan2(c[:,2].mean(),c[:,1].mean())),c[:,1].std(),c[:,2].std()))
        print('%s %-11s photo %s | ours %s'%(a,n,*r))
