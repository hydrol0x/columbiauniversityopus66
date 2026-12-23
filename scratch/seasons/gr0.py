import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/seasons'); A=sys.argv[1:]; sys.argv=['x','zz']
import leafcol as L,cv2,json,numpy as np
S=L.S; J=json.load(open(S+'ownphotos/list.json'))
def st(nm,m,b):
    h,w=m.shape[:2]; c=m[int(h*b[1]/100):int(h*b[3]/100),int(w*b[0]/100):int(w*b[2]/100)]; f=cv2.resize(c,None,fx=960/w,fy=960/w,interpolation=cv2.INTER_AREA)[...,::-1].reshape(-1,3).astype(float); g=f[(f[:,1]>f[:,2]+8)&(f[:,1]>=f[:,0]-4)]; lab=L.lab(L.lin(g)); q=np.percentile(lab[:,0],[10,50,90]); l=L.lin(g).mean(0); print('%-6s n %5d  sRGB %s  L10/50/90 %s  C %.0f hue %.0f  lin R/G %.2f B/G %.2f'%(nm,len(g),g.mean(0).round(),q.round(),np.hypot(lab[:,1].mean(),lab[:,2].mean()),np.degrees(np.arctan2(lab[:,2].mean(),lab[:,1].mean())),l[0]/l[1],l[2]/l[1]))
P=cv2.imread(S+'ownphotos/img/'+J[0][1]); O=cv2.imread(S+'seasons/cam/p0.jpg')
# photograph is upright: its crop in the pair is the middle 16:9 part
h,w=P.shape[:2]; H=int(w*9/16); y0=(h-H)//2; P=P[y0:y0+H]
st('photo',P,(19,42,46,54)); st('ours',O,(16,42,50,56)); st('photoR',P,(76,41,92,52)); st('oursR',O,(74,42,92,54))
