# the same boxes of film, old render and new render: colour factor film/ours and contrast in bands of 1,2,4,8 pixels
import cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; L=np.array([.2126,.7152,.0722])
B={'0216':('Low steps',(330,285,500,345),(330,285,500,345)),'0256':('Low steps left of Alma',(20,195,150,250),(20,195,150,250)),'0264':('Low upper flight',(320,262,560,300),(320,262,560,300)),'0188':('Low plaza steps',(150,200,520,232),(300,205,620,240)),'0168':('College Walk steps',(170,270,220,330),(170,270,220,330)),'0380':('Uris steps',(250,322,420,331),(240,322,420,330)),'1662':('114th St gate steps',(60,190,320,350),(180,210,420,345))}
def lin(x): return (x[...,::-1]/255.)**2.2
def st(c):
    l=np.log(lin(c)@L+.002).astype(np.float32); o=[]
    for k in (1,2,4,8):
        a=cv2.GaussianBlur(l,(0,0),k*.5); b=cv2.GaussianBlur(l,(0,0),k); o.append((a-b).std())
    return np.median(lin(c).reshape(-1,3),0),np.array(o),np.percentile(l,(5,95))@[-1,1]
rows=[]
for s,(n,f,o) in B.items():
    q={}
    for k,d in (('old',S+'full/'),('new',S+'texgranite/fin/')):
        p=cv2.imread(d+s+'.png'); F=p[f[1]:f[3],f[0]:f[2]]; O=p[o[1]:o[3],640+o[0]:640+o[2]]; cf,bf,rf=st(F); co,bo,ro=st(O); q[k]=(cf/co,bo/bf,ro/rf); rows.append((F,O))
    print(f"s{int(s)} {n}: film/ours RGB old {q['old'][0].round(2)} new {q['new'][0].round(2)} | contrast ours/film 1,2,4,8 px old {q['old'][1].round(2)} new {q['new'][1].round(2)} | tone range old {q['old'][2]:.2f} new {q['new'][2]:.2f}")
R=[]
for i in range(0,len(rows),2):
    im=[rows[i][0],rows[i][1],rows[i+1][1]]; R.append(np.hstack([np.pad(cv2.resize(x,(520,190),interpolation=cv2.INTER_CUBIC),((2,2),(2,2),(0,0))) for x in im]))
h=np.zeros((28,R[0].shape[1],3),np.uint8); [cv2.putText(h,t,(10+524*i,20),0,.6,(255,255,255),1) for i,t in enumerate(('film','before','after'))]
cv2.imwrite('same.jpg',np.vstack([h]+R),[1,92])
